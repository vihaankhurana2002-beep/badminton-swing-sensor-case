"""The one definition of the case geometry (mm). Used by the CAD, picture and check scripts.
Shaft runs along X through the origin; the case sits above it (+Z). Change SHAFT_D for a different racket and rerun."""
SHAFT_D   = 7.0    # my racket shaft
PAD_FREE  = 1.0    # silicone pad thickness before clamping
PAD_COMP  = 0.8    # and after clamping
WALL      = 1.2
BOARD     = (21.0, 17.8, 4.6)   # Seeed XIAO nRF52840 Sense, 21 x 17.8 from Seeed; height incl. USB-C is an estimate
BATTERY   = (33.0, 12.5, 4.2)   # 401230 LiPo, maximum size from a JXR401230 datasheet
CLIP_W    = 18.0

SHAFT_R = SHAFT_D/2
RB  = SHAFT_R + PAD_COMP        # bore radius of the clip
RO  = RB + 1.6                  # strap outer radius
Z0  = RB + 1.2                  # underside of case
FL  = Z0 + WALL                 # inside floor
ZB  = FL + 4.7                  # board shelf
ZT  = ZB + 5.0                  # tray top = lid underside
LX, LY = 18.4, 10.7             # half length and half width outside
IX, IY = LX-WALL, LY-WALL       # inside
HY  = -(RB+4.1)                 # hinge axis Y (Z = 0)
LY1 = RB+3.1                    # base wall at the latch
CW  = CLIP_W/2
PIN = 1.5
LATCH = dict(t=1.2, w=12.0, d=0.7, L=7.8)       # arm thickness, width, hook depth, length
SNAP  = dict(t=1.0, w=6.0,  d=0.6, L=6.6)

def box(op,x0,x1,y0,y1,z0,z1,r=0): return dict(op=op,k="box",x=(x0,x1),y=(y0,y1),z=(z0,z1),r=r)
def cyl(op,y,z,r,x0,x1): return dict(op=op,k="cyl",c=(y,z),r=r,x=(x0,x1))
def prism(op,pts,x0,x1): return dict(op=op,k="prism",p=pts,x=(x0,x1))

def tray():
    o=[box("add",-LX,LX,-LY,LY,Z0,ZT,3.0), box("cut",-IX,IX,-IY,IY,FL,ZT+1,1.8)]
    for x in (-3.0,6.0,14.0):                           # ribs hold the board up and the battery central
        for s in (1,-1): y=sorted((s*6.6,s*(IY+.1))); o.append(box("add",x,x+1.5,y[0],y[1],FL-.1,ZB))
    for s in (1,-1): y=sorted((s*8.0,s*(IY+.1))); o.append(box("add",-5.5,-4.1,y[0],y[1],FL-.1,ZB+2.2))   # board back stop
    o.append(box("cut",IX-.1,LX+.1,-4.9,4.9,ZB+.8,ZT+1))                                    # USB-C opening
    for s in (1,-1):
        y=sorted((s*6.0,s*8.4)); o.append(box("cut",IX-.1,LX+.1,y[0],y[1],ZT-2.3,ZT-1.0)) # lid tongue slots
        y=sorted((s*(IY-.1),s*(LY+.1))); o.append(box("cut",-14.3,-7.7,y[0],y[1],ZT-8.2,ZT-6.5)) # snap windows
    return o
def base():
    "Tray plus the fixed half of clip B (hinged strap)"
    o=tray()
    o.append(box("add",-CW,CW,-(RB+2.7),LY1,0,Z0+.1))
    for a,b in((-CW,-4.5),(4.5,CW)):
        o.append(box("add",a,b,HY-2.1,-(RB+2.6),0,Z0+.1)); o.append(cyl("add",HY,0,2.1,a,b))
    o.append(cyl("cut",0,0,RB,-CW-.1,CW+.1)); o.append(cyl("cut",HY,0,2.4,-4.5,4.5)); o.append(cyl("cut",HY,0,PIN/2+.05,-CW-.1,CW+.1))
    o.append(box("cut",-6.4,6.4,LY1-1.0,LY1+.1,3.5,Z0))                                  # latch pocket
    return o
def strap():
    a0=LY1+.1; a1=a0+LATCH["t"]; w=LATCH["w"]/2
    return [cyl("add",0,0,RO,-CW,CW), box("cut",-CW-.1,CW+.1,-RO-1,RO+1,-.3,RO+1),
      box("add",-4.2,4.2,HY,-RB,-2.1,-.3), cyl("add",HY,0,2.1,-4.2,4.2),
      box("add",-w,w,0,a1,-RO,-4.2),                                                      # bridge to the latch arm
      box("add",-w,w,a0,a1,-4.3,5.0),                                                     # flexible arm
      prism("add",[(a0+.1,3.6),(a0-.8,3.6),(a0-.8,4.0),(a0,5.0),(a0+.1,5.0)],-w,w),       # hook with lead-in
      box("add",-4,4,a1-.1,a1+4.5,3.5,5.0),                                               # thumb tab
      cyl("cut",0,0,RB,-CW-.1,CW+.1), cyl("cut",HY,0,PIN/2+.05,-CW-.1,CW+.1)]
def lid():
    o=[box("add",-LX,LX,-LY,LY,ZT,ZT+WALL,3.0)]
    for s in (1,-1):
        y=sorted((s*6.2,s*8.2)); o.append(box("add",IX-1.2,IX-.2,y[0],y[1],ZT-2.2,ZT+.1)); o.append(box("add",IX-1.2,LX-.3,y[0],y[1],ZT-2.2,ZT-1.2))
        a=IY-.2; t=SNAP["t"]; y=sorted((s*(a-t),s*a)); o.append(box("add",-14,-8,y[0],y[1],ZT-8.0,ZT+.1))
        c=ZT-SNAP["L"]; o.append(prism("add",[(s*(a-.1),c),(s*(a+.8),c),(s*(a+.8),c-.4),(s*a,c-1.4),(s*(a-.1),c-1.4)],-14,-8))
    return o
def clip_a():
    "Clip A for comparison: tray with a push-on C-clip"
    o=tray(); o.append(box("add",-CW,CW,-3.6,3.6,RB+.3,Z0+.1)); o.append(cyl("add",0,0,RO,-CW,CW))
    o.append(box("cut",-CW-.1,CW+.1,3.6,LY+1,Z0-3,Z0)); o.append(box("cut",-CW-.1,CW+.1,-LY-1,-3.6,Z0-3,Z0))
    o.append(cyl("add",0,0,RO-.4,-CW,CW)); o.append(cyl("cut",0,0,RB,-CW-.1,CW+.1))
    o.append(prism("cut",[(0,0),(20.8,-12),(-20.8,-12)],-CW-.1,CW+.1)); return o
def pad(s):
    b=box("cut",-CW-.1,CW+.1,-RB-1,RB+1,-RB-1,.05) if s>0 else box("cut",-CW-.1,CW+.1,-RB-1,RB+1,-.35,RB+1)
    return [cyl("add",0,0,RB,-CW,CW),cyl("cut",0,0,SHAFT_R,-CW-.1,CW+.1),b]
PARTS = {"Base":base(),"Lid":lid(),"Strap":strap(),"Pad_top":pad(1),"Pad_bottom":pad(-1),
  "Hinge_pin":[cyl("add",HY,0,PIN/2,-CW,CW)],
  "Battery":[box("add",-16.6,16.4,-6.25,6.25,FL+.05,FL+.05+BATTERY[2])],
  "Board":[box("add",IX-.2-BOARD[0],IX-.2,-8.9,8.9,ZB,ZB+1.2,1.0),box("add",IX-7,IX+.9,-4.5,4.5,ZB+1.1,ZB+4.4)]}
EXTRA = {"Clip_A_option":clip_a()}
