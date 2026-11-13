# /// script
# requires-python = ">=3.11"
# dependencies = ["reportlab>=4.4,<5", "ezdxf>=1.4,<2"]
# ///
"""Read the saved native design; generate A4 instructions and vector drawings, not CAD.

Run: uv run --no-project models/rolling_eurobox_cupboard_columns/assembly_instructions.py
Add --native for a separate native-CAD-view edition (run under the CAD lock).
"""
import argparse
import ast
from collections import Counter
from datetime import date
import hashlib
import json
import math
import operator
from pathlib import Path
import re
import zipfile

from reportlab.graphics import renderPDF, renderSVG
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "exports" / HERE.name
SOURCE = HERE / "rolling_cupboard_columns.solidcraft"
INK = colors.HexColor("#243444")
WOOD = colors.HexColor("#ead6b6")
BLUE = colors.HexColor("#24658b")
GREEN = colors.HexColor("#447967")
GRAY = colors.HexColor("#e9edf0")
W, H = A4
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow}


def read_design():
    with zipfile.ZipFile(SOURCE) as archive:
        document = json.loads(archive.read("document.json"))
    expressions = {p["name"]: p["expr"] for p in document["params"]}
    values = {}

    def evaluate(expression):
        def visit(node):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.Name):
                if node.id not in values:
                    values[node.id] = evaluate(expressions[node.id])
                return values[node.id]
            if isinstance(node, ast.BinOp) and type(node.op) in OPS:
                return OPS[type(node.op)](visit(node.left), visit(node.right))
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
                return (-1 if isinstance(node.op, ast.USub) else 1) * visit(node.operand)
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ("sqrt", "atan") and len(node.args) == 1):
                return getattr(math, node.func.id)(visit(node.args[0]))
            raise ValueError(f"Unsupported native expression: {expression}")
        text = re.sub(r"\b(mm|deg)\b", "", str(expression)).replace("^", "**")
        return visit(ast.parse(text.strip(), mode="eval").body)

    parts = {}
    braces = []
    for feature in document["features"]:
        name = feature.get("name", "")
        if feature.get("suppressed"):
            continue
        if feature["type"] == "move":
            targets = parts.keys() & set(feature.get("bodies", []))
            if targets:
                if evaluate(feature.get("angle", 0)) != 0:
                    raise ValueError("Rotated timber needs explicit drawing support")
                delta = tuple(evaluate(v) for v in feature.get("translate", (0, 0, 0)))
                for target in targets:
                    low, size = parts[target]
                    parts[target] = (tuple(a+b for a,b in zip(low, delta)), size)
            continue
        if feature["type"] != "box":
            continue
        if (name.endswith(("_rail", "_post", "_caster_pad"))
                or name.startswith(("Runner_", "Tool_ledger_"))):
            low = tuple(evaluate(v) for v in feature["corner"])
            size = tuple(evaluate(feature[k]) for k in ("length", "width", "height"))
            parts[name] = (low, size)
        if "brace" in name:
            braces.append((name, evaluate(feature["height"])))
    for name in ("bay_w", "tool_bay_w", "frame_d", "head_gap", "tool_gap",
                 "overall_h", "frame_w", "tool_cx", "crate_cx"):
        evaluate(name)
    # This printed guide is for this revision, not silently for a changed layout.
    expected = {"bay_w": 308, "tool_bay_w": 308, "frame_d": 448,
                "head_gap": 18, "tool_gap": 3, "overall_h": 1479, "frame_w": 688}
    if any(values[k] != v for k, v in expected.items()) or len(parts) != 58:
        raise ValueError("Native layout changed; revise instructions before publishing")
    assert sum(n.endswith("_post") for n in parts) == 6
    assert sum(n.startswith("Runner_") for n in parts) == 22
    assert sum(n.startswith("Tool_ledger_") for n in parts) == 16
    assert len(braces) == 6
    for prefix, count, left, right in (("Runner", 11, -320, -32), ("Tool_ledger", 8, 12, 300)):
        for i in range(1, count+1):
            for hand, expected_x in (("Left", left), ("Right", right)):
                name = f"{prefix}_{i:02}_{hand}"
                assert parts[name][0][0] == expected_x, (name, parts[name][0], expected_x)
    return document, parts, braces


def label(d, x, y, text, size=9, anchor="middle", color=INK):
    d.add(String(x, y, str(text), fontName="Helvetica", fontSize=size,
                 textAnchor=anchor, fillColor=color))


def line(d, a, b, color=INK, width=0.6):
    d.add(Line(*a, *b, strokeColor=color, strokeWidth=width))


def dim(d, a, b, text, offset=18):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx, dy)
    ux, uy = dx/length, dy/length
    nx, ny = -uy, ux
    aa, bb = (a[0]+nx*offset, a[1]+ny*offset), (b[0]+nx*offset, b[1]+ny*offset)
    line(d, a, (aa[0]+nx*3, aa[1]+ny*3), BLUE, 0.4)
    line(d, b, (bb[0]+nx*3, bb[1]+ny*3), BLUE, 0.4)
    line(d, aa, bb, BLUE)
    for point, sign in ((aa, 1), (bb, -1)):
        for side in (-1, 1):
            line(d, point, (point[0]+sign*ux*4+nx*side*1.6,
                           point[1]+sign*uy*4+ny*side*1.6), BLUE)
    label(d, (aa[0]+bb[0])/2+nx*7, (aa[1]+bb[1])/2+ny*7, text, 8, color=BLUE)


def rectangle(d, x, y, w, h, fill=WOOD):
    d.add(Rect(x, y, w, h, fillColor=fill, strokeColor=INK, strokeWidth=0.5))


def iso_faces(boxes):
    # Split at box boundaries so long rails cannot paint over nearer parts.
    cuts = [sorted({low[axis]+end*size[axis] for low,size in boxes.values()
                    for end in (0,1)}) for axis in range(3)]
    faces = []
    for name, (low, size) in boxes.items():
        high = tuple(a+b for a,b in zip(low,size))
        for fixed, side, u, v in ((1,0,0,2), (0,1,1,2), (2,1,0,1)):
            us = [a for a in cuts[u] if low[u] <= a <= high[u]]
            vs = [a for a in cuts[v] if low[v] <= a <= high[v]]
            for a,b in zip(us,us[1:]):
                for c,e in zip(vs,vs[1:]):
                    vertices = []
                    for first,second in ((a,c),(b,c),(b,e),(a,e)):
                        point = list(low)
                        point[fixed] = high[fixed] if side else low[fixed]
                        point[u],point[v] = first,second
                        vertices.append(tuple(point))
                    edges = (c==low[v], b==high[u], e==high[v], a==low[u])
                    faces.append((name, vertices, edges))
    faces.sort(key=lambda face: sum(x-y+z for x,y,z in face[1])/4)
    return faces


def view(parts, mode, width=510, height=470, selected=None):
    d = Drawing(width, height)
    if mode == "iso":
        scale, origin = 0.24, (252, 65)
        d.height = 520
        def project(v):
            x, y, z = v
            return origin[0]+scale*(0.866*x+0.866*y), origin[1]+scale*(-0.5*x+0.5*y+z)
        boxes = {n:p for n,p in parts.items() if selected is None or selected(n)}
        for name, vertices, edges in iso_faces(boxes):
            base = GREEN if name.startswith("Tool_ledger") else WOOD
            projected = [project(v) for v in vertices]
            d.add(Polygon([coord for point in projected for coord in point],
                          fillColor=base, strokeColor=base, strokeWidth=0.2))
            for i, boundary in enumerate(edges):
                if boundary:
                    line(d, projected[i], projected[(i+1)%4], INK, 0.35)
        dim(d, project((-344,-224,1479)), project((344,-224,1479)), "688 overall timber width", 28)
        dim(d, project((344,-224,1479)), project((344,224,1479)), "448 depth", 28)
        dim(d, project((-344,-224,0)), project((-344,-224,1479)), "1479 floor to top", 32)
        for point, end, caption in (
            ((-344,-224,840), (16,320), "A: 1300 post"),
            ((-320,0,739), (16,200), "D: 448 crate runner"),
            ((12,0,734), (400,280), "E: 448 / 8 x 20"),
            ((320,0,734), (400,195), "F: 448 / 20 x 20"),
            ((0,0,113), (400,65), "C: 400 ring infill"),
        ):
            line(d, project(point), end, BLUE, 0.45)
            label(d, end[0], end[1]+5, caption, 8, "start", BLUE)
        label(d, 255, 8, "Front / open access (Y-). Timber-only axonometric; casters and bracing omitted.", 8)
    else:
        scale = 0.55 if mode == "plan" else 0.29
        origin = (255, 80 if mode == "plan" else 28)
        def project(v):
            if mode == "plan": return origin[0]+v[0]*scale, origin[1]+(v[1]+224)*scale
            if mode == "front": return origin[0]+v[0]*scale, origin[1]+v[2]*scale
            return origin[0]+v[1]*scale, origin[1]+v[2]*scale
        for name,(lo,size) in parts.items():
            if selected and not selected(name): continue
            if mode == "plan": axes=(0,1)
            elif mode == "front": axes=(0,2)
            else: axes=(1,2)
            a = project(lo)
            rectangle(d,*a,size[axes[0]]*scale,size[axes[1]]*scale,
                      GREEN if name.startswith("Tool_ledger") else WOOD)
    return d, project


def runner_elevation(parts):
    """Front projection of all 38 rails; dimensions come from native faces."""
    d = Drawing(510, 650)
    scale, ox, oy = 0.42, 255, 60
    x = lambda value: ox + value * scale
    y = lambda value: oy + (value - 135) * scale
    for name, (low, size) in parts.items():
        if name.endswith(("_rail", "_post")):
            rectangle(d, x(low[0]), y(low[2]), size[0]*scale, size[2]*scale, None)
    label(d, 85, 643, "Level / top height", 9)
    label(d, 425, 643, "Level / top height", 9)
    for prefix, count, side, pitch_x, gap_x in (
        ("Runner", 11, "crate", 176, 218),
        ("Tool_ledger", 8, "tool", 310, 352),
    ):
        color = BLUE if side == "crate" else GREEN
        label(d, pitch_x, 628, "Pitch", 8, color=color)
        label(d, gap_x, 628, "Clear", 8, color=color)
        levels = []
        for i in range(1, count+1):
            for hand in ("Left", "Right"):
                low, size = parts[f"{prefix}_{i:02}_{hand}"]
                rectangle(d, x(low[0]), y(low[2]), size[0]*scale, size[2]*scale, color)
            low, size = parts[f"{prefix}_{i:02}_Left"]
            bottom, top = low[2], low[2]+size[2]
            levels.append((bottom, top))
            if side == "crate":
                label(d, 98, y(top)-2, f"C{i}  {top-135:g}", 9, "end", color)
                line(d, (101, y(top)), (x(low[0]), y(top)), color, 0.4)
            else:
                right, _ = parts[f"{prefix}_{i:02}_Right"]
                label(d, 412, y(top)-2, f"T{i}  {top-135:g}", 9, "start", color)
                line(d, (x(right[0]+20), y(top)), (409, y(top)), color, 0.4)
        for (bottom, top), (next_bottom, next_top) in zip(levels, levels[1:]):
            for column, low, high in ((pitch_x, top, next_top), (gap_x, top, next_bottom)):
                line(d, (column, y(low)), (column, y(high)), color, 0.5)
                for level in (low, high):
                    line(d, (column-3, y(level)), (column+3, y(level)), color, 0.5)
                label(d, column+5, (y(low)+y(high))/2-2, f"{high-low:g}", 8, "start", color)
        # Match the paired rails, not only the drawn left member.
        for i in range(1, count+1):
            a, sa = parts[f"{prefix}_{i:02}_Left"]
            b, sb = parts[f"{prefix}_{i:02}_Right"]
            assert a[2] == b[2] and sa[2] == sb[2] == 20
        expected_pitches = ([146]*4+[101]*6 if side == "crate" else [198]*3+[143]*4)
        assert [b[1]-a[1] for a,b in zip(levels, levels[1:])] == expected_pitches
    line(d, (105, y(135)), (405, y(135)), INK, 0.8)
    label(d, 255, 31, "0 = bottom-ring top / post bottom = 135 above floor", 9)
    label(d, 255, 17, "C1 underside: 0. T1 underside: -5. All rails: 20 high.", 9)
    label(d, 255, 3, "11 crate pairs (blue) + 8 toolbox pairs (green). Frame shown as outlines.", 9)
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true", help="Export native CAD linework into a separate guide")
    args = parser.parse_args()
    document, parts, braces = read_design()
    output = OUT / "native_cad" if args.native else OUT
    output.mkdir(parents=True, exist_ok=True)
    source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    stamp = source_hash[:16]
    native = None
    if args.native:
        from native_views import NativeViews
        native = NativeViews(SOURCE, parts, output / "views", INK)
    pdf = output / "assembly_instructions_A4.pdf"
    c = Canvas(str(pdf), pagesize=A4)
    c.setTitle("Rolling Eurobox cupboard - A4 assembly and dimension guide")
    if native:
        c.setTitle("Rolling Eurobox cupboard - native CAD views - A4 assembly guide")
    c.setAuthor("SolidCraft model documentation")
    style = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14, textColor=INK)
    page = 0

    def start(title, subtitle):
        nonlocal page
        page += 1
        c.setFillColor(INK); c.setFont("Helvetica-Bold", 19)
        c.drawString(36,H-48,title)
        c.setFont("Helvetica",10); c.drawString(36,H-68,subtitle)
        c.setStrokeColor(INK); c.line(36,H-80,W-36,H-80)
        c.setFont("Helvetica",8)
        c.drawString(36,24,f"11 crates / 8 cases | {date.today().isoformat()} | Native SHA256 {stamp}")
        if native:
            c.drawString(36, 36, "Native CAD linework / PDF dimension overlays - not to scale")
        c.drawRightString(W-36,24,f"{page} / 5")

    def text(y, content, x=40, width=515):
        para = Paragraph(content,style)
        _, height = para.wrap(width,H)
        para.drawOn(c,x,y-height)
        return y-height-12

    def table(y, rows, widths):
        t=Table(rows,colWidths=widths,repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
            ("FONTNAME",(0,1),(-1,-1),"Helvetica"),
            ("FONTSIZE",(0,0),(-1,-1),9),
            ("LEADING",(0,0),(-1,-1),12),
            ("BACKGROUND",(0,0),(-1,0),GRAY),
            ("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#b8c2c9")),
            ("TOPPADDING",(0,0),(-1,-1),4),
            ("BOTTOMPADDING",(0,0),(-1,-1),4),
            ("VALIGN",(0,0),(-1,-1),"TOP")]))
        _,h=t.wrap(515,H); t.drawOn(c,40,y-h)
        return y-h-10

    def drawing(d,name,y,pdf_scale=1):
        if native:
            native.replace_geometry(d, name)
        renderSVG.drawToFile(d,str(output/f"{name}.svg"))
        # Preserve printed label sizes when compacting the projection geometry.
        labels = [item for item in d.contents if isinstance(item, String)]
        for item in labels:
            item.fontSize /= pdf_scale
        c.saveState()
        c.translate(42+(510-510*pdf_scale)/2,y)
        c.scale(pdf_scale,pdf_scale)
        renderPDF.draw(d,c,0,0)
        c.restoreState()
        for item in labels:
            item.fontSize *= pdf_scale

    start("Rolling Eurobox cupboard", "A4 assembly / layout guide - dimensions in mm; do not scale drawings")
    d,p=view(parts,"iso")
    drawing(d,"01_dimensioned_3d",235)
    y=text(228,"688 W x 448 D x 1479 H. Units: mm. A4 portrait, 100%.")
    text(y,"<b>Unrated design.</b> Verify real-box fit, joints, fixings and anti-tip restraint before loading. Steel: CAD 2 mm / purchased 4 mm; crossing details require revision.")
    c.showPage()

    start("01 / Parts and hardware", "Finished lengths in mm; bracing connections unresolved")
    rows=[["ID / material", "Qty", "Section", "Length / use"],
          ["A / spruce", "6", "24 x 44", "1300 - front/rear posts"],
          ["B / spruce", "4", "24 x 44", "688 - ring front/rear"],
          ["C / spruce", "6", "24 x 44", "400 - ring left/middle/right"],
          ["D / pine", "22", "20 x 20", "448 - crate runners (11 pairs)"],
          ["E / beech", "7", "8 x 20", "448 - tool left rails, levels 2-8"],
          ["E0 / beech", "1", "8 x 20", "400 - tool left rail, level 1"],
          ["F / pine", "7", "20 x 20", "448 - tool right rails, levels 2-8"],
          ["F0 / pine", "1", "20 x 20", "400 - tool right rail, level 1"],
          ["G / plywood", "4", "18 thick", "80 x 80 - caster pads"]]
    y=table(735,rows,[135,35,85,260])
    y=table(y,[["Stock", "Qty", "Cuts per length"],["Spruce 24 x 44 x 2500","6","1300 + 688 + 400"],["Pine 20 x 20 x 2000","6","4 x 448"],["Pine 20 x 20 x 2000","1","3 x 448 + 400"],["Pine 20 x 20 x 2000","1","2 x 448"],["Beech 8 x 20 x 1000","3","2 x 448"],["Beech 8 x 20 x 1000","1","448 + 400"]],[210,40,265])
    y=table(y,[["Caster / pad", "mm / position", "Bracing", "mm / position"],
        ["Pads, 4; corner-flush","80 x 80 x 18","Centreline Z","91 / 1435"],
        ["Caster / wheel height","73 / dia. 50","Rear X endpoints","+/-332"],
        ["Plate / pad inset","60 x 60 / 10","Side Y endpoints","+/-202"],
        ["Edge to caster centre","40","Strip width","20"],
        ["Centre spacing W x D","608 x 368","CAD / bought thick.","2 / 4"],
        ["CAD centres X / Y","+/-304 / +/-184","Steel stock","6 x 2000"],
        ["Hole pitch / dia.*","46 / 6.2","",""],
        ["Braked / unbraked","2 front / 2 rear","",""]],[140,120,130,125])
    y=table(y,[["X bracing", "Qty", "CAD strip length", "Centreline span"],
        ["Rear","2",f"{next(v for n,v in braces if n.startswith('Rear')):.1f}","664 across / 1344 rise"],
        ["Left + right sides","4",f"{next(v for n,v in braces if n.startswith('Left')):.1f}","404 depth / 1344 rise"]],[150,40,120,205])
    text(y,"Sections: posts 24 across / 44 deep; rails 44 high; toolbox rails 20 high. Stock: 3 mm kerf + 20 mm trim. *Verify actual holes. Brace lengths exclude connections; not drilling dimensions. Products: BOM.md.")
    c.showPage()

    start("02 / Frame projections", "Front, right side and plan; containers, runners and bracing omitted")
    d,p=view(parts,"plan",height=440,selected=lambda n:n.startswith("Bottom_") or n.endswith("_post"))
    dim(d,p((-344,224,0)),p((344,224,0)),"688 overall",25)
    dim(d,p((-344,-224,0)),p((-344,224,0)),"448 overall",25)
    dim(d,p((-320,-224,0)),p((-12,-224,0)),"308 clear",-28)
    dim(d,p((12,-224,0)),p((320,-224,0)),"308 clear",-28)
    dim(d,p((344,-200,0)),p((344,200,0)),"400 ring infill",-28)
    label(d,255,14,"Front (Y-) - full-width 688 rail; three 400 infills between front/rear rails",9)
    drawing(d,"02_plan_dimensions",70,pdf_scale=0.6)
    text(55,"X chain: 24 / 308 / 24 / 308 / 24. Infill starts: 0 / 332 / 664. Ring diagonal: 821.0.")
    select=lambda n:n.endswith(("_rail","_post","_caster_pad"))
    d,p=view(parts,"front",width=510,height=490,selected=select)
    # Move the front projection left; compose side separately.
    for item in d.contents:
        if hasattr(item,"x"): item.x-=95
    # Dimension projection uses the same shifted coordinate system.
    q=lambda v:(p(v)[0]-95,p(v)[1])
    dim(d,q((-344,0,0)),q((-344,0,1479)),"1479",22)
    dim(d,q((344,0,135)),q((344,0,1435)),"1300 post",-22)
    dim(d,q((-344,0,1479)),q((344,0,1479)),"688",22)
    # Draw side components directly to avoid duplicate overlapped rear/front faces.
    for n,(lo,size) in parts.items():
        if n.startswith("Right_") and n.endswith("_post") or n in ("Bottom_Right_rail","Top_Right_rail"):
            rectangle(d,385+lo[1]*0.29,28+lo[2]*0.29,size[1]*0.29,size[2]*0.29)
    r=lambda v:(385+v[1]*0.29,28+v[2]*0.29)
    dim(d,r((0,-224,1479)),r((0,224,1479)),"448",22)
    dim(d,r((0,-180,135)),r((0,180,135)),"360 between posts",-24)
    label(d,160,8,"FRONT - two clear bays",9)
    label(d,385,8,"RIGHT SIDE",9)
    drawing(d,"03_front_side_frame",330,pdf_scale=0.85)
    table(328,[["Floor Z","Pad bottom","Ring bottom","Post bottom","Post top","Ring top"],
        ["mm","73","91","135","1435","1479"]],[70,88,88,93,88,88])
    c.showPage()

    start("03 / All runners and vertical spacing", "Front elevation. Top heights are measured from the bottom-ring top, not the floor.")
    d=runner_elevation(parts)
    drawing(d,"06_all_runner_spacing",85)
    sheet=Canvas(str(output/"runner_spacing_A4.pdf"),pagesize=A4)
    sheet.setTitle("All runners and vertical spacing")
    sheet.setFont("Helvetica-Bold",17)
    sheet.drawString(36,H-48,"All runners and vertical spacing")
    sheet.setFont("Helvetica",10)
    sheet.drawString(36,H-68,"mm. Top heights from bottom-ring top. Add 135 for floor heights.")
    renderPDF.draw(d,sheet,42,85)
    sheet.setFont("Helvetica",9)
    sheet.drawString(40,62,"Pitch = top to top. Clear = lower rail top to next rail underside.")
    sheet.drawString(40,46,"All rails 448 long except the lowest toolbox pair: 400, inset 24 at each end.")
    sheet.showPage(); sheet.save()
    text(76,"Pitch = top to top. Clear = lower top to next underside. Floor height = marked height + 135.")
    c.showPage()

    start("04 / Runner sections and heights", "Datum: bottom-ring top = 0. Two rails per level.")
    d=Drawing(510,150)
    for shift,tool in ((0,False),(270,True)):
        s=0.52; ox=shift+22
        for x in (0,332): rectangle(d,ox+x*s,30,24*s,75)
        rectangle(d,ox+24*s,50,(8 if tool else 20)*s,20*s,GREEN if tool else BLUE)
        rectangle(d,ox+312*s,50,20*s,20*s,GREEN if tool else BLUE)
        dim(d,(ox+24*s,105),(ox+332*s,105),"308 bay",15)
        dim(d,(ox+(32 if tool else 44)*s,50),(ox+312*s,50),
            "280 clear" if tool else "268 clear",-15)
        label(d,shift+118,8,"Toolbox: 8 x 20 left / 20 x 20 right" if tool else "Crates: 20 x 20 both sides",8)
    drawing(d,"07_runner_sections",550)
    crate=[]; tools=[]
    for prefix,count,records in (("Runner",11,crate),("Tool_ledger",8,tools)):
        for i in range(1,count+1):
            lo,size=parts[f"{prefix}_{i:02}_Left"]
            h=(120 if i<=4 else 75) if prefix=="Runner" else (175 if i<=3 else 120)
            feet=lo[2]+(8 if prefix=="Runner" else 5)
            records.append((i,h,lo[2],lo[2]+20,feet,feet+h))
    rows=[["Crate", "Box H", "Rail bottom / top", "Tool", "Case H", "Rail bottom / top"]]
    for i,crate_level in enumerate(crate):
        ci,ch,cb,ct,*_=crate_level
        right=["-", "-", "-"]
        if i<len(tools):
            ti,th,tb,tt,*_=tools[i]
            right=[f"T{ti}",str(th),f"{tb-135:g} / {tt-135:g}"]
        rows.append([f"C{ci}",str(ch),f"{cb-135:g} / {ct-135:g}"]+right)
    y=table(525,rows,[45,50,157,45,50,168])
    y=table(y,[["Fit / clearance", "Crates", "Toolboxes"],["Rail length / top above feet","448 / 12","448 (T1: 400) / 15"],["Bearing L,R / foot gap L,R","6,6 / 4,4","4,16 / 4,21"],["Next rail gap / top-ring gap","18 / 27","18 / 14"]],[210,110,195])
    text(y,"T1 end insets: 24. Verify real undersides; foot uncertainty 2-3 mm. Toolbox latches face right; withdraw closed before opening.")
    c.showPage(); c.save()
    # One behavioral self-check: all native support levels obey the advertised contact/gap rules.
    assert crate[0][2] == 135 and crate[-1][-1] == 1408
    assert tools[0][2] == 130 and tools[-1][-1] == 1421
    assert all(b[2]-a[-1] == 18 for a,b in zip(crate,crate[1:]))
    assert all(b[2]-a[-1] == 18 for a,b in zip(tools,tools[1:]))
    counts=Counter(tuple(sorted(size)) for n,(_,size) in parts.items() if not n.endswith("_caster_pad"))
    assert counts == Counter({(24,44,1300):6,(24,44,688):4,(24,44,400):6,
                             (20,20,448):29,(20,20,400):1,(8,20,448):7,(8,20,400):1})
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == source_hash, "Source changed during export"
    print(f"Created {pdf} ({page} A4 pages), runner_spacing_A4.pdf and 5 current SVG sheets; native cut list and support checks passed.")


if __name__ == "__main__":
    main()
