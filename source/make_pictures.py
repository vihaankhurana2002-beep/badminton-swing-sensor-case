"""Shaded pictures of the design (ray-marched from the same geometry)."""
import numpy as np, sys; from concurrent.futures import ProcessPoolExecutor; from geom import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent.parent/"Pictures"
C={"Base":(.20,.29,.38),"Lid":(.88,.90,.92),"Strap":(.90,.44,.19),"Pad_top":(.42,.42,.44),"Pad_bottom":(.42,.42,.44),"Hinge_pin":(.72,.74,.77),"Battery":(.45,.58,.76),"Board":(.13,.48,.34),"Clip_A_option":(.20,.29,.38),"Racket":(.16,.17,.20),"Grip":(.75,.22,.22),"String":(.80,.82,.78)}
def racket(P,part):
    x,y,z=P; cap=lambda r,a,b:np.maximum(np.hypot(y,z)-r,np.maximum(a-x,x-b))
    if part=="Grip": return cap(13,-225,-55)
    e=np.hypot((x-335)/1.0,y*1.27); ring=np.hypot((e-124)*.8,z)-5
    if part=="Racket": 
        cone=np.maximum((np.hypot(y,z)-(3.5+np.clip(-x-25,0,40)*.2))*.9,np.maximum(-56-x,x+20))
        return np.minimum(np.minimum(cap(D.SHAFT_R,-30,214),cone),ring)
    g=lambda q:np.abs((q+5)%10-5); return np.maximum(np.minimum(np.hypot(g(x-335),z),np.hypot(g(y),z))-.6,(e-122)*.75)
def field(n,P,off):
    Q=[P[k]-off[k] for k in range(3)]
    return racket(Q,n) if n in("Racket","Grip","String") else sdf(ALL[n],Q)
def trace(items,view,centre,wide,px,asp=.62):
    """view = direction from the object to the eye"""
    f=-np.array(view,float); f/=np.linalg.norm(f); up=np.array([0,0,1.]) if abs(f[2])<.95 else np.array([0,1.,0]); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
    W,H=px,int(px*asp); a,b=np.meshgrid((np.arange(W)+.5)/W-.5,.5-(np.arange(H)+.5)/H); o=np.array(centre)+(a*wide).reshape(-1,1)*r+(b*wide*asp).reshape(-1,1)*u-f*wide*1.5
    t=np.zeros(len(o)); live=np.arange(len(o)); hit=np.full(len(o),-1)
    allf=lambda p:np.stack([field(n,(p[:,0],p[:,1],p[:,2]),q) for n,q in items])
    eps=wide/px*.12
    for _ in range(220):
        p=o[live]+t[live,None]*f; d=allf(p); k=d.argmin(0); m=d[k,np.arange(len(k))]; h=m<eps; hit[live[h]]=k[h]; t[live]+=np.maximum(m,eps*.6)*.98; live=live[~h&(t[live]<wide*3.2)]
        if not len(live): break
    img=np.ones((len(o),3)); i=np.where(hit>=0)[0]; p=o[i]+t[i,None]*f; n=np.zeros((len(i),3)); e=max(eps,.02)
    for k,(nm,q) in enumerate(items):
        s=hit[i]==k
        if s.any():
            for ax in range(3):
                g=np.zeros(3); g[ax]=e; A=p[s]+g; B=p[s]-g; n[s,ax]=field(nm,A.T,q)-field(nm,B.T,q)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; L=(-f*.55+u*.75+r*-.45); L/=np.linalg.norm(L)
    base=np.array([C[n_] for n_,_ in items])[hit[i]]; sh=.42+.58*np.clip(n@L,0,1)+.10*np.clip(n@-f,0,1); img[i]=np.clip(base*sh[:,None],0,1)
    N=np.zeros((len(o),3)); N[i]=n; dep=np.where(hit>=0,t,wide*4).reshape(H,W); N=N.reshape(H,W,3); I=hit.reshape(H,W); ed=np.zeros((H,W),bool)
    for ax in(0,1):
        s1=[slice(None)]*2; s2=[slice(None)]*2; s1[ax]=slice(1,None); s2[ax]=slice(None,-1); s1,s2=tuple(s1),tuple(s2)
        ed[s1]|=(I[s1]!=I[s2])|(np.abs(dep[s1]-dep[s2])>wide/px*7)|((N[s1]*N[s2]).sum(-1)<.75)&(I[s1]>=0)&(I[s2]>=0)
    img=img.reshape(H,W,3); proj=lambda q:(float((np.array(q)-centre)@r/wide+.5)*W,(.5-float((np.array(q)-centre)@u/(wide*asp)))*H)
    return img,ed,proj
def save(name,img,ed,labels=(),title="",line=.35):
    img=img.copy(); img[ed]=img[ed]*line; H,W=ed.shape; f,ax=plt.subplots(figsize=(W/150,H/150)); ax.imshow(img,interpolation="lanczos"); ax.axis("off")
    for s,(x,y),(tx,ty) in labels: ax.annotate(s,(x,y),(tx,ty),fontsize=9.5,color="#1b2733",va="center",ha="left" if tx>x else "right",arrowprops=dict(arrowstyle="-",color="#53606c",lw=.8),bbox=dict(fc="white",ec="none",pad=1.5))
    if title: ax.text(12,20,title,fontsize=12,weight="bold",va="top",color="#1b2733")
    f.subplots_adjust(0,0,1,1); f.savefig(OUT/name,dpi=170); plt.close(f)
NONE=(0,0,0); ASM=["Base","Lid","Strap","Pad_top","Pad_bottom","Hinge_pin","Battery","Board"]
def exploded():
    off={"Lid":(0,0,38),"Board":(0,0,26),"Battery":(0,0,15),"Base":NONE,"Pad_top":(0,0,-9),"Hinge_pin":(-24,0,0),"Pad_bottom":(0,0,-17),"Strap":(0,0,-28)}
    i,e,pr=trace([(n,off[n]) for n in off],(.62,-1,.52),(14,0,12),142,1300,.78); H,W=e.shape
    pt={"Lid":(18,0,55),"Board":(17,-8.9,38),"Battery":(16,-6,26),"Base":(18.4,-5,12),"Pad_top":(9,0,-5),"Hinge_pin":(-32,D.HY,0),"Pad_bottom":(9,0,-20.5),"Strap":(9,4,-32)}
    tx={"Lid":"1  Lid: 2 tongues, 2 snaps","Board":"2  Board with motion sensor","Battery":"3  Battery","Base":"4  Base: tray and saddle","Pad_top":"5  Soft pad, upper","Hinge_pin":"6  Hinge pin","Pad_bottom":"7  Soft pad, lower","Strap":"8  Strap with latch"}
    save("Exploded_view.png",i,e,[(tx[n],pr(q),((W*.70 if n!="Hinge_pin" else W*.10),pr(q)[1]+(0 if n!="Hinge_pin" else 45))) for n,q in pt.items()],"Exploded view")
def assembled(): i,e,_=trace([(n,NONE) for n in ASM],(.7,-1,.55),(0,0,6),58,1100); save("Assembled.png",i,e,title="Closed case (USB-C end on the right)")
def latch(): i,e,_=trace([(n,NONE) for n in ASM],(.75,1,-.35),(0,0,6),58,1100); save("Latch_side.png",i,e,title="Latch side, seen from below")
def onracket(): i,e,_=trace([(n,NONE) for n in ASM]+[("Racket",NONE),("Grip",NONE)],(.35,-1,.55),(5,0,2),130,1200,.5); save("On_racket_close.png",i,e,title="Clipped on the shaft, just above the cone")
def whole(): i,e,_=trace([(n,NONE) for n in ASM]+[("Racket",NONE),("Grip",NONE),("String",NONE)],(.1,-.6,1),(118,0,0),720,1200,.42); save("On_racket_whole.png",i,e,line=.7,title="On a full-size racket")
def clipa(): i,e,_=trace([("Clip_A_option",NONE),("Lid",NONE)],(.75,-1,-.35),(0,0,6),58,1100); save("Clip_A_option.png",i,e,title="Clip A: push-on C-clip (rejected)")
def section():
    y=np.arange(-14,14,.02); z=np.arange(-7.5,18.8,.02); Y,Z=np.meshgrid(y,z); f,axs=plt.subplots(1,3,figsize=(15,5.4))
    for ax,x,t in zip(axs,(0.,-11.,16.5),("Through the clip (middle)","Through the lid catches","Through the USB end")):
        im=np.ones(Y.shape+(3,))
        for n in ASM: im[sdf(ALL[n],(np.full_like(Y,x),Y,Z))<0]=C[n]
        if 1: ax.add_patch(plt.Circle((0,0),D.SHAFT_R,fc="#2a2c31"))
        ax.imshow(im,extent=(y[0],y[-1],z[0],z[-1]),origin="lower"); ax.set_title(t,fontsize=11); ax.set_xlabel("mm"); [ax.spines[k].set_visible(False) for k in ax.spines]
    f.savefig(OUT/"Cross_sections.png",dpi=150,bbox_inches="tight"); plt.close(f)
def go(n): globals()[n](); return n
if __name__=="__main__":
    with ProcessPoolExecutor(5) as ex: print(*ex.map(go,sys.argv[1:] or ["exploded","assembled","latch","onracket","whole","clipa","section"]))
