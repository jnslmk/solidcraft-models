"""Build a self-contained interactive 3D viewer (one HTML file) from a saved SolidCraft design.

Usage (from the repository root):
    python3 .agents/skills/model-preview/scripts/build_viewer.py models/<family>/<design>.solidcraft
        [--bodies NAME ...] [--all] [--out PATH] [--title TEXT] [--bed MM] [--budget BYTES]

Reads the design with `solidcraft-cli` (never edits it), exports each visible body as a
standard-quality STL into a temporary folder, packs the meshes (welded, uint16-quantised,
gzipped) into viewer.html, and writes .codex-tmp/model-preview/<design>.html by default.
If the page would exceed --budget, meshes are decimated until it fits (quadric decimation
when numpy and fast_simplification are importable, vertex clustering otherwise); the page
then says so. Prints the output path and a JSON summary line.
"""

import argparse
import base64
import gzip
import json
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TEMPLATE = HERE / "viewer.html"


def cli(design, commands, results=False):
    with TemporaryDirectory(prefix="model-preview-") as directory:
        script = Path(directory) / "script.json"
        script.write_text(json.dumps({"commands": commands}))
        args = ["solidcraft-cli", "run", str(script), "--in", str(design), "--results" if results else "--quiet"]
        out = subprocess.run(args, capture_output=True, text=True)
        if out.returncode:
            sys.exit(f"solidcraft-cli failed:\n{out.stderr or out.stdout}")
        return json.loads(out.stdout) if results else None


def read_stl(path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    index, verts, tris = {}, [], []
    for i in range(count):
        v = struct.unpack_from("<9f", data, 84 + 50 * i + 12)
        tri = []
        for j in range(3):
            key = (round(v[3 * j], 3), round(v[3 * j + 1], 3), round(v[3 * j + 2], 3))
            if key not in index:
                index[key] = len(verts)
                verts.append(key)
            tri.append(index[key])
        if len(set(tri)) == 3:
            tris.append(tri)
    return verts, tris


def decimate(verts, tris, keep):
    """Reduce to about `keep` triangles: quadric decimation when fast_simplification is
    importable (run through uv, see SKILL.md), else vertex clustering."""
    if keep >= len(tris):
        return verts, tris
    try:
        import fast_simplification
        import numpy as np
    except ImportError:
        return cluster_to(verts, tris, keep)
    points, faces = fast_simplification.simplify(
        np.asarray(verts, dtype=np.float32), np.asarray(tris, dtype=np.int32), target_reduction=1 - keep / len(tris))
    return [tuple(p) for p in points.tolist()], [tuple(f) for f in faces.tolist()]


def cluster(verts, tris, cell):
    """Vertex clustering: snap to a `cell` mm grid, average each cluster, drop collapsed triangles."""
    keys, remap, sums = {}, [], []
    for x, y, z in verts:
        k = keys.setdefault((round(x / cell), round(y / cell), round(z / cell)), len(sums))
        if k == len(sums):
            sums.append([0.0, 0.0, 0.0, 0])
        s = sums[k]
        s[0] += x
        s[1] += y
        s[2] += z
        s[3] += 1
        remap.append(k)
    seen, out_t = set(), []
    for tri in tris:
        t = tuple(remap[i] for i in tri)
        canon = min(t[i:] + t[:i] for i in range(3))
        if len(set(t)) == 3 and canon not in seen:
            seen.add(canon)
            out_t.append(t)
    return [(s[0] / s[3], s[1] / s[3], s[2] / s[3]) for s in sums], out_t


def cluster_to(verts, tris, keep):
    span = max(max(p[i] for p in verts) - min(p[i] for p in verts) for i in range(3))
    cell = span / 2000
    while True:
        v, t = cluster(verts, tris, cell)
        if len(t) <= keep:
            return v, t
        cell *= 1.3


def pack(verts, tris):
    """Vertices in first-use order, positions as uint16 deltas, indices as back-references
    (0 = next new vertex, k = k-th most recently added), then gzip: compresses ~2x over raw."""
    order, codes = {}, []
    for tri in tris:
        for i in tri:
            if i in order:
                codes.append(len(order) - order[i])
            else:
                order[i] = len(order)
                codes.append(0)
    pts = [verts[i] for i in order]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    span = [max(mx[i] - mn[i], 1e-9) for i in range(3)]
    q, prev = [], [0, 0, 0]
    for p in pts:
        for i in range(3):
            v = round((p[i] - mn[i]) / span[i] * 65535)
            q.append((v - prev[i]) & 0xFFFF)
            prev[i] = v
    raw = struct.pack(f"<{len(q)}H", *q)
    raw += b"\0" * (-len(raw) % 4)  # keep the index array 4-byte aligned
    wide = max(codes, default=0) > 65535
    raw += struct.pack(f"<{len(codes)}{'I' if wide else 'H'}", *codes)
    b64 = base64.b64encode(gzip.compress(raw, 9)).decode()
    return {"n": len(pts), "t": len(tris), "wide": wide, "mn": mn, "mx": mx, "b64": b64}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("design", type=Path)
    parser.add_argument("--bodies", nargs="+", help="body names to show (default: all visible bodies)")
    parser.add_argument("--all", action="store_true", help="include hidden bodies")
    parser.add_argument("--out", type=Path, help="output HTML (default .codex-tmp/model-preview/<design>.html)")
    parser.add_argument("--title", help="viewer title (default: design file name)")
    parser.add_argument("--bed", type=float, default=256.0, help="square build plate size in mm; 0 hides it")
    parser.add_argument("--budget", type=int, default=480_000, help="max HTML size in bytes (inline frame limit)")
    args = parser.parse_args()

    design = args.design.resolve()
    state = cli(design, [{"command": "document.inspect", "params": {"measure": True, "sketches": False}}], True)[0]
    bodies = [b for b in state["bodies"] if args.all or b.get("visible", True)]
    if args.bodies:
        missing = set(args.bodies) - {b["name"] for b in state["bodies"]}
        if missing:
            sys.exit(f"unknown bodies: {sorted(missing)}; have {[b['name'] for b in state['bodies']]}")
        bodies = [b for b in state["bodies"] if b["name"] in args.bodies]
    if not bodies:
        sys.exit("no bodies to show")
    errors = [f["name"] for f in state["timeline"] if f.get("error")]

    with TemporaryDirectory(prefix="model-preview-stl-") as directory:
        paths = [Path(directory) / f"body{i}.stl" for i in range(len(bodies))]
        cli(design, [{"command": "file.export", "params": {"path": str(p), "bodies": [b["name"]], "quality": "standard"}}
                     for p, b in zip(paths, bodies)])
        meshes = [read_stl(p) for p in paths]

    template = TEMPLATE.read_text()
    title = args.title or design.name
    total = sum(len(t) for _, t in meshes)
    keep_fraction, html = min(1.0, args.budget / (9.0 * total)), ""  # ~9 bytes per triangle
    while True:
        packed = []
        for body, (verts, tris) in zip(bodies, meshes):
            keep = len(tris) if keep_fraction == 1 else max(400, int(len(tris) * keep_fraction))
            entry = pack(*decimate(verts, tris, keep))
            entry.update(name=body["name"], bbox=body["bbox"], volume=body.get("volume_mm3"))
            packed.append(entry)
        shown = sum(b["t"] for b in packed)
        data = {"title": title, "bed": args.bed, "simplified": shown / total if shown < total else 0,
                "errors": errors, "bodies": packed}
        html = template.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
        size = len(html.encode())
        if size <= args.budget:
            break
        if shown <= 400 * len(bodies):
            sys.exit("could not fit the meshes into the budget; pass --bodies to show fewer")
        keep_fraction = min(keep_fraction, shown / total) * args.budget / size * 0.92

    out = (args.out or ROOT / ".codex-tmp" / "model-preview" / f"{design.stem}.html").resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print(out)
    print(json.dumps({"bodies": len(packed), "triangles": sum(b["t"] for b in packed), "bytes": len(html.encode()),
                      "source_triangles": total, "timeline_errors": errors}))


if __name__ == "__main__":
    main()
