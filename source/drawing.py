"""One A3 drawing of the base, with tolerances."""
from make_pictures import *; import matplotlib.patches as mp; from matplotlib.backends.backend_pdf import PdfPages
INK="#111"
def view(v,c,w,asp=1.0): _,e,_=trace([("Base",NONE)],v,c,w,900,asp); return e
VW={"front":((0,-1,0),(0,0,6),42),"end":((1,0,0),(0,0,6),42),"top":((0,0,1),(0,0,6),42),"bottom":((0,0,-1),(0,0,6),42)}
def one(k): return k,view(*VW[k])
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex: E_=dict(ex.map(one,VW))
    f=plt.figure(figsize=(16.54,11.69)); ax=f.add_axes([0,0,1,1]); ax.set_xlim(0,420); ax.set_ylim(0,297); ax.axis("off"); S=3.0
    ax.add_patch(mp.Rectangle((8,8),404,281,fill=False,lw=1.6)); pos={"top":(95,222),"front":(95,112),"end":(232,112),"bottom":(232,222)}
    for k,(cx,cy) in pos.items():
        e=E_[k]; e=e|np.roll(e,1,0)|np.roll(e,1,1); im=np.ones(e.shape+(4,)); im[...,:3]=.07; im[...,3]=e; h=42*S/2; ax.imshow(im,extent=(cx-h,cx+h,cy-h,cy+h),interpolation="antialiased",zorder=2)
    ax.set_xlim(0,420); ax.set_ylim(0,297); ax.set_aspect("equal")
    def P(k,a,z): cx,cy=pos[k]; return cx+a*S,cy+(z-(6 if k in("front","end") else 0))*S
    def dim(p,q,o,t,ver=False,small=False):
        kw=dict(arrowstyle="<|-|>",color=INK,lw=.7,shrinkA=0,shrinkB=0,mutation_scale=8)
        if ver:
            x=o; [ax.plot([a[0],x+(1.5 if x>a[0] else -1.5)],[a[1]]*2,color=INK,lw=.45) for a in(p,q)]; ax.annotate("",(x,p[1]),(x,q[1]),arrowprops=kw); ax.text(x+2 if small else x-1.2,(p[1]+q[1])/2,t,rotation=0 if small else 90,ha="left" if small else "right",va="center",fontsize=8.5)
        else:
            y=o; [ax.plot([a[0]]*2,[a[1],y+(1.5 if y>a[1] else -1.5)],color=INK,lw=.45) for a in(p,q)]; ax.annotate("",(p[0],y),(q[0],y),arrowprops=kw); ax.text((p[0]+q[0])/2,y+1,t,ha="center",va="bottom",fontsize=8.5)
    def lead(p,q,t): ax.annotate(t,p,q,fontsize=8.5,va="center",ha="left" if q[0]>p[0] else "right",arrowprops=dict(arrowstyle="-|>",color=INK,lw=.7,mutation_scale=8),bbox=dict(fc="white",ec="none",pad=1),zorder=5)
    X,Y,cw=D.LX,D.LY,D.CW
    dim(P("top",-X,Y),P("top",X,Y),265,f"{2*X:.1f} ±0.3"); dim(P("top",-X,-Y),P("top",-X,Y),30,f"{2*Y:.1f} ±0.3",True)
    dim(P("top",-D.IX,-Y+1.2),P("top",D.IX,-Y+1.2),181,f"{2*D.IX:.1f} +0.3/0  inside"); dim(P("top",X-1.2,-D.IY),P("top",X-1.2,D.IY),161,f"{2*D.IY:.1f} +0.3/0  inside",True)
    dim(P("front",-X,D.Z0),P("front",-X,D.ZT),30,f"{D.ZT-D.Z0:.1f} ±0.2",True); dim(P("front",-cw,-2.1),P("front",cw,-2.1),78,f"{D.CLIP_W:.1f} ±0.3")
    dim(P("front",-14.3,D.ZT),P("front",-7.7,D.ZT),152,"6.6 +0.2/0"); dim(P("front",-7.7,D.ZT-8.2),P("front",-7.7,D.ZT-6.5),84,"1.7 +0.2/0",True,True)
    lead(P("end",0,D.RB),(268,74),f"Ø{2*D.RB:.1f} +0.2/0 bore\n(shaft Ø{D.SHAFT_D:.1f} + pads)"); lead(P("end",D.HY,0),(196,78),"Ø1.6 +0.1/0\nhinge pin")
    dim(P("end",-4.9,D.ZT),P("end",4.9,D.ZT),152,"9.8 +0.3/0  USB-C"); dim(P("end",D.HY,-2),P("end",0,-4),66,f"{-D.HY:.1f} ±0.1"); dim(P("end",D.LY1,0),P("end",D.LY1,3.5),262,"3.5 ±0.1 latch step",True,True)
    lead(P("bottom",0,D.LY1-.5),(290,262),"Latch pocket\n12.8 x 1.0 +0.1/0 deep")
    for k,t in(("top","TOP (lid removed)"),("bottom","UNDERSIDE"),("front","FRONT (hinge side)"),("end","USB END")): cx,cy=pos[k]; ax.text(cx,{"top":279,"bottom":279,"front":168,"end":168}[k],t,ha="center",fontsize=10.5,weight="bold")
    ax.text(300,205,"NOTES\n1. All sizes in mm. Do not scale the print.\n2. Material: nylon PA12, MJF or SLS.\n3. Untoleranced sizes: ±0.3.\n4. Walls 1.2 nominal.\n5. Break sharp outside edges R0.6 min.\n6. Outer corners R3.0, inner corners R1.8.\n7. Critical to function: bore, hinge pin hole,\n    latch step 3.5, lid snap windows.\n8. Fits a Ø7.0 racket shaft with 1 mm\n    silicone pads.",fontsize=9.5,va="top",linespacing=1.55)
    x0,y0=292,14; ax.add_patch(mp.Rectangle((x0,y0),114,52,fill=False,lw=1.1))
    for i,(a,b) in enumerate([("Title","Racket sensor case: BASE"),("Project","Badminton swing sensor case"),("Material","PA12, natural or dyed"),("Scale","3:1 on A3      Views: labelled"),("Status","Draft A, not yet made or measured"),("Drawn by","")]):
        y=y0+52-8.67*(i+1); ax.plot([x0,x0+114],[y,y],color=INK,lw=.6); ax.text(x0+2,y+4.3,a,fontsize=8,va="center",color="#555"); ax.text(x0+26,y+4.3,b,fontsize=9.5 if i else 11,va="center",weight="bold" if not i else "normal")
    ax.plot([x0+24]*2,[y0,y0+52],color=INK,lw=.6); R=Path(__file__).resolve().parent.parent; f.savefig(R/"Drawing_base.pdf"); f.savefig(R/"Pictures/Drawing_base.png",dpi=120)
