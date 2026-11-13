"""Export native CAD linework for the guide; never save or rebuild the source design.

Called by assembly_instructions.py --native, under the workstation CAD lock.
"""
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import ezdxf
from reportlab.graphics.shapes import Line, Polygon, Rect


def clip_segment(a, b, bounds):
    """Liang-Barsky clipping in native view millimetres, for runner detail crops."""
    xmin, ymin, xmax, ymax = bounds
    dx, dy = b[0] - a[0], b[1] - a[1]
    start, end = 0.0, 1.0
    for p, q in ((-dx, a[0]-xmin), (dx, xmax-a[0]),
                 (-dy, a[1]-ymin), (dy, ymax-a[1])):
        if p == 0:
            if q < 0:
                return None
        elif p < 0:
            start = max(start, q/p)
        else:
            end = min(end, q/p)
        if start > end:
            return None
    return ((a[0]+start*dx, a[1]+start*dy),
            (a[0]+end*dx, a[1]+end*dy))


def read_segments(path):
    segments = []
    for entity in ezdxf.readfile(path).modelspace():
        if entity.dxftype() == "LINE":
            segments.append((tuple(entity.dxf.start)[:2], tuple(entity.dxf.end)[:2]))
        elif entity.dxftype() == "LWPOLYLINE":
            vertices = list(entity.get_points("xy"))
            segments.extend(zip(vertices, vertices[1:]))
            if entity.closed:
                segments.append((vertices[-1], vertices[0]))
        else:
            raise ValueError(f"Unexpected native DXF entity: {entity.dxftype()}")
    if not segments:
        raise ValueError(f"Native view has no linework: {path}")
    return segments


class NativeViews:
    def __init__(self, source, parts, output, ink):
        self.parts, self.ink = parts, ink
        output.mkdir(parents=True, exist_ok=True)
        groups = {
            "iso": (list(parts), -math.pi/4, math.atan(1/math.sqrt(2))),
            "plan": ([n for n in parts if n.startswith("Bottom_") or n.endswith("_post")], 0, math.pi/2),
            "frame": ([n for n in parts if n.endswith(("_rail", "_post", "_caster_pad"))], 0, 0),
            "side": ([n for n in parts if (n.startswith("Right_") and n.endswith("_post"))
                      or n in ("Bottom_Right_rail", "Top_Right_rail",
                               "Bottom_Front_rail", "Bottom_Rear_rail",
                               "Top_Front_rail", "Top_Rear_rail")], -math.pi/2, 0),
            "runners": (list(parts), 0, 0),
            "crate_section": (["Left_Front_post", "Middle_Front_post", "Runner_02_Left", "Runner_02_Right"], 0, 0),
            "tool_section": (["Middle_Front_post", "Right_Front_post", "Tool_ledger_02_Left", "Tool_ledger_02_Right"], 0, 0),
        }
        commands = [{"command": "document.inspect", "params": {"bodies": "names", "timeline": "summary"}}]
        for key, (names, yaw, pitch) in groups.items():
            commands.extend([
                {"command": "browser.visibility", "params": {"folder": "all", "visible": False}},
                {"command": "browser.visibility", "params": {"items": names, "visible": True}},
                {"command": "file.export_view_dxf", "params": {
                    "camera": {"target": [0, 0, 0], "yaw": yaw, "pitch": pitch,
                               "distance": 3000, "fov": 0, "roll": 0, "up": "z"},
                    "hidden": "omit", "zero": "origin", "curves": "lines", "tolerance": 0.01,
                    "path": str((output / f"{key}.dxf").resolve()),
                }},
            ])
        scratch = source.parents[2] / ".codex-tmp" / "native-assembly-guide"
        scratch.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=scratch) as directory:
            script = Path(directory) / "export.json"
            script.write_text(json.dumps({"commands": commands}))
            result = subprocess.run(
                ["solidcraft-cli", "run", str(script), "--in", str(source), "--results"],
                capture_output=True, text=True, check=True,
            )
        results = json.loads(result.stdout)
        if len(results) != len(commands):
            raise ValueError("Incomplete native view export")
        baseline = results[0]
        if any(f.get("error") or f.get("warning") for f in baseline["timeline"]):
            raise ValueError("Native source has timeline errors or warnings")
        self.segments = {key: read_segments(output / f"{key}.dxf") for key in groups}
        # Consumer-visible invariant: orthographic exports must retain mm and orientation.
        for key, expected in (("plan", (-344, -224, 344, 224)),
                              ("frame", (-344, 73, 344, 1479)),
                              ("side", (-224, 91, 224, 1479))):
            points = [p for segment in self.segments[key] for p in segment]
            actual = (min(p[0] for p in points), min(p[1] for p in points),
                      max(p[0] for p in points), max(p[1] for p in points))
            if any(abs(a-b) > 0.01 for a,b in zip(actual, expected)):
                raise ValueError(f"Native {key} extent/orientation mismatch: {actual} != {expected}")
        for z in (113,1457):
            crossings = [a[0]+(z-a[1])*(b[0]-a[0])/(b[1]-a[1])
                         for a,b in self.segments["side"]
                         if min(a[1],b[1]) < z < max(a[1],b[1])]
            if (not crossings or abs(min(crossings)+224) > 0.01
                    or abs(max(crossings)-224) > 0.01):
                raise ValueError(f"Native side ring is incomplete at Z={z}: {crossings}")
        (output / "provenance.json").write_text(json.dumps({
            "source": str(source.resolve()), "commands": commands,
            "cli_version": subprocess.run(["solidcraft-cli", "--version"], capture_output=True,
                                          text=True, check=True).stdout.strip(),
            "exports": {key: results[3+3*i] for i,key in enumerate(groups)},
        }, indent=2))

    def add(self, drawing, key, scale, origin, crop=None):
        for a, b in self.segments[key]:
            if crop is not None:
                clipped = clip_segment(a, b, crop)
                if clipped is None:
                    continue
                a, b = clipped
            drawing.add(Line(origin[0]+scale*a[0], origin[1]+scale*a[1],
                             origin[0]+scale*b[0], origin[1]+scale*b[1],
                             strokeColor=self.ink, strokeWidth=0.45))

    def replace_geometry(self, drawing, name):
        # Keep the existing dimension arrows, labels and datum; replace only geometry.
        annotations = [item for item in drawing.contents
                       if not isinstance(item, (Rect, Polygon))
                       and not (name == "01_dimensioned_3d" and isinstance(item, Line)
                                and item.strokeColor == self.ink)]
        drawing.contents = []
        for item in annotations:
            if getattr(item, "text", "") == "11 crate pairs (blue) + 8 toolbox pairs (green). Frame shown as outlines.":
                item.text = "11 crate pairs + 8 toolbox pairs. Native linework; coloured height and pitch labels."
        if name == "01_dimensioned_3d":
            self.add(drawing, "iso", 0.24*math.sqrt(1.5), (252, 65))
        elif name == "02_plan_dimensions":
            self.add(drawing, "plan", 0.55, (255, 80+224*0.55))
        elif name == "03_front_side_frame":
            self.add(drawing, "frame", 0.29, (160, 28))
            self.add(drawing, "side", 0.29, (385, 28))
        elif name == "06_all_runner_spacing":
            self.add(drawing, "runners", 0.42, (255, 60-135*0.42))
        elif name == "07_runner_sections":
            for key, rail, xmin, shift in (
                ("crate_section", "Runner_02_Left", -344, 0),
                ("tool_section", "Tool_ledger_02_Left", -12, 270),
            ):
                bottom = self.parts[rail][0][2]
                self.add(drawing, key, 0.52, (shift+22-xmin*0.52, 50-bottom*0.52),
                         (xmin, bottom-20/0.52, xmin+356, bottom+55/0.52))
        else:
            raise ValueError(f"No native view for {name}")
        for item in annotations:
            drawing.add(item)


if __name__ == "__main__":
    assert clip_segment((-2, 0), (2, 0), (-1, -1, 1, 1)) == ((-1, 0), (1, 0))
    assert clip_segment((0, -2), (0, 2), (-1, -1, 1, 1)) == ((0, -1), (0, 1))
    assert clip_segment((-2, 2), (2, 2), (-1, -1, 1, 1)) is None
    assert clip_segment((0, 0), (0, 0), (-1, -1, 1, 1)) == ((0, 0), (0, 0))
    print("Native detail clipping checks passed")
