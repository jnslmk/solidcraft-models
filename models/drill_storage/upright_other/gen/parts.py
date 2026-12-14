from hexbox import *
from build_hex_base import hex_sets, Yd

def insert(d,v):
    Y=Yd(v); cy_=Y["cart"]
    B="Insert"; oxn="x_insert"; ox=50
    cx="x_insert"
    d.rect("Insert_s","0 mm","cart_w",cy_,"cart_r",cx); d.extrude("Insert_s","cart_h","Insert","new",B)
    xm="x_insert + cart_w/2 + key_d/2 - key_root/2"
    dep="key_d + key_root"
    a=d.rect("Rib_a","0 mm",f"({dep}) - 2*key_lead","key_w - 2*key_lead","key_fillet - key_lead",xm)
    b=d.rect("Rib_b","key_lead",dep,"key_w","key_fillet",xm)
    d.loft(a,b,"RibLead","join",B)
    d.extrude(b,"cart_h - key_lead","RibBody","join",B)
    lv=[]
    for z,r in (("cart_below_bead - bead_lead_in","0 mm"),("cart_below_bead - bead_tip/2","cart_bead"),("cart_below_bead + bead_tip/2","cart_bead"),("cart_below_bead + bead_back","0 mm")):
        lv.append((z,(f"cart_w+2*({r})",f"{cy_}+2*({r})",f"cart_r+({r})"),("cart_w-0.02 mm",f"{cy_}-0.02 mm","cart_r-0.01 mm")))
    ring_levels(d,B+"Bead",lv,cx,"0 mm","join",B)
    rim_chamfer(d,B,cx,"0 mm","cart_w",cy_,"cart_r","cart_h","rim_ch","TopChamfer")
    rim_chamfer(d,B,cx,"0 mm","cart_w",cy_,"cart_r","0 mm","rim_ch","BottomChamfer",bottom=True)
    d.add("parameters.add",name="land_r",expression="(hex_af + land_fit)/sqrt(3)",comment="grip land circumradius")
    d.add("parameters.add",name="relief_r",expression="(hex_af + relief_fit)/sqrt(3)",comment="relief circumradius")
    def feats(tag,cxx,cyy):
        s0=d.hexs(f"{tag}_f0","0 mm","land_r + foot_relief",cxx[0],cyy[0],cxx[1],cyy[1])
        s1=d.hexs(f"{tag}_f1","foot_relief","land_r",cxx[0],cyy[0],cxx[1],cyy[1])
        d.loft(s0,s1,f"{tag}_foot","cut",B)
        l0=d.hexs(f"{tag}_l0","foot_relief","land_r",cxx[0],cyy[0],cxx[1],cyy[1])
        d.extrude(l0,"land_h - foot_relief",f"{tag}_land","cut",B)
        a0=d.hexs(f"{tag}_a0","land_h","land_r",cxx[0],cyy[0],cxx[1],cyy[1])
        a1=d.hexs(f"{tag}_a1","land_h + land_lead","relief_r",cxx[0],cyy[0],cxx[1],cyy[1])
        d.loft(a0,a1,f"{tag}_leadin","cut",B)
        r0=d.hexs(f"{tag}_r0","land_h + land_lead","relief_r",cxx[0],cyy[0],cxx[1],cyy[1])
        d.extrude(r0,"cart_h - land_h - land_lead + 0.05 mm",f"{tag}_relief","cut",B)
        m0=d.hexs(f"{tag}_m0","cart_h - cart_ch","relief_r",cxx[0],cyy[0],cxx[1],cyy[1])
        m1=d.hexs(f"{tag}_m1","cart_h + 0.05 mm","relief_r + cart_ch + 0.05 mm",cxx[0],cyy[0],cxx[1],cyy[1])
        d.loft(m0,m1,f"{tag}_mouth","cut",B)
        return [f"{tag}_foot",f"{tag}_land",f"{tag}_leadin",f"{tag}_relief",f"{tag}_mouth"]
    hex_sets(d,v,"I",ox,oxn,None,None,feats,B)

def cover_common(d,v,B,oxn,ox,lid=False,tag="Cover"):
    X=oxn; Y=Yd(v)
    h="cover_h" if not lid else "lid_h"
    hn=v["cover_h_num"] if not lid else v["lid_h_num"]
    cap="cap_h"
    d.rect(tag+"_s","0 mm","pad",Y["cover"],"corner_r",X); d.extrude(tag+"_s",h,tag,"new",B)
    if not lid:
        d.add("solid.fillet",edges=[[ox+20.75,0,0]],radius="top_fillet",name=tag+"Pillow",targets=[B])
    if lid and v.get("lid_bevel"):
        d.add("solid.chamfer",edges=[[ox+20.75,0,0]],distance="top_fillet",name=tag+"BedBevel",targets=[B])
    d.add("solid.chamfer",edges=[[ox+20.75,0,hn]],distance="seat_ch",name=tag+"SeatChamfer",targets=[B])
    d.rect(tag+"Bore_s",cap,"inner_w",Y["inner"],"inner_r",X); d.extrude(tag+"Bore_s",f"{h} - {cap} + 1 mm",tag+"Bore","cut",B)
    d.add("solid.fillet",edges=[[ox+19.8,0,v["cap_h_num"]]],radius="cap_fillet",name=tag+"CeilingFillet",targets=[B])
    a=d.rect(tag+"Mouth_a",f"{h} - mouth_ch","inner_w",Y["inner"],"inner_r",X)
    b=d.rect(tag+"Mouth_b",f"{h} + 0.05 mm","inner_w + 2*(mouth_ch+0.05 mm)",f"{Y['inner']} + 2*(mouth_ch+0.05 mm)","inner_r + mouth_ch + 0.05 mm",X)
    d.loft(a,b,tag+"Mouth","cut",B)
    lv=[]
    for z,r in ((f"{h} - snap_z - snap_back","0 mm"),(f"{h} - snap_z - snap_tip/2","snap_protrusion"),(f"{h} - snap_z + snap_tip/2","snap_protrusion"),(f"{h} - snap_z + snap_lead","0 mm")):
        lv.append((z,("inner_w + 0.02 mm",f"{Y['inner']} + 0.02 mm","inner_r + 0.01 mm"),(f"inner_w - 2*({r})",f"{Y['inner']} - 2*({r})",f"inner_r - ({r})")))
    ring_levels(d,tag+"Bead",lv,X,"0 mm","join",B)
    if v.get("label_wall")=="X": xd,yd=[0,-1,0],[0,0,-1]
    elif v["label_horizontal"]: xd,yd=[-1,0,0],[0,0,-1]
    else: xd,yd=[0,0,-1],[1,0,0]
    zlabel=(v["cover_h_num"]-v["label_z_num"]) if not lid else (v["lid_h_num"]-v["label_z_stack_num"])
    lx,ly=(ox+20.75,0) if v.get("label_wall")=="X" else (ox,-20.75)
    d.add("sketch.create",plane={"origin":[lx,ly,zlabel],"x_dir":xd,"y_dir":yd},name=tag+"Label_s")
    d.add("sketch.text",text=v["label"],at=[0,0],height=("label_cap_h_stack" if lid else "label_cap_h"),align="center",vertical_align="middle",font=v.get("label_font","Liberation Sans"))
    d.add("sketch.finish")
    d.extrude(tag+"Label_s","label_depth",tag+"Label","cut",B,direction="negative")

def cover_params(d,v):
    P=lambda n,e,c="": d.add("parameters.add",name=n,expression=e,comment=c)
    P("bit_len",v["bit_len"],"longest tool the cover must clear")
    P("tip_clear","1 mm","tool tip clearance under the cap (family COVER_TIP_CLEARANCE)")
    P("inner_w","39.6 mm","cover bore (frozen family joint)")
    P("inner_r","corner_r - (pad - inner_w)/2","cover bore corner radius")
    if v.get("double"): P("inner_y","inner_w + grid","1x2 cover bore length")
    P("cap_h","1 mm","solid cap thickness")
    P("cap_fillet","1.5 mm","cap inner fillet")
    P("mouth_ch","0.3 mm","cover mouth lead-in")
    P("seat_ch","0.2 mm","cover seating rim chamfer")
    P("top_fillet","2.5 mm","pillow-top fillet")
    P("snap_protrusion",v["snap_protrusion"],"cover snap bead protrusion")
    P("snap_lead","2.4 mm","cover bead insertion ramp run")
    P("snap_back","1.1 mm","cover bead retention face run")
    P("label_depth","0.5 mm","engraving depth")
    P("label_cap_h",f"{v['label_cap_h']:.3f} mm","engraving cap height (fitted to the face as in the source label_fit)")
    P("label_z",f"{v['label_z_num']:.3f} mm","engraving centre height above the open rim (use pose)")
    P("label_cap_h_stack",f"{v['label_cap_stack']:.3f} mm","engraving cap height, stackable cover")
    P("label_z_stack",f"{v['label_z_stack_num']:.3f} mm","engraving centre height above the open rim, stackable cover (use pose)")
    P("cover_h","ceil((guide_floor + bit_len + tip_clear + cap_h)/7 mm)*7 mm - body_top","smooth cover height (quantised to 7 mm Gridfinity units)")
    P("stack_fit","0.22 mm","PETG sliding fit, stack socket (diametral)")
    P("stack_lip_w","42 mm","stackable lip width (grid pitch)")
    P("stack_lip_r","corner_r + (stack_lip_w - pad)/2","stackable lip corner radius")
    P("joint_depth","0.4 mm","crush-socket depth")
    P("joint_press","-0.1 mm","PETG press fit (interference) on the crush cones")
    P("joint_pin_h","0.3 mm","crush cone height")
    P("cover_stack_h","ceil((guide_floor + bit_len + tip_clear + cap_h + foot_h - foot_h)/7 mm)*7 mm + foot_h - body_top","stackable cover height incl. 4.4 mm socket lip")
    P("lid_h","cover_stack_h - foot_h","stackable lid-body height (z=0 is the socket roof plane)")
    P("x_lid","150 mm","layout: stackable lid body X"); P("x_lips","200 mm","layout: stacking lips X")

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
    d.rect("Lips_s","0 mm","stack_lip_w","stack_lip_w","stack_lip_r",X); d.extrude("Lips_s","foot_h","Lips","new",B)
    lv=[("-0.05 mm","pad + stack_fit + 0.1 mm","corner_r + stack_fit/2 + 0.05 mm"),
        ("foot_c3","pad - 2*foot_c3 + stack_fit","corner_r - foot_c3 + stack_fit/2"),
        ("foot_h - foot_c1","pad - 2*foot_c3 + stack_fit","corner_r - foot_c3 + stack_fit/2"),
        ("foot_h","pad - 2*(foot_c1+foot_c3) + stack_fit","corner_r - foot_c1 - foot_c3 + stack_fit/2")]
    nm=[d.rect(f"Sock_s{i}",z,w,w,r,X) for i,(z,w,r) in enumerate(lv)]
    for i in range(3): d.loft(nm[i],nm[i+1],f"Sock_{i}","cut",B)
    for i,(px,py) in enumerate(v["pins"]):
        d.add("solid.cone",radius="joint_depth - joint_press/2",top_radius="0 mm",height="joint_pin_h",base=[f"x_lips + ({px})",py,"foot_h"],operation="join",name=f"Lips_pin{i}",targets=[B])

def cover(d,v):
    cover_common(d,v,"Cover","x_cover",100,lid=False,tag="Cover")
