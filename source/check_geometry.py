"""Volumes, one-piece check, clash check, and strap opening check on a 0.1 mm grid."""
import numpy as np, json, itertools; from concurrent.futures import ProcessPoolExecutor; from geom import *
h=.1; LO=np.array([-19.5,-14,-7])
def pieces(s):
    s=s.copy(); n=0
    while s.any():
        f=np.zeros_like(s); f[np.unravel_index(s.argmax(),s.shape)]=True; c=0
        while True:
            for ax in range(3):
                a=np.moveaxis(f,ax,0); b=np.moveaxis(s,ax,0)
                for i in range(1,len(a)): a[i]|=a[i-1]&b[i]
                for i in range(len(a)-2,-1,-1): a[i]|=a[i+1]&b[i]
            k=int(f.sum())
            if k==c: break
            c=k
        s&=~f; n+=c*h**3>.05
    return n
def work(n): s=solid(n,h); return n,np.packbits(s),s.shape,float(s.sum()*h**3),pieces(s)
def swing(t):
    X,Y,Z=grid(h); r=np.radians(t); v=0; m=[]
    for x in X[(X>-9.5)&(X<9.5)]:
        P=np.meshgrid(np.float32([x]),Y,Z,indexing="ij"); y,z=P[1]-D.HY,P[2]
        # strap opened by t degrees about the hinge = strap field sampled at the point turned back
        q=(sdf(ALL["Base"],P)<0)&(sdf(ALL["Strap"],[P[0],y*np.cos(r)-z*np.sin(r)+D.HY,y*np.sin(r)+z*np.cos(r)])<0)
        if q.any(): v+=q.sum()*h**3; w=np.argwhere(q); m.append([Y[w[:,1]].min(),Y[w[:,1]].max(),Z[w[:,2]].min(),Z[w[:,2]].max()])
    m=np.array(m); return t,round(float(v),2),[] if not len(m) else [round(float(q),1) for q in(m[:,0].min(),m[:,1].max(),m[:,2].min(),m[:,3].max())]
if __name__=="__main__":
    with ProcessPoolExecutor(6) as ex:
        a=ex.map(work,ALL); b=ex.map(swing,[0,2,4,8,15,30,60,90]); S={};V={}
        for n,s,sh,v,p in a: S[n]=np.unpackbits(s,count=int(np.prod(sh))).reshape(sh).astype(bool); V[n]=v; print(f"{n:14s} {v:8.1f} mm3  pieces {p}")
        for t,v,w in b: print("strap open",t,"deg: overlap with base",v,"mm3",w)
    bad=0
    for a,b in itertools.combinations(D.PARTS,2):
        q=S[a]&S[b]; v=q.sum()*h**3
        if v>.02: bad+=1; w=np.argwhere(q)*h+LO; print("CLASH",a,b,round(float(v),2),w.min(0).round(1),w.max(0).round(1))
    print("clashes:",bad); json.dump(V,open(Path(__file__).parent/"volumes.json","w"),indent=1)
