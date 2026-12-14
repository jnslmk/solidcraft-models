import sys
from build_hex_base import *
from parts import cover_common, cover_params, Yd
from hexbox import *

SHANKS=[1.0,1.5,2.0,2.35,2.9,3.1]; COUNTS=[1,1,1,10,25,17]
YS=[-35,-28,-21,-14,-7,7,14,21,28,35]; XS=[-15,-9,-3,3,9,15]
def holes():
    pos=[(x,y) for x in XS for y in YS][:55]
    dia=[k for k,c in enumerate(COUNTS) for _ in range(c)]
    return [(x,y,k) for (x,y),k in zip(pos,dia)]
def runs():
    """maximal runs along Y (spacing 7, not across the central gap) of one diameter in one column"""
    hs=holes(); out=[]
    for x in XS:
        col=[(y,k) for (xx,y,k) in hs if xx==x]
        cur=None
        for y,k in col:
            if cur and cur["k"]==k and y-cur["y_last"]==7: cur["n"]+=1; cur["y_last"]=y
            else:
                if cur: out.append(cur)
                cur=dict(x=x,y0=y,y_last=y,k=k,n=1)
        out.append(cur)
    return out

def params(d,v):
    P=lambda n,e,c="": d.add("parameters.add",name=n,expression=e,comment=c)
    for n,e,c in PARAMS_COMMON: P(n,e,c)
    P("grid","42 mm","Gridfinity grid pitch")
    P("body_y","pad + grid","1x2 body length"); P("collar_y","collar_w + grid","1x2 collar length")
    P("cavity_y","cavity_w + grid","1x2 cavity length"); P("cart_y","cart_w + grid","1x2 cartridge length"); P("cover_y","pad + grid","1x2 cover length")
    P("body_top","24 mm","shoulder the cover seats on (drill family FOOT_TOP)")
    P("collar_h","12 mm","collar height above the shoulder")
    P("base_total","body_top + collar_h","base rim height (36)")
    P("cavity_floor","base_total - (cart_h - cart_proud)","cartridge cavity floor (29.2)")
    P("cavity_h","base_total - cavity_floor","cavity depth")
    P("bead_z","cavity_floor + cart_below_bead","cartridge bead / cavity groove height")
    P("guide_floor","3 mm","rigid floor the 50 mm tools bottom out on")
    P("guide_fit","0.49 mm","free guide allowance over the compensated bore (family GUIDE_FIT)")
    P("guide_ch","0.5 mm","guide mouth chamfer")
    P("cart_ch","0.5 mm","cartridge bore mouth chamfer")
    P("land_fit","-0.2 mm + 0.05 mm","TPU grip land allowance (family LAND_FIT: PRESS - extra grip + ease)")
    P("relief_fit","0.32 mm","TPU relief allowance")
    P("land_h","3.5 mm","TPU grip land height"); P("land_lead","0.5 mm","TPU land lead-in"); P("foot_relief","0.3 mm","TPU elephant-foot relief")
    P("comp_k","1.5 mm","small-bore compensation constant (family SMALL_BORE_COMP_K)")
    for k,dv in enumerate(SHANKS):
        P(f"shank_{k}",f"{dv} mm",f"drill shank group {k}: {COUNTS[k]} holes")
        P(f"cutd_{k}",f"shank_{k} + comp_k*(1/sqrt(shank_{k}/1 mm) - 0.5)",f"compensated bore diameter group {k} (zero compensation >= 4 mm)")
    P("pitch_x","6 mm","bore column pitch"); P("pitch_y","7 mm","bore row pitch")
    P("x_base","0 mm","layout: base centre X"); P("x_insert","50 mm","layout: insert centre X"); P("x_cover","100 mm","layout: cover centre X")
    P("x_lid","150 mm","layout: stackable lid body X"); P("x_lips","200 mm","layout: stacking lips X")
    P("bit_len","50 mm","longest shank group length"); P("cover_floor_ref","8 mm","bore floor used to size the smooth cover (family)"); P("headroom","6 mm","tip headroom under the cap (family DRILL_HEADROOM)")
    P("inner_w","39.6 mm","cover bore (frozen family joint)"); P("inner_y","inner_w + grid","cover bore length")
    P("inner_r","corner_r - (pad - inner_w)/2","cover bore corner radius")
    P("cap_h","2 mm","cover plate: ten solid 0.2 mm layers"); P("cap_fillet","1 mm","cap inner fillet")
    P("mouth_ch","0.3 mm","cover mouth lead-in"); P("seat_ch","0.2 mm","cover seat chamfer"); P("top_fillet","2.5 mm","pillow-top fillet / stackable bed bevel")
    P("snap_protrusion","0.38 mm","cover snap bead reach (<1 % PETG strain)"); P("snap_lead","2.4 mm","bead ramp run"); P("snap_back","1.1 mm","bead retention run")
    P("label_depth","0.2 mm","shallow DREMEL lettering"); P("label_cap_h",f"{0.729*11:.3f} mm","DREMEL cap height (Build123D size 11)")
    P("cover_h","ceil((cover_floor_ref + bit_len + headroom + cap_h)/7 mm)*7 mm - body_top","smooth cover height (10U assembled)")
    P("stack_pitch","56 mm","stack pitch, 8U"); P("lid_h","stack_pitch - body_top","stackable lid body height (z=0 = socket roof plane)")
    P("stack_fit","0.22 mm","PETG sliding fit, stack socket"); P("stack_lip_w","42 mm","stackable lip width"); P("stack_lip_r","corner_r + (stack_lip_w - pad)/2","lip corner radius")
    P("joint_depth","0.4 mm","crush-socket depth"); P("joint_press","-0.1 mm","PETG press fit on the crush cones"); P("joint_pin_h","0.3 mm","crush cone height")

def run_pattern(d,feats,r):
    if r["n"]>1: d.add("solid.pattern.rectangular",features=feats,dir1=[0,1,0],count1=r["n"],spacing1="pitch_y",name=feats[0]+"_pat")

def xy(r,flip=False,ox="0 mm"):
    sx=r["x"]; sy=-r["y0"] if flip else r["y0"]
    return f"{sx/6:g}*pitch_x", f"({sy/7:g})*pitch_y"
def base(d,v):
    B="Base"
    foot(d,B,"0 mm","-grid/2",True,"FootA"); foot(d,B,"0 mm","grid/2",False,"FootB")
    d.rect("Body_s","foot_h","pad","body_y","corner_r"); d.extrude("Body_s","body_top - foot_h","Body","join",B)
    d.rect("Collar_s","body_top","collar_w","collar_y","collar_r"); d.extrude("Collar_s","collar_h","Collar","join",B)
    cover_snap_groove(d,B,"0 mm","0 mm","collar_w","collar_y","collar_r","body_top","CoverGroove")
    d.rect("Cavity_s","cavity_floor","cavity_w","cavity_y","cavity_r"); d.extrude("Cavity_s","cavity_h + 1 mm","Cavity","cut",B)
    for i,r in enumerate(runs()):
        gr=f"(cutd_{r['k']} + guide_fit)/2"
        x,y=r["x"],r["y0"]
        cx=f"{x}*1 mm" ; 
        bx=f"({x/6:g})*pitch_x"; by=f"({y/7:g})*pitch_y"
        d.add("solid.cylinder",radius=gr,height="cavity_floor - guide_floor + 0.05 mm",base=[bx,by,"guide_floor"],operation="cut",name=f"G{i}_bore",targets=[B])
        d.add("solid.cone",radius=gr,top_radius=f"{gr} + guide_ch + 0.01 mm",height="guide_ch + 0.01 mm",base=[bx,by,"cavity_floor - guide_ch"],operation="cut",name=f"G{i}_mouth",targets=[B])
        run_pattern(d,[f"G{i}_bore",f"G{i}_mouth"],r)
    cavity_bead_groove(d,B,"0 mm","0 mm","cavity_w","cavity_y","cavity_r","bead_z","BeadGroove")
    a=d.rect("CavMouth_a","base_total - cavity_mouth_ch","cavity_w","cavity_y","cavity_r")
    b=d.rect("CavMouth_b","base_total + 0.05 mm","cavity_w + 2*(cavity_mouth_ch+0.05 mm)","cavity_y + 2*(cavity_mouth_ch+0.05 mm)","cavity_r + cavity_mouth_ch + 0.05 mm")
    d.loft(a,b,"CavMouth","cut",B)
    rim_chamfer(d,B,"0 mm","0 mm","collar_w","collar_y","collar_r","base_total","rim_ch","RimChamfer")

def insert(d,v):
    """print pose = use pose flipped about X: z' = cart_h - z, y' = -y (grip land end up)"""
    B="Insert"; cx="x_insert"
    d.rect("Insert_s","0 mm","cart_w","cart_y","cart_r",cx); d.extrude("Insert_s","cart_h","Insert","new",B)
    lv=[]
    for z,r in (("cart_h - (cart_below_bead + bead_back)","0 mm"),("cart_h - (cart_below_bead + bead_tip/2)","cart_bead"),("cart_h - (cart_below_bead - bead_tip/2)","cart_bead"),("cart_h - (cart_below_bead - bead_lead_in)","0 mm")):
        lv.append((z,(f"cart_w+2*({r})",f"cart_y+2*({r})",f"cart_r+({r})"),("cart_w-0.02 mm","cart_y-0.02 mm","cart_r-0.01 mm")))
    ring_levels(d,B+"Bead",lv,cx,"0 mm","join",B)
    rim_chamfer(d,B,cx,"0 mm","cart_w","cart_y","cart_r","cart_h","rim_ch","TopChamfer")
    rim_chamfer(d,B,cx,"0 mm","cart_w","cart_y","cart_r","0 mm","rim_ch","BottomChamfer",bottom=True)
    for i,r in enumerate(runs()):
        lr=f"(cutd_{r['k']} + land_fit)/2"; rr_=f"(cutd_{r['k']} + relief_fit)/2"
        bx=f"x_insert + ({r['x']/6:g})*pitch_x"; by=f"({-r['y0']/7:g})*pitch_y"
        # flipped: foot relief cone at the top face, land from cart_h-land_h up, lead-in, relief below, mouth at the bed
        N=f"I{i}"
        d.add("solid.cone",radius=lr,top_radius=f"{lr} + foot_relief + 0.01 mm",height="foot_relief + 0.01 mm",base=[bx,by,"cart_h - foot_relief"],operation="cut",name=N+"_foot",targets=[B])
        d.add("solid.cylinder",radius=lr,height="land_h + 0.05 mm",base=[bx,by,"cart_h - land_h"],operation="cut",name=N+"_land",targets=[B])
        d.add("solid.cone",radius=rr_,top_radius=lr,height="land_lead",base=[bx,by,"cart_h - land_h - land_lead"],operation="cut",name=N+"_leadin",targets=[B])
        d.add("solid.cylinder",radius=rr_,height="cart_h - land_h - land_lead + 0.05 mm",base=[bx,by,"-0.05 mm"],operation="cut",name=N+"_relief",targets=[B])
        d.add("solid.cone",radius=f"{rr_} + cart_ch + 0.01 mm",top_radius=rr_,height="cart_ch + 0.01 mm",base=[bx,by,"-0.01 mm"],operation="cut",name=N+"_mouth",targets=[B])
        run_pattern(d,[N+"_foot",N+"_land",N+"_leadin",N+"_relief",N+"_mouth"],{"n":r["n"]}) if False else None
        if r["n"]>1: d.add("solid.pattern.rectangular",features=[N+"_foot",N+"_land",N+"_leadin",N+"_relief",N+"_mouth"],dir1=[0,-1,0],count1=r["n"],spacing1="pitch_y",name=N+"_pat")

def cover(d,v):
    cover_common(d,v,"Cover","x_cover",100,lid=False,tag="Cover")

def stack(d,v):
    ox=150
    cover_common(d,v,"LidBody","x_lid",ox,lid=True,tag="Lid")
    for i,(px,py) in enumerate(v["pins"]):
        d.add("solid.cone",radius="joint_depth",top_radius="0 mm",height="joint_depth",base=[f"x_lid + ({px})",py,"0 mm"],operation="cut",name=f"Lid_pin{i}",targets=["LidBody"])
    for i,(vxe,vxn,vyn) in enumerate(v["vents"]):
        d.add("sketch.create",plane={"origin":[0,vyn,0],"x_dir":[1,0,0],"y_dir":[0,0,1]},name=f"Lid_vent{i}_s")
        d.add("sketch.polygon.inscribed",center=[ox+vxn,0],radius=0.1,sides=4,angle=0)
        d.add("sketch.dimension",entities=["origin","c1.center"],type="horizontal",value=f"x_lid + ({vxe})")
        d.add("sketch.dimension",entities=["c1"],type="radius",value="0.1 mm")
        d.add("sketch.constraint.horizontal",points=["p1","p3"])
        d.add("sketch.constraint.horizontal",points=["origin","c1.center"])
        d.add("sketch.finish")
        d.add("solid.extrude",sketch=f"Lid_vent{i}_s",distance="0.8 mm",operation="cut",name=f"Lid_vent{i}",targets=["LidBody"])
    B="StackLips"; X="x_lips"
    d.rect("Lips_s","0 mm","stack_lip_w","stack_lip_w + grid","stack_lip_r",X); d.extrude("Lips_s","foot_h","Lips","new",B)
    lv=[("-0.05 mm","pad + stack_fit + 0.1 mm","corner_r + stack_fit/2 + 0.05 mm"),
        ("foot_c3","pad - 2*foot_c3 + stack_fit","corner_r - foot_c3 + stack_fit/2"),
        ("foot_h - foot_c1","pad - 2*foot_c3 + stack_fit","corner_r - foot_c3 + stack_fit/2"),
        ("foot_h","pad - 2*(foot_c1+foot_c3) + stack_fit","corner_r - foot_c1 - foot_c3 + stack_fit/2")]
    for ci,cyx in enumerate(("-grid/2","grid/2")):
        nm=[d.rect(f"Sock{ci}_s{i}",z,w,w,r,X,cyx) for i,(z,w,r) in enumerate(lv)]
        for i in range(3): d.loft(nm[i],nm[i+1],f"Sock{ci}_{i}","cut",B)
    for i,(px,py) in enumerate(v["pins"]):
        d.add("solid.cone",radius="joint_depth - joint_press/2",top_radius="0 mm",height="joint_pin_h",base=[f"x_lips + ({px})",py,"foot_h"],operation="join",name=f"Lips_pin{i}",targets=[B])

DREMEL=dict(name="dremel",Y=dict(body="body_y",collar="collar_y",cavity="cavity_y",cart="cart_y",cover="cover_y",inner="inner_y"),
  label="DREMEL",label_cap_h=0.729*11,label_z_num=23.0,label_cap_stack=0.729*11,label_z_stack_num=16.0,label_wall="X",label_font="Liberation Sans",
  label_horizontal=False,snap_protrusion="0.38 mm",cover_h_num=46.0,lid_h_num=32.0,cap_h_num=2.0,lid_bevel=True,
  pins=[("-10 mm","0 mm"),("10 mm","0 mm"),("0 mm","1.2 mm")],vents=[("-5 mm",-5.0,0.0),("5 mm",5.0,0.0)])

def build(out,parts):
    d=D(); params(d,DREMEL)
    # cover_common reads label params defined here
    d.add("parameters.add",name="label_cap_h_stack",expression="label_cap_h",comment="stackable lid label cap height")
    if "base" in parts: base(d,DREMEL)
    if "insert" in parts: insert(d,DREMEL)
    if "cover" in parts: cover(d,DREMEL)
    if "stack" in parts: stack(d,DREMEL)
    d.save(out)
if __name__=="__main__":
    parts=tuple(sys.argv[1].split(",")) if len(sys.argv)>1 else ("base","insert","cover","stack")
    build("dremel.json",parts)
    r,res=run("dremel.json","--save","dremel.solidcraft","--validation","off")
    print(r.stderr[:800])
