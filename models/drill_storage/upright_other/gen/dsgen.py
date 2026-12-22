"""Command-script generator for the drill_storage upright_other designs (scratch; not shipped)."""
import json, subprocess, os
from lib import Gen, run

PARAMS_COMMON = [  # name, expression, comment
 ("pad","41.5 mm","Gridfinity pad / body / cover width"),
 ("corner_r","4 mm","Gridfinity corner radius"),
 ("foot_c1","0.7 mm","foot bottom chamfer"),
 ("foot_straight","1.8 mm","foot vertical section"),
 ("foot_c3","1.9 mm","foot top chamfer"),
 ("foot_h","foot_c1 + foot_straight + foot_c3","foot height (4.4)"),
 ("collar_w","39.2 mm","collar width that plugs into the cover"),
 ("collar_r","3.5 mm","collar corner radius"),
 ("snap_z","6 mm","cover snap groove height above the shoulder"),
 ("snap_groove_d","0.8 mm","cover snap groove depth"),
 ("snap_groove_floor","1.4 mm","cover snap groove lower ramp run"),
 ("snap_groove_roof","0.95 mm","cover snap groove 45deg roof run"),
 ("snap_tip","0.3 mm","snap tip flat"),
 ("cavity_w","36 mm","cartridge cavity width"),
 ("cavity_r","1.9 mm","cartridge cavity corner radius"),
 ("cavity_mouth_ch","0.4 mm","cavity mouth chamfer"),
 ("cart_w","35.68 mm","cartridge width"),
 ("cart_r","1.74 mm","cartridge corner radius"),
 ("cart_h","8 mm","cartridge height"),
 ("cart_proud","1.2 mm","cartridge standing proud of base rim"),
 ("cart_below_bead","4 mm","cartridge bead height above its bottom"),
 ("cart_bead","0.6 mm","cartridge bead protrusion"),
 ("bead_lead_in","2.4 mm","cartridge bead lower ramp run"),
 ("bead_back","1.1 mm","cartridge bead upper retention run"),
 ("bead_tip","0.3 mm","cartridge bead tip flat"),
 ("groove_d","0.8 mm","cavity bead-groove depth"),
 ("groove_floor","1.8 mm","cavity groove lower run"),
 ("groove_roof","0.95 mm","cavity groove 45deg roof run"),
 ("groove_tip","0.3 mm","cavity groove tip flat"),
 ("rim_ch","0.4 mm","outer rim chamfer (collar top, cartridge top/bottom)"),
 ("fuse","0.01 mm","buried overlap for ring joins (not a fit)"),
]

class D(Gen):
    def __init__(s): super().__init__(); s.n=0
    def uid(s,t): s.n+=1; return f"{t}_{s.n}"
    # ---- sketches
    def rect(s,name,z,w,h,r,cx="0 mm",cy="0 mm",inner=None):
        """rounded-rect (optionally ring with inner rounded rect (w,h,r)) on XY at offset z."""
        s.add("sketch.create",plane="XY",name=name,offset=z)
        s.add("sketch.rectangle.rounded",p0=[f"({cx})-({w})/2",f"({cy})-({h})/2"],p1=[f"({cx})+({w})/2",f"({cy})+({h})/2"],radius=r)
        if inner:
            iw,ih,ir=inner
            s.add("sketch.rectangle.rounded",p0=[f"({cx})-({iw})/2",f"({cy})-({ih})/2"],p1=[f"({cx})+({iw})/2",f"({cy})+({ih})/2"],radius=ir)
        s.add("sketch.finish")
        return name
    def hexs(s,name,z,r,cx,cy,cxv,cyv,dir_neg=(False,False)):
        """regular hexagon (vertex on +X), circumradius expr r, centre expr cx,cy (numeric cxv,cyv for the initial draw)"""
        s.add("sketch.create",plane="XY",name=name,offset=z)
        s.add("sketch.polygon.inscribed",center=[cxv,cyv],radius=3.5,sides=6,angle=0)
        s.add("sketch.dimension",entities=["origin","c1.center"],type="horizontal",value=cx)
        s.add("sketch.dimension",entities=["origin","c1.center"],type="vertical",value=cy)
        s.add("sketch.dimension",entities=["c1"],type="radius",value=r)
        s.add("sketch.constraint.horizontal",line="l2")
        s.add("sketch.finish")
        return name
    # ---- features
    def extrude(s,sk,dist,name,op="join",body=None,**kw):
        p=dict(sketch=sk,distance=dist,name=name,operation=op)
        if op=="new": p["body_name"]=body
        else: p["targets"]=[body]
        p.update(kw); return s.add("solid.extrude",**p)
    def loft(s,a,b,name,op="join",body=None):
        p=dict(sections=[{"sketch":a},{"sketch":b}],name=name,operation=op)
        if op=="new": p["body_name"]=body
        else: p["targets"]=[body]
        return s.add("solid.loft",**p)
