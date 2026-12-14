from dsgen import *
import math

def S(v): return f"{v} mm"

def ring_levels(d,tag,levels,cx,cy,op,body,hole=True):
    """levels: list of (z_expr, (ow,oh,or), inner or None). Pairwise ruled lofts."""
    names=[]
    for i,(z,o,inn) in enumerate(levels):
        names.append(d.rect(f"{tag}_s{i}",z,o[0],o[1],o[2],cx,cy,inner=inn))
    for i in range(len(levels)-1):
        d.loft(names[i],names[i+1],f"{tag}_{i}",op,body)

def foot(d,body,cx="0 mm",cy="0 mm",first_new=True,tag="Foot"):
    z=["0 mm","foot_c1","foot_c1 + foot_straight","foot_h"]
    ins=["foot_c1+foot_c3","foot_c3","foot_c3","0 mm"]
    names=[d.rect(f"{tag}_s{i}",z[i],f"pad-2*({ins[i]})",f"pad-2*({ins[i]})",f"corner_r-({ins[i]})",cx,cy) for i in range(4)]
    d.loft(names[0],names[1],f"{tag}_chamfer_low","new" if first_new else "join",body)
    d.extrude(names[1],"foot_straight",f"{tag}_straight","join",body)
    d.loft(names[2],names[3],f"{tag}_chamfer_top","join",body)

def cover_snap_groove(d,body,cx,cy,wx,wy,r,base_z,tag,levels_scale=None):
    """annular ring cut around a collar (outer rr wx x wy r)"""
    sz=f"({base_z}) + snap_z"
    lv=[(f"{sz} - snap_groove_floor","0 mm"),(f"{sz} - snap_tip/2","snap_groove_d"),(f"{sz} + snap_tip/2","snap_groove_d"),(f"{sz} + snap_groove_roof","0 mm")]
    levels=[]
    for z,ins in lv:
        levels.append((z,(f"{wx}+0.4 mm",f"{wy}+0.4 mm",f"{r}+0.2 mm"),(f"{wx}-2*({ins})",f"{wy}-2*({ins})",f"{r}-({ins})")))
    ring_levels(d,tag,levels,cx,cy,"cut",body)

def cavity_bead_groove(d,body,cx,cy,wx,wy,r,bead_z,tag):
    lv=[(f"{bead_z} - groove_floor","0 mm"),(f"{bead_z} - groove_tip/2","groove_d"),(f"{bead_z} + groove_tip/2","groove_d"),(f"{bead_z} + groove_roof","0 mm")]
    levels=[]
    for z,out in lv:
        levels.append((z,(f"{wx}+2*({out})",f"{wy}+2*({out})",f"{r}+({out})"),(f"{wx}-0.02 mm",f"{wy}-0.02 mm",f"{r}-0.01 mm")))
    ring_levels(d,tag,levels,cx,cy,"cut",body)

def rim_chamfer(d,body,cx,cy,wx,wy,r,z_top,ch,tag,bottom=False):
    """ring cut = oversized slab minus bevelled keep frustum (top rim, or bottom rim if bottom)"""
    big=(f"{wx}+4 mm",f"{wy}+4 mm",r)
    if not bottom:
        lv=[(f"{z_top} - ({ch})",big,(wx,wy,r)),(z_top,big,(f"{wx}-2*({ch})",f"{wy}-2*({ch})",f"{r}-({ch})"))]
    else:
        lv=[(z_top,big,(f"{wx}-2*({ch})",f"{wy}-2*({ch})",f"{r}-({ch})")),(f"{z_top} + ({ch})",big,(wx,wy,r))]
    ring_levels(d,tag,lv,cx,cy,"cut",body)

def hexpos(ox_name,ox_num,off_expr,off_num):
    """returns (value-expression, numeric position) for a signed centre coordinate ox+off"""
    num=ox_num+off_num
    e=f"({ox_name}) + ({off_expr})"
    return (e if num>=0 else f"-({e})"), num

def hex_tool_at(d,tag,z,r_expr,cxs,cys):
    """cxs/cys: (expr,num) pairs. returns sketch name"""
    return d.hexs(tag,z,r_expr,cxs[0],cys[0],cxs[1],cys[1])

def pattern(d,feats,count1,sp1,count2=1,sp2=None,name=None,body=None):
    p=dict(features=feats,dir1=[1,0,0],count1=count1,spacing1=sp1,name=name)
    if count2>1: p.update(dir2=[0,-1,0],count2=count2,spacing2=sp2)
    d.add("solid.pattern.rectangular",**p)

def legend(d,body,rows,posx,rowy,cap_h,z_center,line_h,depth,wall,size_char_w):
    pass
