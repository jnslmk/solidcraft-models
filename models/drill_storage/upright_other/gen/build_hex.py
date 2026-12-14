import sys
from build_hex_base import *
from parts import *
def build(v,out,parts=("base","insert","cover","stack")):
    d=D(); common_params(d,v)
    if "cover" in parts or "stack" in parts: cover_params(d,v)
    if "base" in parts: base(d,v)
    if "insert" in parts: insert(d,v)
    if "cover" in parts: cover(d,v)
    if "stack" in parts: stack(d,v)
    d.save(out); return d
PIN="(pad - 2*(foot_c1+foot_c3) + stack_fit)/2 + 0.8 mm"
ALLEN=dict(name="allen",hole_depth="21 mm",guide_af="hex_af + 0.49 mm",guide_ch="0.5 mm",cart_ch="0.5 mm",pitch="12.4 mm",
  groups=[(("-hex_pitch",-12.4),("hex_pitch",12.4),3,2,"hex_pitch","hex_pitch"),(("-hex_pitch",-12.4),("-hex_pitch",-12.4),2,1,"2*hex_pitch",None)],
  legend=True,rows=[["8","6","5"],["4","3","2.5"],["2","1.5"]],posx={"8":-12.4,"6":0,"5":12.4,"4":-12.4,"3":0,"2.5":12.4,"2":-12.4,"1.5":12.4},
  bit_len="50 mm",label="ALLEN",label_cap_h=0.729*12.157,label_z_num=21.75,label_cap_stack=0.729*13.0,label_z_stack_num=23.95,
  label_horizontal=False,snap_protrusion="0.45 mm",cover_h_num=45.0,lid_h_num=45.0,cap_h_num=1.0,
  pins=[(PIN,"0 mm"),(f"-({PIN})","0 mm"),("0 mm",PIN),("0 mm",f"-({PIN})"),(PIN,"5 mm")],
  vents=[("19.26 mm",19.26,-7.0),("-19.26 mm",-19.26,-7.0)])
BITS=dict(name="bits",hole_depth="15 mm",guide_af="hex_af + 0.05 mm",guide_ch="0.4 mm",cart_ch="0.2 mm",
  pitch="(cart_w/2 - (hex_af + relief_fit)/sqrt(3) - (1 mm + cart_ch))/1.5",
  groups=[(("-1.5*hex_pitch",-12.702472),("1.5*hex_pitch",12.702472),4,4,"hex_pitch","hex_pitch")],
  legend=False,bit_len="25 mm",label="BITS",label_cap_h=0.729*13.0,label_z_num=11.25,label_cap_stack=0.729*13.0,label_z_stack_num=13.45,
  label_horizontal=True,snap_protrusion="0.35 mm",cover_h_num=24.0,lid_h_num=24.0,cap_h_num=1.0,
  pins=ALLEN["pins"],vents=ALLEN["vents"])
LABELS=(("H1.5","H2","H2.5","H3"),("H4","H5","H6","H8"),("T10","T10","T15","T15"),("T20","T20","T20","T27"),("T25","T25","T25","T40"),("T30","T30","SL6.5","SL8"),("SL3","SL4","SL5","SL6"),("PZ1","PZ2","PZ2","PZ3"),("PH1","PH2","PH2","PH3"))
BITS_DOUBLE=dict(name="bits_double",double=True,hole_depth="15 mm",guide_af="hex_af + 0.05 mm",guide_ch="0.4 mm",cart_ch="0.2 mm",
  pitch=BITS["pitch"],pitch_y="(cart_y/2 - (hex_af + relief_fit)/sqrt(3) - (1 mm + cart_ch))/4",px=8.468314109417834,py=8.425617791031687,
  Y=dict(body="body_y",collar="collar_y",cavity="cavity_y",cart="cart_y",cover="cover_y",inner="inner_y"),
  groups=[(("-1.5*hex_pitch",-12.702471),("4*hex_pitch_y",33.702471),4,9,"hex_pitch","hex_pitch_y")],
  labels36=True,labels=[(lab,c,r) for r,row in enumerate(LABELS) for c,lab in enumerate(row)],
  bit_len="25 mm",label="BITS",label_cap_h=0.729*13.0,label_z_num=11.25,label_cap_stack=0.0,label_z_stack_num=0.0,label_font="Liberation Sans Bold",label_wall="X",
  label_horizontal=False,snap_protrusion="0.35 mm",cover_h_num=24.0,lid_h_num=24.0,cap_h_num=1.0,pins=[],vents=[])
if __name__=="__main__":
    which=sys.argv[1]; parts=tuple(sys.argv[2].split(",")) if len(sys.argv)>2 else ("base","insert","cover","stack")
    v={"allen":ALLEN,"bits":BITS,"bits_double":BITS_DOUBLE}[which]
    build(v,f"{which}.json",parts)
    r,res=run(f"{which}.json","--save",f"{which}.solidcraft")
    print(r.stderr[:800])
