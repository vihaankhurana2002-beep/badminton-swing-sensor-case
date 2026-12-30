"""Writes real STEP solids (true planes, cylinders, lines and arcs) from design.py, in plain Python.
Facet the parts, combine them with a BSP tree, then merge the facets back into exact faces."""
import sys, json, math; from pathlib import Path; from collections import defaultdict; import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"CAD/RacketSensorCase")); import design as D
sys.setrecursionlimit(20000); EPS=1e-6; SEG=64; OUT=Path(__file__).resolve().parent.parent/"CAD/STEP"
# polygon = (vertices, normal, w, tag). tag = ("p",) or ("c",axis,a,b,r,half)
def poly(v,tag):
    v=[tuple(map(float,q)) for q in v]; a=np.array(v); n=np.zeros(3)
    for i in range(len(a)): n+=np.cross(a[i],a[(i+1)%len(a)])
    n/=np.linalg.norm(n); return (v,tuple(n),float(n@a[0]),tag)
flip=lambda p:(p[0][::-1],tuple(-x for x in p[1]),-p[2],p[3])
def extrude(pts,tags,lo,hi,ax):
    """pts counter-clockwise seen from +axis; tags[i] belongs to side i -> i+1"""
    P=(lambda q,h:(h,q[0],q[1])) if ax=="x" else (lambda q,h:(q[0],q[1],h)); n=len(pts)
    o=[poly([P(q,hi) for q in pts],("p",)),poly([P(q,lo) for q in pts[::-1]],("p",))]
    return o+[poly([P(pts[i],lo),P(pts[(i+1)%n],lo),P(pts[(i+1)%n],hi),P(pts[i],hi)],tags[i]) for i in range(n)]
def arc(cx,cy,r,a0,a1,n): return [(cx+r*math.cos(a0+(a1-a0)*i/n),cy+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def prim(o):
    if o["k"]=="box":
        (x0,x1),(y0,y1),(z0,z1),r=o["x"],o["y"],o["z"],o["r"]
        if not r: return extrude([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[("p",)]*4,z0,z1,"z")
        pts=[];tg=[]
        for cx,cy,a in((x1-r,y0+r,-.5),(x1-r,y1-r,0),(x0+r,y1-r,.5),(x0+r,y0+r,1)):
            q=arc(cx,cy,r,a*math.pi,(a+.5)*math.pi,SEG//4); pts+=q; tg+=[("c","z",round(cx,6),round(cy,6),r,0)]*(len(q)-1)+[("p",)]
        return extrude(pts,tg,z0,z1,"z")
    if o["k"]=="cyl":
        a,b=o["c"]; r=o["r"]; q=arc(a,b,r,0,2*math.pi,SEG)[:-1]
        return extrude(q,[("c","x",round(a,6),round(b,6),round(r,6),0 if i<SEG//2 else 1) for i in range(SEG)],*o["x"],"x")
    p=[tuple(q) for q in o["p"]]; ar=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
    return extrude(p if ar>0 else p[::-1],[("p",)]*len(p),*o["x"],"x")
def split(n,w,p,cf,cb,f,b):
    v=p[0]; d=[n[0]*q[0]+n[1]*q[1]+n[2]*q[2]-w for q in v]; t=[1 if x>EPS else 2 if x<-EPS else 0 for x in d]; k=0
    for x in t: k|=x
    if k==0: (cf if n[0]*p[1][0]+n[1]*p[1][1]+n[2]*p[1][2]>0 else cb).append(p)
    elif k==1: f.append(p)
    elif k==2: b.append(p)
    else:
        F=[];B=[]
        for i in range(len(v)):
            j=(i+1)%len(v)
            if t[i]!=2: F.append(v[i])
            if t[i]!=1: B.append(v[i])
            if t[i]|t[j]==3:
                s=d[i]/(d[i]-d[j]); q=tuple(v[i][c]+s*(v[j][c]-v[i][c]) for c in range(3)); F.append(q);B.append(q)
        if len(F)>2: f.append((F,)+p[1:])
        if len(B)>2: b.append((B,)+p[1:])
class Node:
    def __init__(s,ps=()): s.pl=None;s.f=s.b=None;s.ps=[]; ps and s.build(list(ps))
    def build(s,ps):
        if not ps: return
        if s.pl is None: s.pl=(ps[0][1],ps[0][2])
        f=[];b=[]
        for p in ps: split(*s.pl,p,s.ps,s.ps,f,b)
        if f: s.f=s.f or Node(); s.f.build(f)
        if b: s.b=s.b or Node(); s.b.build(b)
    def invert(s):
        s.ps=[flip(p) for p in s.ps]; n,w=s.pl; s.pl=(tuple(-x for x in n),-w)
        if s.f: s.f.invert()
        if s.b: s.b.invert()
        s.f,s.b=s.b,s.f
    def clip(s,ps):
        f=[];b=[]
        for p in ps: split(*s.pl,p,f,b,f,b)
        return (s.f.clip(f) if s.f else f)+(s.b.clip(b) if s.b else [])
    def clipto(s,o):
        s.ps=o.clip(s.ps)
        if s.f: s.f.clipto(o)
        if s.b: s.b.clipto(o)
    def all(s): return s.ps+(s.f.all() if s.f else [])+(s.b.all() if s.b else [])
def boolean(A,B,op):
    a,b=Node(A),Node(B)
    if op=="add": a.clipto(b);b.clipto(a);b.invert();b.clipto(a);b.invert();a.build(b.all())
    else: a.invert();a.clipto(b);b.clipto(a);b.invert();b.clipto(a);b.invert();a.build(b.all());a.invert()
    return a.all()
def touching(ps,q): 
    """Only cut the part of the body near the tool; far facets pass through untouched"""
    lo=np.min([v for p in q for v in p[0]],0)-1e-4; hi=np.max([v for p in q for v in p[0]],0)+1e-4; near=[];far=[]
    for p in ps: a=np.array(p[0]); (near if (a.max(0)>=lo).all() and (a.min(0)<=hi).all() else far).append(p)
    return near,far
def solid(ops):
    ps=prim(ops[0])
    for o in ops[1:]: ps=boolean(ps,prim(o),o["op"])
    return ps

def brep(ps):
    V=[];H={}
    def vid(q):
        c=tuple(int(round(x*2e4)) for x in q)
        for dx in(0,1,-1):
            for dy in(0,1,-1):
                for dz in(0,1,-1):
                    i=H.get((c[0]+dx,c[1]+dy,c[2]+dz))
                    if i is not None and max(abs(V[i][k]-q[k]) for k in range(3))<4e-5: return i
        V.append(q);H[c]=len(V)-1;return len(V)-1
    L=[]
    for v,n,w,t in ps:
        i=[vid(q) for q in v]; i=[a for k,a in enumerate(i) if a!=i[k-1]]
        if len(set(i))>2: L.append((i,n,w,t))
    A=np.array(V)
    def seg(a,b,memo={}):
        d=A[b]-A[a]; l=np.linalg.norm(d); u=d/l; r=A-A[a]; t=r@u; near=np.where((t>1e-4)&(t<l-1e-4)&(np.linalg.norm(r-t[:,None]*u,axis=1)<6e-5))[0]
        return [a]+list(near[np.argsort(t[near])])
    exact={}
    def surf(n,w,t):
        if t[0]=="c": return t,None
        k=tuple(round(x,4)+0. for x in n)+(round(w,3)+0.,); return exact.setdefault(k,("p",)+tuple(n)+(w,)),None
    E=defaultdict(list); keys=[]; sides=[]                                    # directed edge -> facets
    for f,(i,n,w,t) in enumerate(L):
        if t[0]=="c":
            c=A[i].mean(0); r=(c[1]-t[2],c[2]-t[3]) if t[1]=="x" else (c[0]-t[2],c[1]-t[3]); m=(n[1],n[2]) if t[1]=="x" else (n[0],n[1]); sg=1 if r[0]*m[0]+r[1]*m[1]>0 else -1
        else: sg=1
        keys.append((surf(n,w,t)[0],sg))
        for k in range(len(i)):
            c=seg(i[k],i[(k+1)%len(i)])+[i[(k+1)%len(i)]]
            for a,b in zip(c,c[1:]): E[(int(a),int(b))].append(f)
    par=list(range(len(L)))
    def find(x):
        while par[x]!=x: par[x]=par[par[x]];x=par[x]
        return x
    B={}; naked=0; todo=[]
    for (a,b),fs in E.items():
        g=list(E.get((b,a),[])); fs=list(fs)
        for f in fs[:]:
            m=next((x for x in g if keys[x]==keys[f]),None)
            if m is not None: par[find(f)]=find(m); fs.remove(f); g.remove(m)
        if len(fs)!=len(g): naked+=1
        if len(fs)==1 and len(g)==1: todo.append((a,b,fs[0],g[0]))
        elif fs: naked+=1
    for a,b,f,g in todo: B[(a,b)]=(find(f),find(g))
    # chain facet edges that lie between the same two faces into single curves
    deg=defaultdict(list)
    for (a,b),q in B.items(): deg[a].append((a,b))
    S={f:keys[f] for q in B.values() for f in q}
    def through(v):
        o=deg[v]
        if len(o)!=2: return False
        p,q=B[o[0]],B[o[1]]
        if set(p)!=set(q): return False
        k=[S[x][0] for x in p]
        if any(x[0]=="c" for x in k): return True
        a,b=A[o[0][1]]-A[v],A[o[1][1]]-A[v]; return a@b<0 and np.linalg.norm(np.cross(a,b))<1e-3*np.linalg.norm(a)*np.linalg.norm(b)+1e-6
    keep={v for v in deg if not through(v)}; curves=[]; used={}
    for v in sorted(keep):
        for e in deg[v]:
            if e in used: continue
            ch=[e]; 
            while ch[-1][1] not in keep: x=ch[-1]; ch.append(next(o for o in deg[x[1]] if o[1]!=x[0]))
            c=len(curves); curves.append((ch[0][0],ch[-1][1],B[e],[q[0] for q in ch]+[ch[-1][1]]))
            for q in ch: used[q]=(c,1); used[(q[1],q[0])]=(c,-1)
    assert len(used)==len(B),"closed curve without a corner"
    inc=defaultdict(set)
    for a,b,fg,_ in curves:
        for v in(a,b): inc[v]|={S[x][0] for x in fg}
    P={}                                                                       # move corners exactly onto their surfaces
    for v in keep:
        x=A[v].copy()
        for _ in range(12):
            J=[];R=[]
            for k in inc[v]:
                if k[0]=="p": J.append(k[1:4]);R.append(np.dot(k[1:4],x)-k[4])
                else:
                    m=(1,2) if k[1]=="x" else (0,1); d=np.array([x[m[0]]-k[2],x[m[1]]-k[3]]); l=np.linalg.norm(d); g=np.zeros(3); g[list(m)]=d/l; J.append(g);R.append(l-k[4])
            x-=np.linalg.lstsq(np.array(J),np.array(R),rcond=1e-6)[0]
        assert np.linalg.norm(x-A[v])<.02,("corner moved",x,A[v]); P[v]=x
    faces=defaultdict(list)
    for f in S:
        out=defaultdict(list); seen=set()
        for c,(a,b,fg,_) in enumerate(curves):
            if fg[0]==f: out[a].append((c,1,b))
            if fg[1]==f: out[b].append((c,-1,a))
        for a0 in list(out):
            for st in out[a0]:
                if st[:2] in seen: continue
                lp=[];cur=st;start=a0
                while cur[:2] not in seen:
                    seen.add(cur[:2]);lp.append(cur[:2])
                    if cur[2]==start: break
                    nx=[o for o in out[cur[2]] if o[:2] not in seen]; assert len(nx)>=1,"open loop"; cur=nx[0]
                faces[f].append(lp)
    return dict(P=P,curves=curves,faces=dict(faces),S=S,naked=naked,A=A,facets=L)

class Step:
    def __init__(s): s.l=[]
    def __call__(s,t): s.l.append(t); return f"#{len(s.l)}"
fl=lambda x:(lambda t:t if "." in t else t+".")(f"{x+0.:.7f}".rstrip("0"))
def write(path,parts,title,colour):
    w=Step(); tri=lambda v:"("+",".join(fl(float(x)) for x in v)+")"; pt=lambda v:w(f"CARTESIAN_POINT('',{tri(v)})"); dr=lambda v:w(f"DIRECTION('',{tri(v)})")
    ax=lambda o,z,x:w(f"AXIS2_PLACEMENT3D('',{pt(o)},{dr(z)},{dr(x)})")
    app=w("APPLICATION_CONTEXT('automotive design')"); w(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
    pc=w(f"PRODUCT_CONTEXT('',{app},'mechanical')"); pr=w(f"PRODUCT('{title}','{title}','',({pc}))"); w(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part','',({pr}))")
    pf=w(f"PRODUCT_DEFINITION_FORMATION('','',{pr})"); dc=w(f"PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')"); pd=w(f"PRODUCT_DEFINITION('design','',{pf},{dc})"); ps=w(f"PRODUCT_DEFINITION_SHAPE('','',{pd})")
    mm=w("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.))"); ra=w("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))"); sr=w("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    un=w(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-05),{mm},'distance_accuracy_value','')")
    cx=w(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({un})) GLOBAL_UNIT_ASSIGNED_CONTEXT(({mm},{ra},{sr})) REPRESENTATION_CONTEXT('',''))")
    items=[ax((0,0,0),(0,0,1),(1,0,0))]; styled=[]
    for name,b in parts.items():
        VP={v:w(f"VERTEX_POINT('',{pt(x)})") for v,x in b["P"].items()}; EC=[]
        for a,c,fg,ch in b["curves"]:
            ks=[b["S"][f][0] for f in fg]; p,q=b["P"][a],b["P"][c]; cy=next((k for k in ks if k[0]=="c"),None); z=None
            if cy:
                i=0 if cy[1]=="x" else 2
                if any(k[0]=="p" and abs(k[1+i])>.999 for k in ks): z=i
            if z is None: d=q-p; l=np.linalg.norm(d); g=w(f"LINE('',{pt(p)},{w(f'VECTOR({chr(39)*2},{dr(d/l)},1.)')})")
            else:
                o=np.zeros(3); m=[1,2] if z==0 else [0,1]; o[m]=cy[2:4]; o[z]=p[z]; n=np.zeros(3); mid=b["A"][ch[1]] if len(ch)>2 else q
                n[z]=np.sign(np.cross(p-o,mid-o)[z]); g=w(f"CIRCLE('',{ax(o,n,(p-o)/np.linalg.norm(p-o))},{fl(cy[4])})")
            EC.append(w(f"EDGE_CURVE('',{VP[a]},{VP[c]},{g},.T.)"))
        F=[]
        for f,loops in b["faces"].items():
            k,sg=b["S"][f]
            def size(lp): q=np.array([b["P"][b["curves"][c][0]] for c,_ in lp]+[b["A"][x] for c,_ in lp for x in b["curves"][c][3]]); return np.linalg.norm(q.max(0)-q.min(0))
            loops=sorted(loops,key=size,reverse=True); bs=[]
            for i,lp in enumerate(loops):
                oe=",".join(w(f"ORIENTED_EDGE('',*,*,{EC[c]},{'.T.' if s>0 else '.F.'})") for c,s in lp); bs.append(w(f"{'FACE_OUTER_BOUND' if i==0 else 'FACE_BOUND'}('',{w(f'EDGE_LOOP({chr(39)*2},({oe}))')},.T.)"))
            if k[0]=="p":
                n=np.array(k[1:4]); n/=np.linalg.norm(n); x=np.cross(n,(0,0,1) if abs(n[2])<.9 else (1,0,0)); g=w(f"PLANE('',{ax(n*k[4],n,x/np.linalg.norm(x))})"); ss=".T."
            else:
                o=np.zeros(3); m=[1,2] if k[1]=="x" else [0,1]; o[m]=k[2:4]; z=(1,0,0) if k[1]=="x" else (0,0,1); g=w(f"CYLINDRICAL_SURFACE('',{ax(o,z,(0,1,0) if k[1]=='x' else (1,0,0))},{fl(k[4])})"); ss=".T." if sg>0 else ".F."
            F.append(w(f"ADVANCED_FACE('',({','.join(bs)}),{g},{ss})"))
        so=w(f"MANIFOLD_SOLID_BREP('{name}',{w(f'CLOSED_SHELL({chr(39)*2},({chr(44).join(F)}))')})"); items.append(so)
        r,gc,bl=[x/255 for x in colour[name]]; c=w(f"COLOUR_RGB('',{fl(r)},{fl(gc)},{fl(bl)})"); q=w(f"FILL_AREA_STYLE_COLOUR('',{c})"); q=w(f"FILL_AREA_STYLE('',({q}))"); q=w(f"SURFACE_STYLE_FILL_AREA({q})"); q=w(f"SURFACE_SIDE_STYLE('',({q}))"); q=w(f"SURFACE_STYLE_USAGE(.BOTH.,{q})"); q=w(f"PRESENTATION_STYLE_ASSIGNMENT(({q}))"); styled.append(w(f"STYLED_ITEM('',({q}),{so})"))
    sh=w(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{title}',({','.join(items)}),{cx})"); w(f"SHAPE_DEFINITION_REPRESENTATION({ps},{sh})"); w(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(styled)}),{cx})")
    path.write_text("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION((''),'2;1');\nFILE_NAME('"+path.name+"','2026-12-30T00:00:00',(''),(''),'make_step.py','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n"+"\n".join(f"#{i}={t};" for i,t in enumerate(w.l,1))+"\nENDSEC;\nEND-ISO-10303-21;\n",encoding="ascii")
COL={"Base":(45,62,80),"Lid":(236,240,243),"Strap":(222,106,45),"Pad_top":(90,90,90),"Pad_bottom":(90,90,90),"Hinge_pin":(180,185,190),"Battery":(120,150,190),"Board":(35,110,80),"Clip_A_option":(45,62,80)}
def make(n): b=brep(solid({**D.PARTS,**D.EXTRA}[n])); return n,b
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(exist_ok=True); vox=json.load(open(Path(__file__).parent/"volumes.json"))
    with ProcessPoolExecutor(5) as ex: R=dict(ex.map(make,{**D.PARTS,**D.EXTRA}))
    for n,b in R.items():
        vol=sum(np.dot(b["A"][i[0]],np.cross(b["A"][i[k]],b["A"][i[k+1]])) for i,*_ in b["facets"] for k in range(1,len(i)-1))/6
        nl=sum(map(len,b["faces"].values())); chi=len(b["P"])-len(b["curves"])+2*len(b["faces"])-nl
        print(f"{n:14s} faces {len(b['faces']):3d}  curves {len(b['curves']):3d}  open edges {b['naked']}  V-E+F-holes = {chi}  volume {vol:7.1f} (grid check {vox[n]:.1f})")
        if n not in("Battery","Board"): write(OUT/f"{n}.step",{n:b},n,COL)
    write(OUT/"RacketSensorCase_assembly.step",{n:R[n] for n in D.PARTS},"RacketSensorCase",COL)
