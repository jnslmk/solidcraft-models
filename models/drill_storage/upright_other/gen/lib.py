import json, subprocess, sys, os
class Gen:
    def __init__(s): s.c=[]
    def add(s,cmd,**p): s.c.append({"command":cmd,"params":p}); return s
    def param(s,name,expr,**kw): return s.add("parameters.add",name=name,expression=expr,**kw)
    def rr(s,name,z,w,h,r,cx="0",cy="0",plane="XY",finish=True):
        """rounded-rect sketch on XY at offset z (expr string), centred at cx,cy (expr)"""
        s.add("sketch.create",plane=plane,name=name,offset=z)
        s.add("sketch.rectangle.rounded",p0=[f"({cx})-({w})/2",f"({cy})-({h})/2"],p1=[f"({cx})+({w})/2",f"({cy})+({h})/2"],radius=r)
        if finish: s.add("sketch.finish")
        return s
    def save(s,path): json.dump({"commands":s.c},open(path,"w"),indent=0)
def run(path,*args,out=None):
    out=out or path.replace('.json','.out')
    r=subprocess.run(["solidcraft-cli","run",path,"--results","--quiet","--json-out",out,*args],capture_output=True,text=True)
    d=json.load(open(out)) if os.path.exists(out) else None
    return r,d
