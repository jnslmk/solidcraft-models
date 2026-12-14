import sys, json, math
from hexbox import *

def common_params(d,v):
    for n,e,c in PARAMS_COMMON: d.add("parameters.add",name=n,expression=e,comment=c)
    P=lambda n,e,c="": d.add("parameters.add",name=n,expression=e,comment=c)
    P("body_top","18 mm","shoulder the cover seats on (family FOOT_TOP for hex boxes)")
    P("collar_h","12 mm","collar height above the shoulder")
    P("base_total","body_top + collar_h","base rim height (30)")
    P("cavity_floor","base_total - (cart_h - cart_proud)","cartridge cavity floor (23.2)")
    P("cavity_h","base_total - cavity_floor","cavity depth")
    P("bead_z","cavity_floor + cart_below_bead","cartridge bead / cavity groove height")
    P("hole_depth",v["hole_depth"],"tool hole depth below the base rim (ALLEN 21 / BITS 15)")
    P("guide_floor","base_total - hole_depth","rigid floor the tool bottoms out on")
    P("hex_af","6.5 mm","hex socket across-flats incl. 0.15 slip over the 1/4in shank")
    P("relief_fit","0.32 mm","TPU relief across-flats allowance")
    P("land_fit","-0.05 mm","TPU grip land across-flats allowance over hex_af (tightened)")
    P("land_h","3.5 mm","TPU grip land height")
    P("land_lead","0.5 mm","TPU lead-in from land up to relief")
    P("foot_relief","0.3 mm","TPU elephant-foot relief at the bed")
    P("guide_af",v["guide_af"],"rigid guide bore across-flats")
    P("guide_ch",v["guide_ch"],"guide mouth chamfer")
    P("cart_ch",v["cart_ch"],"cartridge socket mouth chamfer")
    P("key_d","0.8 mm","key rib / slot reach beyond the cartridge face")
    P("key_w","2.4 mm","key rib width")
    P("key_root","1.0 mm","rib root buried in cartridge wall")
    P("key_lead","0.4 mm","rib bottom lead-in")
    P("key_fillet","0.6 mm","key rib / slot corner radius")
    P("key_slip","0.32 mm","key slot width allowance")
    P("key_mouth_fillet","0.15 mm","key slot corner radius at the cavity wall")
    P("hex_pitch",v["pitch"],"socket pitch")
    if v.get("double"):
        P("grid","42 mm","Gridfinity grid pitch")
        P("body_y","pad + grid","1x2 body length"); P("collar_y","collar_w + grid","1x2 collar length")
        P("cavity_y","cavity_w + grid","1x2 cavity length"); P("cart_y","cart_w + grid","1x2 cartridge length")
        P("cover_y","pad + grid","1x2 cover length")
    if "pitch_y" in v: P("hex_pitch_y",v["pitch_y"],"socket row pitch")
    P("x_base","0 mm","layout: base centre X"); P("x_insert","50 mm","layout: insert centre X")
    P("x_cover","100 mm","layout: cover centre X"); 

def hex_sets(d,v,tag,ox,oxn,z0,r_expr,feats_fn,body):
    """create tool features at each group origin, then patterned"""
    for gi,grp in enumerate(v["groups"]):
        (px,py,cnt1,cnt2,sp1,sp2)=grp
        cx=hexpos(oxn,ox,px[0],px[1]); cy=hexpos("0 mm",0,py[0],py[1])
        names=feats_fn(f"{tag}{gi}",cx,cy)
        if cnt1*cnt2>1: pattern(d,names,cnt1,sp1,cnt2,sp2,name=f"{tag}{gi}_pattern")

def Yd(v):
    return v.get("Y",dict(body="pad",collar="collar_w",cavity="cavity_w",cart="cart_w",cover="pad",inner="inner_w"))

def base(d,v):
    B="Base"; ox=0; oxn="x_base"; Y=Yd(v)
    if v.get("double"): foot(d,B,"0 mm","-grid/2",True,"FootA")
    else: foot(d,B)
    d.rect("Body_s","foot_h","pad",Y["body"],"corner_r"); d.extrude("Body_s","body_top - foot_h","Body","join",B)
    if v.get("double"): foot(d,B,"0 mm","grid/2",False,"FootB")
    d.rect("Collar_s","body_top","collar_w",Y["collar"],"collar_r"); d.extrude("Collar_s","collar_h","Collar","join",B)
    cover_snap_groove(d,B,"0 mm","0 mm","collar_w",Y["collar"],"collar_r","body_top","CoverGroove")
    d.rect("Cavity_s","cavity_floor","cavity_w",Y["cavity"],"cavity_r"); d.extrude("Cavity_s","cavity_h + 1 mm","Cavity","cut",B)
    def feats(tag,cx,cy):
        a=d.hexs(f"{tag}_gs0","guide_floor","guide_af/sqrt(3)",cx[0],cy[0],cx[1],cy[1])
        d.extrude(a,"cavity_floor - guide_floor + 0.05 mm",f"{tag}_guide","cut",B)
        b=d.hexs(f"{tag}_gm0","cavity_floor - guide_ch","guide_af/sqrt(3)",cx[0],cy[0],cx[1],cy[1])
        c=d.hexs(f"{tag}_gm1","cavity_floor + 0.05 mm","guide_af/sqrt(3) + guide_ch + 0.05 mm",cx[0],cy[0],cx[1],cy[1])
        d.loft(b,c,f"{tag}_guide_mouth","cut",B)
        return [f"{tag}_guide",f"{tag}_guide_mouth"]
    hex_sets(d,v,"G",0,"x_base",None,None,feats,B)
    cavity_bead_groove(d,B,"0 mm","0 mm","cavity_w",Y["cavity"],"cavity_r","bead_z","BeadGroove")
    d.add("sketch.create",plane="XY",name="KeySlot_s",offset="cavity_floor")
    d.add("sketch.rectangle.two_point",p0=["cavity_w/2","-(key_w+key_slip)/2"],p1=["cavity_w/2 + key_d","(key_w+key_slip)/2"])
    d.add("sketch.finish")
    d.extrude("KeySlot_s","cavity_h + 1 mm","KeySlot","cut",B)
    a=d.rect("CavMouth_a","base_total - cavity_mouth_ch","cavity_w",Y["cavity"],"cavity_r")
    b=d.rect("CavMouth_b","base_total + 0.05 mm","cavity_w + 2*(cavity_mouth_ch+0.05 mm)",f"{Y['cavity']} + 2*(cavity_mouth_ch+0.05 mm)","cavity_r + cavity_mouth_ch + 0.05 mm")
    d.loft(a,b,"CavMouth","cut",B)
    rim_chamfer(d,B,"0 mm","0 mm","collar_w",Y["collar"],"collar_r","base_total","rim_ch","RimChamfer")
    if v.get("legend"): legend(d,B,v)
    if v.get("labels36"): labels36(d,B,v)

def labels36(d,B,v):
    d.add("parameters.add",name="label_cap_h_wall",expression="3.03 mm",comment="wall label cap height (Build123D size 4.15)")
    d.add("parameters.add",name="label_depth_wall",expression="0.8 mm",comment="wall label engraving depth")
    d.add("parameters.add",name="label_pair_offset",expression="1.85 mm",comment="label offset from its socket row in Y")
    d.add("parameters.add",name="label_z_wall",expression="(foot_h + body_top)/2",comment="wall label centre height")
    px=v["px"]; py=v["py"]
    for idx,(lab,col,row) in enumerate(v["labels"]):
        x=(col-1.5)*px; y=(4-row)*py
        side=-1 if col<2 else 1
        cyv=y+(1 if col%2==0 else -1)*1.85
        yexp=f"({4-row})*hex_pitch_y"+(" + " if col%2==0 else " - ")+"label_pair_offset"
        # sketch plane origin must be a number: use dimensions via text 'at' expression instead
        nm=f"Label_{idx}_{lab}"
        d.add("sketch.create",plane={"origin":[side*20.75,0,11.2],"x_dir":[0,side,0],"y_dir":[0,0,1]},name=nm+"_s")
        # text at: x_local = side*(world y) ; local y = world z offset 0 (plane at z=11.2)
        d.add("sketch.text",text=lab,at=[f"{'-' if side<0 else ''}({yexp})","0 mm"],height="label_cap_h_wall",angle=90,align="center",vertical_align="middle",font="Liberation Sans Bold")
        d.add("sketch.finish")
        d.extrude(nm+"_s","label_depth_wall",nm,"cut",B,direction="negative")

def legend(d,B,v):
    rows=v["rows"]; posx=v["posx"]; n=len(rows)
    d.add("parameters.add",name="legend_cap_h",expression="2.92 mm",comment="legend digit cap height (Build123D size 4)")
    d.add("parameters.add",name="legend_depth",expression="0.8 mm",comment="legend engraving depth")
    z_center=(4.4+18)/2; line_h=((18-4.4-1.2)-0.75*4)/(n-1)
    z_top=z_center+(n-1)*line_h/2
    cnt=0
    for face,order in (("S",list(range(n))),("N",list(range(n-1,-1,-1)))):
        y=-20.75 if face=="S" else 20.75
        xd=[1,0,0] if face=="S" else [-1,0,0]
        for li,ri in enumerate(order):
            z=z_top-li*line_h
            for k in rows[ri]:
                cnt+=1; nm=f"Legend_{face}_{k.replace('.','p')}"
                lat=posx[k]
                d.add("sketch.create",plane={"origin":[lat,y,z],"x_dir":xd,"y_dir":[0,0,1]},name=nm+"_s")
                d.add("sketch.text",text=k,at=[0,0],height="legend_cap_h",align="center",vertical_align="middle",font="Liberation Sans Bold")
                d.add("sketch.finish")
                d.extrude(nm+"_s","legend_depth",nm,"cut",B,direction="negative")

