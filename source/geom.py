"""Signed-distance version of the same parts: used for volumes, clash checks and pictures."""
import sys; from pathlib import Path; import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"CAD/RacketSensorCase")); import design as D
def prim(o,P):
    x,y,z=P; sx=np.maximum(o["x"][0]-x,x-o["x"][1])
    if o["k"]=="box":
        r=o["r"]; c=lambda a,q:abs(q-(a[0]+a[1])/2)-(a[1]-a[0])/2
        a,b=c(o["x"],x)+r,c(o["y"],y)+r; d=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
        return np.maximum(d,c(o["z"],z))
    if o["k"]=="cyl": return np.maximum(np.hypot(y-o["c"][0],z-o["c"][1])-o["r"],sx)
    p=np.array(o["p"],float); q=np.roll(p,-1,0); area=np.sum(p[:,0]*q[:,1]-q[:,0]*p[:,1]); s=np.sign(area); d=-np.inf   # convex polygons only
    for a,b in zip(p,q):
        e=b-a; n=np.array([e[1],-e[0]])*s/np.hypot(*e); d=np.maximum(d,(y-a[0])*n[0]+(z-a[1])*n[1])
    return np.maximum(d,sx)
def sdf(ops,P):
    d=None
    for o in ops:
        q=prim(o,P); d=q if d is None else (np.minimum(d,q) if o["op"]=="add" else np.maximum(d,-q))
    return d
ALL={**D.PARTS,**D.EXTRA}
def grid(h=.1,lo=(-19.5,-14,-7),hi=(19.5,14,20)): return [np.arange(a+h/2,b,h,dtype=np.float32) for a,b in zip(lo,hi)]
def solid(name,h=.1):
    X,Y,Z=grid(h); return np.stack([sdf(ALL[name],np.meshgrid(np.float32([x]),Y,Z,indexing="ij"))[0]<0 for x in X])
