#!/usr/bin/env python3
"""Generator: CREATES one upright drill-storage design per tool set.

    python3 gen.py wood            # writes build_wood.json (a SolidCraft command script)
    solidcraft-cli run build_wood.json --save drill_storage_wood.solidcraft

The saved ``.solidcraft`` designs are the editable source. This script exists
because the three sets share every feature and differ only in their frozen
bore layout, legend, label and longest tool (``sets.json``, copied from the
build123d source's ``sets.py`` output). Re-running it rebuilds a design from
scratch; edit a saved design through its parameters instead of regenerating it
unless the layout itself changes.

All five printable bodies are built centred on the origin in their print pose
and moved apart along +X at the end (``layout_pitch``):
Base (ASA), Insert (TPU), Cover (PETG), StackLid (PETG), StackLips (PETG).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGEND_FONT = "DejaVu Sans Bold"  # what build123d resolves the source's default font to here
LABEL_FONT = "DejaVu Sans"
CAP = 0.729  # DejaVu Sans cap height / em: build123d font_size is an em size

C: list[dict] = []


def c(command: str, **params) -> None:
    C.append({"command": command, "params": params})


def p(name: str, expr: str, comment: str = "", unit: str | None = None) -> None:
    params = {"name": name, "expression": expr}
    if comment:
        params["comment"] = comment
    if unit is not None:
        params["unit"] = unit
    c("parameters.add", **params)


def rr(name: str, w: str, r: str, z: str, cx: str = "0 mm", cy: str = "0 mm", h: str | None = None) -> None:
    """Rounded rectangle sketch on XY at height z (dof 0: expression corners)."""
    h = h or w
    c("sketch.create", plane="XY", name=name, offset=z)
    c("sketch.rectangle.rounded",
      p0=[f"{cx} - ({w})/2", f"{cy} - ({h})/2"], p1=[f"{cx} + ({w})/2", f"{cy} + ({h})/2"], radius=r)
    c("sketch.finish")


PATH = ["l3", "a4", "l4", "a1", "l1", "a2", "l2", "a3"]  # rounded-rectangle loop, from the +Y side


def ring_sweep(name: str, size: str, r: str, z: str, pts: list[tuple[str, str]], op: str, body: str) -> None:
    """Sweep a closed profile drawn on YZ (u = world Y, v = world Z) round a rounded square."""
    rr(name + "Path", size, r, z)
    c("sketch.create", plane="YZ", name=name + "Prof")
    c("sketch.line", points=[list(q) for q in pts], closed=True)
    c("sketch.finish")
    c("solid.sweep", sketch=name + "Prof", path_sketch=name + "Path", path=PATH,
      operation=op, targets=[body], name=name)


def circles(name: str, z: str, items: list[tuple[str, float, float]]) -> None:
    """Circles (diameter expression, x, y) on XY at height z, each fully dimensioned."""
    c("sketch.create", plane="XY", name=name, offset=z)
    for i, (dia, x, y) in enumerate(items, 1):
        c("sketch.circle.center", center=[x, y], radius=1)
        c("sketch.dimension", entities=[f"c{i}"], type="diameter", value=dia)
        c("sketch.dimension", entities=["origin", f"c{i}.center"], type="horizontal", value=f"{abs(x)} mm")
        c("sketch.dimension", entities=["origin", f"c{i}.center"], type="vertical", value=f"{abs(y)} mm")
    c("sketch.finish")


def hexes(name: str, z: str, items: list[tuple[str, float, float]]) -> None:
    """Hexagons (across-flats expression, x, y), vertices on +-X as build123d's RegularPolygon."""
    c("sketch.create", plane="XY", name=name, offset=z)
    for i, (af, x, y) in enumerate(items):
        n = 6 * i
        circ = f"c{2 * i + 1}"
        c("sketch.polygon.circumscribed", center=[x, y], radius=3, sides=6, angle=30)
        c("sketch.dimension", entities=[circ], type="diameter", value=af)
        c("sketch.constraint.horizontal_vertical", line=f"l{n + 2}", mode="horizontal")  # flats face +-Y
        c("sketch.dimension", entities=["origin", f"{circ}.center"], type="horizontal", value=f"{abs(x)} mm")
        c("sketch.dimension", entities=["origin", f"{circ}.center"], type="vertical", value=f"{abs(y)} mm")
    c("sketch.finish")


def cut(sketch: str, dist: str, body: str, name: str, direction: str = "positive", taper: str | None = None,
        start: str | None = None) -> None:
    kw = {"sketch": sketch, "distance": dist, "operation": "cut", "targets": [body], "name": name,
          "direction": direction}
    if taper:
        kw["taper"] = taper
    if start:
        kw["start_offset"] = start
    c("solid.extrude", **kw)


# ---------------------------------------------------------------- parameters
def parameters(s: dict) -> None:
    # Gridfinity (shared interface, see ../README.md)
    p("gf_grid", "42 mm", "Gridfinity grid pitch (standard, fixed)")
    p("gf_tol", "0.5 mm", "Gridfinity bin-to-grid clearance (standard, fixed)")
    p("gf_pad", "gf_grid - gf_tol", "foot pad / body / cover width, 41.5")
    p("gf_r", "4 mm", "Gridfinity outer corner radius (standard)")
    p("gf_c1", "0.7 mm", "foot bottom 45 deg chamfer")
    p("gf_straight", "1.8 mm", "foot vertical band")
    p("gf_c3", "1.9 mm", "foot top 45 deg chamfer")
    p("gf_h", "gf_c1 + gf_straight + gf_c3", "foot height 4.4 = stacking socket depth")
    p("gf_unit", "7 mm", "Gridfinity height unit")
    # base <-> cover joint (frozen: every printed cover/base pair shares it)
    p("foot_top", "24 mm", "cover seat shoulder height; frozen for cover interchangeability")
    p("inner_w", "39.6 mm", "cover bore; frozen joint datum")
    p("slip", "0.4 mm", "diametral collar-in-cover slip; 0.3..0.5")
    p("collar_w", "inner_w - slip", "base collar width 39.2")
    p("collar_r", "3.5 mm", "collar corner radius")
    p("collar_h", "12 mm", "collar height above the seat")
    p("base_h", "foot_top + collar_h", "base height 36")
    p("snap_z", "6 mm", "cover bead / collar groove height above the seat")
    p("snap_prot", "0.45 mm", "cover bead protrusion into the bore")
    p("snap_lead", "2.4 mm", "bead insertion ramp run")
    p("snap_back", "1.1 mm", "bead retention face run")
    p("snap_tip", "0.3 mm", "bead tip flat")
    p("groove_d", "0.8 mm", "collar and cavity groove depth")
    p("collar_groove_floor", "snap_lead - (snap_lead - snap_tip/2)*(slip/2)/snap_prot", "1.40")
    p("groove_roof", "snap_tip/2 + groove_d", "45 deg groove roof rise 0.95")
    # base
    p("shell_wall", "1.6 mm", "collar wall around the cartridge cavity")
    p("cav_w", "collar_w - 2*shell_wall", "cartridge cavity 36.0")
    p("cav_r", "collar_r - shell_wall", "cavity corner radius 1.9")
    p("guide_fit", "0.49 mm", "ASA guide bore diametral clearance (free + FDM undersize); 0.3..0.7")
    p("guide_floor", "6 mm", "tools bottom out on ASA here")
    p("guide_mouth", "0.5 mm", "45 deg lead-in at guide mouths")
    p("rim_ch", "0.4 mm", "base outer top rim and cartridge rim chamfer")
    p("cav_mouth", "0.4 mm", "cavity inner rim lead-in")
    # cartridge
    p("cart_slip", "0.32 mm", "TPU sliding fit in the cavity")
    p("cart_w", "cav_w - cart_slip", "cartridge width 35.68")
    p("cart_r", "cav_r - cart_slip/2", "cartridge corner radius 1.74")
    p("cart_proud", "1.2 mm", "cartridge stands above the base rim")
    p("land_h", "3.5 mm", "TPU grip land height")
    p("land_lead", "0.5 mm", "cone from relief down to land")
    p("land_fit", "-0.05 mm", "TPU land diametral fit (press, eased); -0.15..0.05, judged on prints")
    p("relief_fit", "0.32 mm", "TPU relief diametral fit (sliding)")
    p("hex_land_fit", "0.05 mm", "TPU hex land across-flats fit")
    p("foot_relief", "0.3 mm", "45 deg elephant-foot relief at the land end of each bore")
    p("cart_mouth", "0.5 mm", "45 deg lead-in at the cartridge bore mouths")
    p("bead", "0.6 mm", "cartridge retention bead protrusion")
    p("bead_lead", "2.4 mm", "cartridge bead insertion ramp run")
    p("bead_back", "1.1 mm", "cartridge bead retention face run")
    p("bead_tip", "0.3 mm", "cartridge bead tip flat")
    p("cart_half", "max(land_h + land_lead, bead_lead)", "cartridge reach above = below the bead, 4")
    p("cart_h", "2*cart_half", "cartridge height 8")
    p("cart_top", "base_h + cart_proud", "cartridge top in assembly, 37.2")
    p("bead_z", "cart_top - cart_half", "bead / cavity groove height in assembly, 33.2")
    p("cav_floor", "bead_z - cart_half", "cavity floor, 29.2")
    p("cav_groove_floor", "bead_lead - (bead_lead - bead_tip/2)*(cart_slip/2)/bead", "1.80")
    p("key_w", "2.4 mm", "cartridge key rib width")
    p("key_d", "0.8 mm", "key rib protrusion / slot depth")
    p("key_root", "1 mm", "key rib buried in the cartridge wall")
    p("key_fillet", "0.6 mm", "key rib / slot far-corner fillet")
    p("key_slip", "0.32 mm", "key slot sliding fit")
    # covers
    p("cover_w", "gf_pad", "cover width = body width, flush silhouette")
    p("cover_inner_r", "gf_r - (cover_w - inner_w)/2", "bore corner radius 3.05")
    p("cap_h", "1 mm", "cover roof thickness")
    p("cap_fillet", "1.5 mm", "bore ceiling fillet")
    p("mouth_ch", "0.3 mm", "cover mouth inner lead-in")
    p("seat_ch", "0.2 mm", "cover open-rim outer chamfer")
    p("top_ch", "cap_fillet", "smooth-cover roof (bed) edge 45 deg chamfer; source: R2.5 pillow fillet. <= cap_fillet keeps the 0.95 wall")
    p("max_len", f"{s['max_len']} mm", "longest tool in the set; drives the cover height. 60..200")
    p("tip_clear", "1 mm", "clearance above the longest tool tip")
    p("cover_h", "ceil((guide_floor + max_len + tip_clear + cap_h)/gf_unit)*gf_unit - foot_top",
      "cover height: assembled top quantised to whole 7 mm units")
    p("label_size", "13 mm", "cover label em size")
    p("label_z", "45 mm", "label centre above the cover's open rim")
    p("label_depth", "0.5 mm", "label engrave depth (< wall 0.95)")
    c("parameters.add", name="label", expression=f"'{s['label']}'", unit="text")
    p("wl_size", "4 mm", "base legend em size")
    p("wl_depth", "0.8 mm", "base legend engrave depth")
    p("wl_z", "14 mm", "legend block centre height")
    p("wl_line", f"{s['legend_line_h']} mm", "legend row pitch")
    # stackable cover
    p("stack_fit", "0.22 mm", "PETG sliding fit foot-in-socket (diametral)")
    p("lip_w", "gf_grid", "stacking lip width 42")
    p("lip_r", "gf_r + (lip_w - gf_pad)/2", "stacking lip corner radius 4.25")
    p("stack_cell", "gf_pad - 2*(gf_c1 + gf_c3) + stack_fit", "socket floor opening 36.52")
    p("joint_depth", "0.4 mm", "lid locating recess cone radius = depth")
    p("joint_press", "-0.1 mm", "crush-cone diametral interference")
    p("pin_h", "0.3 mm", "lip crush cone height")
    p("joint_relief", "0.1 mm", "adhesive vent depth")
    p("layout_pitch", "50 mm", "print-layout spacing of the five bodies along +X")


# ---------------------------------------------------------------- base
def base(s: dict) -> None:
    B = "Base"
    rr("FootS0", "gf_pad - 2*(gf_c1 + gf_c3)", "gf_r - gf_c1 - gf_c3", "0 mm")
    c("solid.extrude", sketch="FootS0", distance="gf_c1", taper="45 deg", operation="new", name="FootC1", body_name=B)
    rr("FootS1", "gf_pad - 2*gf_c3", "gf_r - gf_c3", "gf_c1")
    c("solid.extrude", sketch="FootS1", distance="gf_straight", operation="join", targets=[B], name="FootStraight")
    c("solid.extrude", sketch="FootS1", distance="gf_c3", start_offset="gf_straight", taper="45 deg",
      operation="join", targets=[B], name="FootC3")
    rr("BodyS", "gf_pad", "gf_r", "gf_h")
    c("solid.extrude", sketch="BodyS", distance="foot_top - gf_h", operation="join", targets=[B], name="BaseBody")
    rr("CollarS", "collar_w", "collar_r", "foot_top")
    c("solid.extrude", sketch="CollarS", distance="collar_h", operation="join", targets=[B], name="Collar")
    z = "foot_top + snap_z"
    ring_sweep("CollarGroove", "collar_w", "collar_r", z, [
        ("collar_w/2 + 0.5 mm", f"{z} - collar_groove_floor"), ("collar_w/2", f"{z} - collar_groove_floor"),
        ("collar_w/2 - groove_d", f"{z} - snap_tip/2"), ("collar_w/2 - groove_d", f"{z} + snap_tip/2"),
        ("collar_w/2", f"{z} + groove_roof"), ("collar_w/2 + 0.5 mm", f"{z} + groove_roof")], "cut", B)
    rr("CavityS", "cav_w", "cav_r", "cav_floor")
    cut("CavityS", "base_h - cav_floor + 1 mm", B, "Cavity")
    if s["bores"]:
        circles("GuideS", "cav_floor", [(f"{d} mm + guide_fit", x, y) for d, x, y in s["bores"]])
        cut("GuideS", "cav_floor - guide_floor", B, "GuideBores", "negative")
        circles("GuideMouthS", "cav_floor", [(f"{d} mm + guide_fit + 2*guide_mouth", x, y) for d, x, y in s["bores"]])
        cut("GuideMouthS", "guide_mouth", B, "GuideMouths", "negative", "-45 deg")
    if s["hex_bores"]:
        hexes("HexGuideS", "cav_floor", [(f"{af} mm + guide_fit", x, y) for af, x, y in s["hex_bores"]])
        cut("HexGuideS", "cav_floor - guide_floor", B, "HexGuideBores", "negative")
        hexes("HexGuideMouthS", "cav_floor", [(f"{af} mm + guide_fit + 2*guide_mouth", x, y) for af, x, y in s["hex_bores"]])
        cut("HexGuideMouthS", "guide_mouth", B, "HexGuideMouths", "negative", "-45 deg")
    ring_sweep("CavityGroove", "cav_w", "cav_r", "bead_z", [
        ("cav_w/2 - 0.5 mm", "bead_z - cav_groove_floor"), ("cav_w/2", "bead_z - cav_groove_floor"),
        ("cav_w/2 + groove_d", "bead_z - bead_tip/2"), ("cav_w/2 + groove_d", "bead_z + bead_tip/2"),
        ("cav_w/2", "bead_z + groove_roof"), ("cav_w/2 - 0.5 mm", "bead_z + groove_roof")], "cut", B)
    # key slot in the +X cavity wall
    c("sketch.create", plane="XY", name="KeySlotS", offset="cav_floor")
    c("sketch.rectangle.two_point", p0=["cav_w/2 - 1 mm", "-(key_w + key_slip)/2"], p1=["cav_w/2 + key_d", "(key_w + key_slip)/2"])
    c("sketch.finish")
    cut("KeySlotS", "base_h - cav_floor + 1 mm", B, "KeySlot")
    c("solid.fillet", edges=[[18.8, 1.36, 32.5], [18.8, -1.36, 32.5]], radius="key_fillet", name="KeySlotFar", body=B)
    c("solid.fillet", edges=[[18.0, 1.36, 31.0], [18.0, -1.36, 31.0]], radius="0.15 mm", name="KeySlotMouth", body=B)
    rr("CavMouthS", "cav_w + 2*cav_mouth", "cav_r + cav_mouth", "base_h")
    cut("CavMouthS", "cav_mouth", B, "CavityMouth", "negative", "-45 deg")
    c("solid.chamfer", edges=[[0, 19.6, 36]], distance="rim_ch", name="BaseRim", body=B)
    legend(s, B)


def legend(s: dict, body: str) -> None:
    rows, pos = s["rows"], s["pos"]
    n = len(rows)
    row_y = [sum(pos[k][1] for k in row) / len(row) for row in rows]
    flat_half = 41.5 / 2 - 4.0
    for face, order, origin, xdir in (
        ("S", sorted(range(n), key=lambda i: -row_y[i]), [0, -20.75, 0], [1, 0, 0]),
        ("N", sorted(range(n), key=lambda i: row_y[i]), [0, 20.75, 0], [-1, 0, 0]),
    ):
        c("sketch.create", plane={"origin": origin, "x_dir": xdir, "y_dir": [0, 0, 1]}, name=f"Legend{face}S")
        for line, ri in enumerate(order):
            k_z = (n - 1) / 2 - line  # rows above/below the block centre
            for k in rows[ri]:
                limit = flat_half - 0.31 * 4.0 * len(k) - 0.3
                lat = max(-limit, min(limit, pos[k][0]))
                u = lat if face == "S" else -lat
                c("sketch.text", text=k, at=[round(u, 3), f"wl_z + ({k_z})*wl_line"], height=f"wl_size*{CAP}",
                  font=LEGEND_FONT, align="center", vertical_align="middle")
        c("sketch.finish")
        cut(f"Legend{face}S", "wl_depth", body, f"Legend{face}", "negative")


# ---------------------------------------------------------------- insert (print pose: top face down)
def insert(s: dict) -> None:
    B = "Insert"
    rr("CartS", "cart_w", "cart_r", "0 mm")
    c("solid.extrude", sketch="CartS", distance="cart_h", operation="new", name="Cartridge", body_name=B)
    c("solid.chamfer", edges=[[0, 17.84, 0]], distance="rim_ch", name="CartBedRim", body=B)
    c("solid.chamfer", edges=[[0, 17.84, 8]], distance="rim_ch", name="CartTopRim", body=B)
    # key rib on +X, between the two rim chamfers (the source trims it there too)
    rr("KeyRibS", "key_d + key_root", "key_fillet", "rim_ch", cx="cart_w/2 + key_d/2 - key_root/2", h="key_w")
    c("solid.extrude", sketch="KeyRibS", distance="cart_h - 2*rim_ch", operation="join", targets=[B], name="KeyRib")
    zb = "(cart_h - cart_half)"
    ring_sweep("CartBead", "cart_w", "cart_r", zb, [
        ("cart_w/2 - 0.5 mm", f"{zb} + bead_lead"), ("cart_w/2", f"{zb} + bead_lead"),
        ("cart_w/2 + bead", f"{zb} + bead_tip/2"), ("cart_w/2 + bead", f"{zb} - bead_tip/2"),
        ("cart_w/2", f"{zb} - bead_back"), ("cart_w/2 - 0.5 mm", f"{zb} - bead_back")], "join", B)
    rb = [(d, x, -y) for d, x, y in s["bores"]]  # print pose: rotated 180 deg about X
    hb = [(a, x, -y) for a, x, y in s["hex_bores"]]
    relief_h = "cart_h - land_h - land_lead"
    if rb:
        circles("ReliefS", "0 mm", [(f"{d} mm + relief_fit", x, y) for d, x, y in rb])
        cut("ReliefS", relief_h, B, "Relief")
        cut("ReliefS", "land_lead", B, "LandLeadIn", taper="-atan((relief_fit - land_fit)/2/land_lead)", start=relief_h)
        circles("LandS", "0 mm", [(f"{d} mm + land_fit", x, y) for d, x, y in rb])
        cut("LandS", "cart_h + 1 mm", B, "Land")
        circles("FootReliefS", "cart_h", [(f"{d} mm + land_fit + 2*foot_relief", x, y) for d, x, y in rb])
        cut("FootReliefS", "foot_relief", B, "FootRelief", "negative", "-45 deg")
        circles("BoreMouthS", "0 mm", [(f"{d} mm + relief_fit + 2*cart_mouth", x, y) for d, x, y in rb])
        cut("BoreMouthS", "cart_mouth", B, "BoreMouth", taper="-45 deg")
    if hb:
        hexes("HexReliefS", "0 mm", [(f"{a} mm + relief_fit", x, y) for a, x, y in hb])
        cut("HexReliefS", relief_h, B, "HexRelief")
        cut("HexReliefS", "land_lead", B, "HexLandLeadIn",
            taper="-atan((relief_fit - hex_land_fit)/2/land_lead)", start=relief_h)
        hexes("HexLandS", "0 mm", [(f"{a} mm + hex_land_fit", x, y) for a, x, y in hb])
        cut("HexLandS", "cart_h + 1 mm", B, "HexLand")
        hexes("HexFootReliefS", "cart_h", [(f"{a} mm + hex_land_fit + 2*foot_relief", x, y) for a, x, y in hb])
        cut("HexFootReliefS", "foot_relief", B, "HexFootRelief", "negative", "-45 deg")
        hexes("HexMouthS", "0 mm", [(f"{a} mm + relief_fit + 2*cart_mouth", x, y) for a, x, y in hb])
        cut("HexMouthS", "cart_mouth", B, "HexMouth", taper="-45 deg")


# ---------------------------------------------------------------- covers (print pose: roof down)
def cover(B: str, pre: str, stack: bool) -> None:
    rr(pre + "OuterS", "cover_w", "gf_r", "0 mm")
    c("solid.extrude", sketch=pre + "OuterS", distance="cover_h", operation="new", name=pre + "Shell", body_name=B)
    if not stack:
        c("solid.chamfer", edges=[[0, 20.75, 0]], distance="top_ch", name=pre + "RoofEdge", body=B)
    c("solid.chamfer", edges=[[0, 20.75, s_cover_h]], distance="seat_ch", name=pre + "SeatChamfer", body=B)
    rr(pre + "BoreS", "inner_w", "cover_inner_r", "cover_h")
    cut(pre + "BoreS", "cover_h - cap_h", B, pre + "Bore", "negative")
    c("solid.fillet", edges=[[0, 19.8, 1.0]], radius="cap_fillet", name=pre + "CeilingFillet", body=B)
    rr(pre + "MouthS", "inner_w + 2*mouth_ch", "cover_inner_r + mouth_ch", "cover_h")
    cut(pre + "MouthS", "mouth_ch", B, pre + "MouthLeadIn", "negative", "-45 deg")
    zt = "(cover_h - snap_z)"
    ring_sweep(pre + "SnapBead", "inner_w", "cover_inner_r", zt, [
        ("inner_w/2 + 0.5 mm", f"{zt} + snap_lead"), ("inner_w/2", f"{zt} + snap_lead"),
        ("inner_w/2 - snap_prot", f"{zt} + snap_tip/2"), ("inner_w/2 - snap_prot", f"{zt} - snap_tip/2"),
        ("inner_w/2", f"{zt} - snap_back"), ("inner_w/2 + 0.5 mm", f"{zt} - snap_back")], "join", B)
    c("sketch.create", plane={"origin": [0, -20.75, 0], "x_dir": [0, 0, -1], "y_dir": [1, 0, 0]}, name=pre + "LabelS")
    c("sketch.text", text_expression="label", at=["label_z - cover_h", "0 * label_size"], height=f"label_size*{CAP}", font=LABEL_FONT,
      align="center", vertical_align="middle")
    c("sketch.finish")
    cut(pre + "LabelS", "label_depth", B, pre + "Label", "negative")


PINS = [(19.06, 0.0), (-19.06, 0.0), (0.0, 19.06), (0.0, -19.06), (19.06, 5.0)]  # 4 per cell + key pin
PIN_EXPR = [("stack_cell/2 + 0.8 mm", "0 mm"), ("-(stack_cell/2 + 0.8 mm)", "0 mm"), ("0 mm", "stack_cell/2 + 0.8 mm"),
            ("0 mm", "-(stack_cell/2 + 0.8 mm)"), ("stack_cell/2 + 0.8 mm", "min(5 mm, stack_cell/6)")]


def stack_joint() -> None:
    for i, (x, y) in enumerate(PIN_EXPR, 1):
        c("solid.cone", radius="joint_depth", height="joint_depth", base=[x, y, "0 mm"], operation="cut",
          targets=["StackLid"], name=f"LidRecess{i}")
    for i, sign in enumerate((-1, 1), 1):
        c("sketch.create", plane={"origin": [0, -7, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=f"VentS{i}")
        xc = f"{'-' if sign < 0 else ''}(stack_cell/2 + 1 mm)"
        c("sketch.line", points=[[f"{xc} - joint_relief", "0 * joint_relief"], [f"{xc} + joint_relief", "0 * joint_relief"],
                                 [xc, "joint_relief"]], closed=True)
        c("sketch.finish")
        cut(f"VentS{i}", "0.8 mm", "StackLid", f"Vent{i}")
    # stacking lips: socket-mouth down, joint face up
    B = "StackLips"
    rr("LipS", "lip_w", "lip_r", "0 mm")
    c("solid.extrude", sketch="LipS", distance="gf_h", operation="new", name="Lip", body_name=B)
    rr("SocketMidS", "gf_pad - 2*gf_c3 + stack_fit", "gf_r - gf_c3 + stack_fit/2", "gf_c3")
    cut("SocketMidS", "gf_c3 + 0.05 mm", B, "SocketBevel", "negative", "45 deg")
    cut("SocketMidS", "gf_straight", B, "SocketStraight")
    rr("SocketLowS", "gf_pad - 2*gf_c3 + stack_fit", "gf_r - gf_c3 + stack_fit/2", "gf_h - gf_c1")
    cut("SocketLowS", "gf_c1 + 0.05 mm", B, "SocketFloorBevel", taper="-45 deg")
    for i, (x, y) in enumerate(PIN_EXPR, 1):
        c("solid.cone", radius="joint_depth - joint_press/2", height="pin_h", base=[x, y, "gf_h"], operation="join",
          targets=[B], name=f"LipPin{i}")


MATERIALS = {  # name: (density g/cm3, colour, bodies) -- material per printed part, as in the source README
    "ASA": (1.07, "#3a3f46", ["Base"]),
    "TPU": (1.21, "#d9822b", ["Insert"]),
    "PETG": (1.27, "#9fc6e0", ["Cover", "StackLid", "StackLips"]),
}


def materials() -> None:
    for name, (rho, colour, bodies) in MATERIALS.items():
        c("material.create", name=name, density_g_cm3=rho, color=colour)
        c("material.assign", bodies=bodies, material=name)


def build(variant: str) -> list[dict]:
    global s_cover_h
    sets = json.loads((HERE / "sets.json").read_text())
    s = sets[variant]
    C.clear()
    parameters(s)
    base(s)
    insert(s)
    L = s["max_len"]
    s_cover_h = math.ceil((6 + L + 1 + 1) / 7) * 7 - 24
    cover("Cover", "Cov", False)
    cover("StackLid", "Lid", True)
    stack_joint()
    for i, b in enumerate(("Insert", "Cover", "StackLid", "StackLips"), 1):
        c("solid.move", bodies=[b], translate=[f"{i}*layout_pitch", "0 mm", "0 mm"], name=f"Layout{b}")
    materials()
    for fav in ("max_len", "label", "guide_fit", "land_fit", "relief_fit", "slip", "stack_fit", "layout_pitch"):
        c("parameters.favorite", name=fav)
    return C


s_cover_h = 0.0
if __name__ == "__main__":
    v = sys.argv[1]
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / f"build_{v}.json"
    out.write_text(json.dumps({"commands": build(v)}, indent=0))
    print(out, len(C))
