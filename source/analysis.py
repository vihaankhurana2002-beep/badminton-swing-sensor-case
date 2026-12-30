"""Weights, snap-fit and clip checks, parts list and build plan -> Engineering_workbook.xlsx (live formulas)."""
import json,sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"CAD/RacketSensorCase")); import design as D
from openpyxl import Workbook; from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
ROOT=Path(__file__).resolve().parent.parent; V=json.load(open(Path(__file__).parent/"volumes.json"))
wb=Workbook(); th=Side(style="thin",color="B8C4CF"); BD=Border(th,th,th,th); HF=PatternFill("solid",fgColor="1F5FA8"); IN=Font(color="0000FF")
def sheet(name,title,note,widths,first=False):
    ws=wb.active if first else wb.create_sheet(); ws.title=name; ws["A1"]=title; ws["A1"].font=Font(bold=True,size=14); ws["A2"]=note
    ws.merge_cells(start_row=2,start_column=1,end_row=2,end_column=len(widths)); ws["A2"].alignment=Alignment(wrap_text=True,vertical="top"); ws.row_dimensions[2].height=66
    for j,w in enumerate(widths): ws.column_dimensions[chr(65+j)].width=w
    ws.page_setup.orientation="landscape"; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr.fitToPage=True; return ws
def head(ws,r,h):
    for j,x in enumerate(h,1): c=ws.cell(r,j,x); c.font=Font(bold=True,color="FFFFFF"); c.fill=HF; c.border=BD; c.alignment=Alignment(wrap_text=True,vertical="top")
def row(ws,r,vals,fmt=None,inputs=()):
    for j,x in enumerate(vals,1):
        c=ws.cell(r,j,x); c.border=BD; c.alignment=Alignment(wrap_text=True,vertical="top")
        if fmt and j in fmt: c.number_format=fmt[j]
        if j in inputs: c.font=IN
# ---- weight
w=sheet("Weight","Weight table","Printed volumes come from the 3D geometry. Blue numbers are inputs. Board, battery and wiring weights are estimates or catalogue values, so they need weighing. Target: under 15 g.",[30,14,16,12,52],True)
head(w,4,["Part","Volume (mm³)","Density (g/cm³)","Weight (g)","Where the number comes from"])
W=[("Base (nylon PA12)",V["Base"],1.01),("Lid (nylon PA12)",V["Lid"],1.01),("Strap (nylon PA12)",V["Strap"],1.01),("Soft pads (silicone)",(V["Pad_top"]+V["Pad_bottom"])*1.25,1.15),("Hinge pin (steel, 1.5 mm)",V["Hinge_pin"],7.85)]
for i,(n,v,d) in enumerate(W,5): row(w,i,[n,round(v,1),d,f"=B{i}*C{i}/1000","Volume from the model x typical density"+(" (pad volume before clamping)" if "pads" in n else "")],{4:"0.00"},(2,3))
row(w,10,["Board with motion sensor",None,None,3.0,"ESTIMATE: Seeed publishes no weight that I found. Weigh it."],{4:"0.00"},(4,))
row(w,11,["Battery, 401230, 100 mAh",None,None,3.0,"Adafruit lists 3 g for its 100 mAh cell; EEMB lists about 2 g"],{4:"0.00"},(4,))
row(w,12,["Wire, solder, foam, glue",None,None,0.4,"ESTIMATE"],{4:"0.00"},(4,))
row(w,13,["TOTAL",None,None,"=SUM(D5:D12)",'=IF(D13<15,"PASS: under 15 g, spare "&TEXT(15-D13,"0.0")&" g","FAIL: over 15 g")'],{4:"0.00"}); [setattr(w.cell(13,j),"font",Font(bold=True)) for j in range(1,6)]
# ---- snap fits
s=sheet("Snap-fit check","Do the snaps bend without breaking?","Cantilever formula: strain = 1.5 x thickness x deflection / length². Limits for printed PA12 are my assumed design values (4% for one bend, 60% of that for repeated use). Next: get the real figure from the print supplier and test 5 prints.",[44,16,16,50])
head(s,4,["Item","Lid snap","Strap latch","Notes"]); SN,LA=D.SNAP,D.LATCH
R=[("Arm thickness t (mm)",SN["t"],LA["t"],""),("Arm width b (mm)",SN["w"],LA["w"],""),("Arm length L (mm)",SN["L"],LA["L"],"Root to catch face"),("Deflection to pass the catch (mm)",SN["d"],LA["d"],"Hook overlap with the wall"),
 ("Stiffness E (MPa)",1700,1700,"Typical printed PA12"),("Friction",.3,.3,"Assumed, nylon on nylon"),("Lead-in angle (degrees)",30,40,""),
 ("Peak strain","=1.5*B5*B8/B7^2","=1.5*C5*C8/C7^2",""),("Limit, single bend",.04,.04,"Assumed"),("Limit, repeated use","=0.6*B13","=0.6*C13","60% of the single-bend limit"),
 ("Safety factor, repeated use","=B14/B12","=C14/C12","Above 1 is a pass; both are slim, so test them"),("Force to bend the arm (N)","=B6*B5^2*B9*B12/(6*B7)","=C6*C5^2*C9*C12/(6*C7)",""),
 ("Push force to close (N)","=B16*(B10+TAN(RADIANS(B11)))/(1-B10*TAN(RADIANS(B11)))","=C16*(C10+TAN(RADIANS(C11)))/(1-C10*TAN(RADIANS(C11)))","Per snap. The lid has 2."),("Result",'=IF(B15>=1,"PASS","FAIL")','=IF(C15>=1,"PASS","FAIL")',"")]
for i,r in enumerate(R,5): row(s,i,r,{2:"0.0%" if i in(12,13,14) else "0.00",3:"0.0%" if i in(12,13,14) else "0.00"},(2,3) if not str(r[1]).startswith("=") else ())
# ---- clip hold
c=sheet("Clip check","Does the clip hold in a hard swing?","Grip = pad pressure x contact area x friction. The pad stiffness and friction values are assumptions for soft silicone on a painted shaft. The 6 N pull is a rough estimate; the table at the bottom shows how fast it grows with swing speed.",[50,16,16,50])
head(c,4,["Item","A: push-on C-clip","B: hinged strap","Notes"])
off=round((1.01*(V["Base"]*10.0+V["Lid"]*(D.ZT)+0)/1000+3*(D.FL+2.1)+3*(D.ZB+2)+1.01*V["Strap"]*-2/1000)/(1.01*(V["Base"]+V["Lid"]+V["Strap"])/1000+6),1)
Q=[("Pull to survive (N)",6,6,"Rough estimate"),("Shaft radius (mm)",D.SHAFT_R,D.SHAFT_R,"My racket: 7.0 mm shaft"),("Distance from shaft centre to centre of weight (mm)",off,off,"Approximate, from the part positions"),("Clip width (mm)",D.CLIP_W,D.CLIP_W,""),
 ("Pad thickness before clamping (mm)",D.PAD_FREE,D.PAD_FREE,""),("Pad squash (mm)",D.PAD_FREE-D.PAD_COMP,D.PAD_FREE-D.PAD_COMP,""),("Pad stiffness (MPa)",1.7,1.7,"Assumed, about Shore 40A"),
 ("Pad wrap (degrees)",150,345,"A: only the two springy arms press hard"),("Clip arm stiffness (N/mm)","=3*1700*(B8*1.6^3/12)/6.7^3",None,"A only: 1.6 mm arm, 6.7 mm long, PA12"),
 ("Total squeeze on the shaft (N)","=3*B10/(1/B13+B9/(B11*B8*B6*RADIANS(B12/2)))","=C11*C10/C9*C8*C6*RADIANS(C12)","A: two arms plus the reaction at the top"),
 ("Friction, dry",.5,.5,"Assumed"),("Friction, sweaty",.3,.3,"Assumed"),
 ("Slide resistance, dry (N)","=B14*B15","=C14*C15",""),("Slide resistance, sweaty (N)","=B14*B16","=C14*C16",""),("Slide safety factor, sweaty","=B18/B5","=C18/C5",""),
 ("Twist to survive (N·mm)","=B5*B7","=C5*C7","Worst case: the whole pull acts sideways"),("Twist resistance, dry (N·mm)","=B17*B6","=C17*C6",""),("Twist resistance, sweaty (N·mm)","=B18*B6","=C18*C6",""),
 ("Twist safety factor, sweaty","=B22/B20","=C22/C20","Twist is the hard case, not sliding"),("Result",'=IF(MIN(B19,B23)>=1.5,"PASS",IF(MIN(B19,B23)>=1,"MARGINAL","FAIL"))','=IF(MIN(C19,C23)>=1.5,"PASS",IF(MIN(C19,C23)>=1,"MARGINAL","FAIL"))',"PASS needs a factor of 1.5 or more"),
 ("Load on the latch (N)",None,"=C11*C10/C9*C6*C8+C5","Squeeze on one side plus the full pull"),("Bending stress at the latch arm (MPa)",None,"=C25*0.95/(12*1.2^2/6)","Well below about 48 MPa for PA12")]
for i,r in enumerate(Q,5): row(c,i,r,{2:"0.00",3:"0.00"},(2,3) if not str(r[2]).startswith("=") else ())
head(c,33,["Swing speed at the wrist (rad/s)","Sideways g","Pull on the case (N)","Clip B, sweaty: slide / twist safety factor"])
for i,q in enumerate((20,30,44,50,60),34): row(c,i,[q,f"=A{i}^2*0.25/9.81",f"=Weight!D13/1000*A{i}^2*0.25",f'=TEXT(C18/C{i},"0.0")&" / "&TEXT(C22/(C{i}*C7),"0.0")'],{2:"0",3:"0.0"},(1,))
c["A40"]="Case centre taken as 0.25 m from the turning point (assumed). Impacts add short shocks that this does not cover."; c["A32"]="How the pull grows with swing speed"; c["A32"].font=Font(bold=True)
# ---- comparison
k=sheet("Clip choice","Two clip designs compared","Clip B is chosen because it holds against twisting with sweaty hands and Clip A does not.",[34,38,38])
head(k,4,["","A: push-on C-clip","B: hinged strap with latch"])
for i,r in enumerate([("Printed parts","1 (part of the base)","2 plus a steel pin"),("Slide safety factor, sweaty","='Clip check'!B19","='Clip check'!C19"),("Twist safety factor, sweaty","='Clip check'!B23","='Clip check'!C23"),("Fitting it","Push on; the arms spread over the shaft each time","Close and click; no force on the shaft"),("If the shaft is a different size","Needs a new print","A thicker or thinner pad covers small changes"),("Weak point","Arms can crack, and grip fades as they relax","Latch arm; more parts to assemble"),("Decision","Rejected","CHOSEN: only one that passes the twist check")],5): row(k,i,r,{2:"0.00",3:"0.00"})
# ---- parts list
p=sheet("Parts list","Costed parts list","Prices are in Singapore dollars and are ESTIMATES, except that the board is based on The Pi Hut's £15.30 at an assumed S$1.72 to £1. Blue cells are to be replaced with real quotes. Shipping is not included.",[8,34,10,15,15,16,44])
head(p,4,["Item","Part","Per unit","Price each (S$)","Per unit (S$)","5 units + spares (S$)","Specification / source"])
B=[("Lid",1,4,"PA12, MJF or SLS print"),("Seeed XIAO nRF52840 Sense",1,"=ROUND(15.3*1.72,2)","Board with motion sensor and battery charger built in"),("LiPo battery 401230, 100 mAh, protected",1,8,"Maximum 4.2 x 12.5 x 33 mm, with protection circuit"),("Base",1,12,"PA12, MJF or SLS print"),("Silicone pad, upper",1,.4,"1 mm sheet, Shore 40A, 18 x 12 mm"),("Hinge pin",1,.5,"1.5 mm steel rod, 18 mm long"),("Silicone pad, lower",1,.4,"1 mm sheet, Shore 40A, 18 x 12 mm"),("Strap",1,5,"PA12, MJF or SLS print"),("Foam tape, wire, glue",1,1.5,"0.5 mm foam under the board; silicone adhesive for pads")]
for i,(n,q,pr,sp) in enumerate(B,5): row(p,i,[i-4,n,q,pr,f"=C{i}*D{i}",f"=E{i}*{6 if n in('Lid','Base','Strap') else 5}",sp],{4:"0.00",5:"0.00",6:"0.00"},(4,))
row(p,14,["","TOTAL","","","=SUM(E5:E13)","=SUM(F5:F13)","One spare set of printed parts is included in the 5-unit column"],{5:"0.00",6:"0.00"}); [setattr(p.cell(14,j),"font",Font(bold=True)) for j in range(1,8)]
# ---- build plan
b=sheet("5-unit build plan","Build plan for 5 units","Units are built in order, so each one can correct the next. Do not drop or swing a unit with a battery until the dummy-weight tests pass. Never keep using a swollen or dented battery.",[10,16,48,52,24])
head(b,4,["Unit","Job","What to do","Pass if","Result (fill in)"])
for i,r in enumerate([("1","Fit","Print, measure, assemble with the real board and battery. Plug in USB-C. Clip on the racket.","Lid and latch click by hand; USB plug seats fully; bore and slots within drawing tolerance; total under 15 g"),("2","Drop","Fit a dummy weight instead of the battery. Drop 1 m onto a hard floor, once on each of 6 faces.","Lid stays shut, no cracks, latch still clicks"),("3","Swing: bench first","Dummy weight. Hang 1.2 kg (12 N) along the shaft for 1 min, then apply 110 N·mm of twist, dry and wet. Then open and close the latch 200 times.","No slip or turn beyond 0.5 mm; latch not cracked"),("4","Swing: on court","Only after unit 3 passes. Mark the shaft with tape. 50 swings, building up from soft to hard, nobody in front.","Tape mark has not moved more than 0.5 mm; no rattle; racket still feels normal"),("5","Spare","Build last, with every fix included. Keep for the demo and photos.","Same checks as unit 1")],5): row(b,i,r+("",))
b["A11"]="Order of work"; b["A11"].font=Font(bold=True)
for i,x in enumerate(["1. Check the 7.0 mm shaft with calipers where the clip sits.","2. Print a test ring and one snap to check the fit (cheap, before printing 5).","3. Print unit 1, run the fit check, correct the model.","4. Print units 2 to 5 plus one spare set.","5. Drop test, bench tests, then court test.","6. Write down each result here, including failures."],12): b.cell(i,1,x)
wb.save(ROOT/"Engineering_workbook.xlsx")
