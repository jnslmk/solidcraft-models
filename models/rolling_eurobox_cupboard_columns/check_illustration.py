# /// script
# requires-python = ">=3.11"
# dependencies = ["reportlab>=4.4,<5"]
# ///
"""Check the front-right pad cannot hide the nearer bottom frame rail."""
from assembly_instructions import iso_faces, read_design


def main():
    _, parts, _ = read_design()
    # This viewing ray crosses the pad top, then the nearer front rail.
    # Projection: s=x+y, q=-x/2+y/2+z; ray=(t,s-t,q-s/2+t).
    s, q = 110, -148
    visible = None
    for name, vertices, _ in iso_faces(parts):
        low = tuple(min(v[a] for v in vertices) for a in range(3))
        high = tuple(max(v[a] for v in vertices) for a in range(3))
        axis = next(a for a in range(3) if low[a] == high[a])
        t = (low[0], s-low[1], low[2]-q+s/2)[axis]
        point = (t, s-t, q-s/2+t)
        if all(a <= p <= b for a,p,b in zip(low,point,high)):
            visible = name
    assert visible == "Bottom_Front_rail", visible
    print("PASS: front rail occludes the front-right caster pad")


if __name__ == "__main__":
    main()
