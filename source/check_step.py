"""Reads the STEP files back from disk and checks them without using the code that wrote them."""
import re,json,sys; from pathlib import Path; from collections import Counter; import numpy as np
HERE=Path(__file__).resolve().parent; vox=json.load(open(HERE/"volumes.json")); ok=True
for f in sorted((HERE.parent/"CAD/STEP").glob("*.step")):
    t=f.read_text(); E={int(a):b for a,b in re.findall(r"^#(\d+)=(.*);$",t,re.M)}
    refs=lambda i:[int(x) for x in re.findall(r"#(\d+)",E[i])]; kind=lambda i:E[i].split("(")[0]
    miss=[r for i in E for r in refs(i) if r not in E]
    vec=lambda i:np.array([float(x) for x in re.search(r"\(([-\d.,E]+)\)\)",E[i])[1].split(",")]); num=lambda i:float(re.search(r",([-\d.]+)\)$",E[i])[1])
    def frame(i): o,z,x=refs(i); o,z,x=vec(o),vec(z),vec(x); return o,z,x,np.cross(z,x)
    def curve(i):
        a,b,g=refs(i); p,q=vec(refs(a)[0]),vec(refs(b)[0])
        if kind(g)=="LINE": return np.linspace(p,q,2)
        o,z,x,y=frame(refs(g)[0]); r=num(g); an=lambda v:np.arctan2((v-o)@y,(v-o)@x); s,e=an(p),an(q); e+=2*np.pi*(e<=s+1e-9); th=np.linspace(s,e,400)[:,None]; c=o+r*(np.cos(th)*x+np.sin(th)*y)
        assert max(np.linalg.norm(c[0]-p),np.linalg.norm(c[-1]-q))<1e-4,"arc misses its end points"; return c
    print(f.name)
    for s in [i for i in E if kind(i)=="MANIFOLD_SOLID_BREP"]:
        nm=re.search(r"'(.*?)'",E[s])[1]; use=Counter(); V=0; off=0; gap=0; faces=refs(refs(s)[0])
        for a in faces:
            *bs,g=refs(a); o,z,x,y=frame(refs(g)[0]); cyl=kind(g)=="CYLINDRICAL_SURFACE"; r=num(g) if cyl else 0
            for b in bs:
                pts=[]
                for oe in refs(refs(b)[0]):
                    e=refs(oe)[0]; fw=E[oe].endswith(".T.)"); use[e,fw]+=1; c=curve(e); pts.append(c if fw else c[::-1])
                gap=max([gap]+[np.linalg.norm(pts[k][0]-pts[k-1][-1]) for k in range(len(pts))]); P=np.vstack(pts)
                if not cyl: off=max(off,abs((P-o)@z).max()); V+=(o@z)*.5*(np.cross(P,np.roll(P,-1,0)).sum(0)@z)
                else:
                    d=P-o; off=max(off,abs(np.hypot(d@x,d@y)-r).max()); th=np.unwrap(np.arctan2(d@y,d@x)); h=d@z; G=r*(r*th+(o@x)*np.sin(th)-(o@y)*np.cos(th)); V+=((G+np.roll(G,-1))/2*(np.roll(h,-1)-h)).sum()
        V/=3; es={e for e,_ in use}; two=all(use[e,True]==1 and use[e,False]==1 for e in es); good=two and off<1e-5 and gap<1e-6 and abs(V-vox[nm])/vox[nm]<.03 and not miss; ok&=good
        print(f"   {nm:14s} {len(faces):3d} faces  every edge shared by 2 faces: {two}  worst edge off its surface {off:.1e} mm  volume {V:7.1f} vs {vox[nm]:7.1f}  {'PASS' if good else 'FAIL'}")
print("ALL PASS" if ok else "SOMETHING FAILED")
