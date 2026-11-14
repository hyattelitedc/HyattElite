import math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
OUT="/home/user/HyattElite/cad/hyatt_elite_clinic_plan"
doc=ezdxf.new("R2010",setup=True); doc.units=ezdxf.units.MM
msp=doc.modelspace()
for n,c in [("A-WALL",7),("A-DOOR",3),("A-GLAZ",4),("A-FURN",8),("A-EQPM",1),("A-ANNO",2),("A-DIMS",5),("A-TTLB",7),("A-AREA",6)]:
    doc.layers.add(n,color=c)
ds=doc.dimstyles.get("EZDXF"); ds.dxf.dimtxt=180; ds.dxf.dimasz=150; ds.dxf.dimexo=100; ds.dxf.dimexe=100; ds.dxf.dimgap=60; ds.dxf.dimdec=0; ds.dxf.dimlfac=1
W,H=15000,10000; TE,TI=250,120
walls=[ # (orient, const, start, end, thickness)
 ('h',0,0,W,TE),('h',H,0,W,TE),('v',0,0,H,TE),('v',W,0,H,TE),
 ('v',5000,0,4000,TI),('v',5000,5600,H,TI),('h',6000,0,5000,TI),('v',3000,6000,H,TI),('h',8200,3000,5000,TI),
 ('h',4000,5000,W,TI),('h',5600,5000,W,TI),('v',8500,5600,H,TI),('v',12000,5600,H,TI),('v',8000,0,4000,TI),('v',10500,0,4000,TI)]
openings=[]  # (orient,const,a,b)
def door(o,c,a,w,swing,hinge_end=False):
    openings.append((o,c,a,a+w))
    hx=a+w if hinge_end else a; tip=a if hinge_end else a+w
    if o=='h':
        hp=(hx,c); leaf=(hx,c+swing*w)
        msp.add_line(hp,leaf,dxfattribs={'layer':'A-DOOR'})
        ang_leaf=90 if swing>0 else 270; ang_tip=0 if tip>hx else 180
    else:
        hp=(c,hx); leaf=(c+swing*w,hx)
        msp.add_line(hp,leaf,dxfattribs={'layer':'A-DOOR'})
        ang_leaf=0 if swing>0 else 180; ang_tip=90 if tip>hx else 270
    s,e=sorted([ang_leaf,ang_tip])
    if e-s>180: s,e=e,s
    msp.add_arc(hp,w,s,e,dxfattribs={'layer':'A-DOOR'})
def window(o,c,a,b):
    openings.append((o,c,a,b))
    for d in (-TE/2,0,TE/2):
        p=((a,c+d),(b,c+d)) if o=='h' else ((c+d,a),(c+d,b))
        msp.add_line(*p,dxfattribs={'layer':'A-GLAZ'})
# doors
door('h',0,1500,1200,+1)                       # main entrance
door('h',6000,1000,900,+1); door('h',6000,3600,800,+1)
door('v',3000,8800,800,-1)
for a in (5400,8900,12400): door('h',5600,a,900,+1)
door('h',4000,7000,900,-1); door('h',4000,9300,1000,-1); door('h',4000,10900,900,-1)
# windows
for a,b in [(800,2200),(5900,7600),(9400,11100),(12800,14200)]: window('h',H,a,b)
for a,b in [(3200,4600),(5800,7200),(12000,14000)]: window('h',0,a,b)
window('v',0,1500,4500); window('v',W,1000,3000); window('v',W,7000,9000)
# walls with openings cut
for o,c,s,e,t in walls:
    cuts=sorted((a,b) for oo,cc,a,b in openings if oo==o and cc==c and a<e and b>s)
    ext=t/2 if t==TE else TI/2
    segs=[];cur=s-ext
    for a,b in cuts: segs.append((cur,a)); cur=b
    segs.append((cur,e+ext))
    for a,b in segs:
        if b-a<=1: continue
        pts=[(a,c-t/2),(b,c-t/2),(b,c+t/2),(a,c+t/2)] if o=='h' else [(c-t/2,a),(c+t/2,a),(c+t/2,b),(c-t/2,b)]
        msp.add_lwpolyline(pts,close=True,dxfattribs={'layer':'A-WALL'})
        h=msp.add_hatch(color=7,dxfattribs={'layer':'A-WALL'}); h.set_pattern_fill("ANSI31",scale=12); h.paths.add_polyline_path(pts)
# blocks
def rect(x,y,w,h,layer='A-FURN'): msp.add_lwpolyline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],close=True,dxfattribs={'layer':layer})
ch=doc.blocks.new("DENTAL_CHAIR")
ch.add_lwpolyline([(-300,-950),(300,-950),(330,600),(250,950),(-250,950),(-330,600)],close=True,dxfattribs={'layer':'A-EQPM'})
ch.add_circle((0,780),130,dxfattribs={'layer':'A-EQPM'})
ch.add_lwpolyline([(-380,-200),(-330,-200),(-330,350),(-380,350)],close=True,dxfattribs={'layer':'A-EQPM'})
ch.add_lwpolyline([(330,-200),(380,-200),(380,350),(330,350)],close=True,dxfattribs={'layer':'A-EQPM'})
ch.add_line((420,100),(900,100),dxfattribs={'layer':'A-EQPM'}); ch.add_lwpolyline([(900,-150),(1300,-150),(1300,350),(900,350)],close=True,dxfattribs={'layer':'A-EQPM'})
ch.add_circle((-550,950),220,dxfattribs={'layer':'A-EQPM'}); ch.add_circle((550,1050),220,dxfattribs={'layer':'A-EQPM'})
ch.add_line((0,950),(0,1500),dxfattribs={'layer':'A-EQPM'}); ch.add_circle((0,1500),180,dxfattribs={'layer':'A-EQPM'})
def label(x,y,name,area=None):
    msp.add_text(name,height=190,dxfattribs={'layer':'A-ANNO','style':'OpenSans'}).set_placement((x,y),align=TA.MIDDLE_CENTER)
    if area: msp.add_text(f"{area:.1f} m²",height=150,dxfattribs={'layer':'A-AREA'}).set_placement((x,y-260),align=TA.MIDDLE_CENTER)
def operatory(x0,y0,x1,y1,top_far=True,n=1):
    cx=(x0+x1)/2
    if top_far:
        rect(x0+TI/2,y1-TE/2-600,x1-x0-TI,600,'A-FURN'); msp.add_circle((x1-700,y1-TE/2-300),180,dxfattribs={'layer':'A-FURN'})
        msp.add_blockref("DENTAL_CHAIR",(cx,y0+2400),dxfattribs={'rotation':180,'layer':'A-EQPM'}); ly=y0+650
    else:
        rect(x0+TI/2,y0+TE/2,x1-x0-TI,600,'A-FURN'); msp.add_circle((x1-700,y0+TE/2+300),180,dxfattribs={'layer':'A-FURN'})
        msp.add_blockref("DENTAL_CHAIR",(cx,y1-2300),dxfattribs={'layer':'A-EQPM'}); ly=1700
    label(cx+(250 if x1-x0<3200 else 450) if top_far else 11450,ly,f"OPERATORY {n}",(x1-x0)*(y1-y0)/1e6)
operatory(5000,5600,8500,H,True,1); operatory(8500,5600,12000,H,True,2); operatory(12000,5600,W,H,True,3); operatory(10500,0,W,4000,False,4)
# reception / waiting
msp.add_lwpolyline([(3200,2600),(4700,2600),(4700,4600),(4100,4600),(4100,3200),(3200,3200)],close=True,dxfattribs={'layer':'A-FURN'})
msp.add_circle((4400,3400),220,dxfattribs={'layer':'A-FURN'})
for i in range(5): rect(300,800+i*650+1200,550,550)
for i in range(4): rect(1300+i*650,5250,550,550)
msp.add_circle((1800,3600),450,dxfattribs={'layer':'A-FURN'})
label(2300,1300,"RECEPTION & WAITING",5*6); msp.add_text("ENTRANCE",height=180,dxfattribs={'layer':'A-ANNO'}).set_placement((2100,-380),align=TA.MIDDLE_CENTER)
msp.add_text("RECEPTION",height=140,dxfattribs={'layer':'A-ANNO'}).set_placement((3900,2900),align=TA.MIDDLE_CENTER)
# office
rect(600,8600,1600,800); msp.add_circle((1400,8150),250,dxfattribs={'layer':'A-FURN'}); rect(150,6700,450,1500)
label(1700,7500,"DOCTOR OFFICE",3*4)
# WC
rect(4300,7300,600,400,'A-EQPM'); msp.add_ellipse((4100,7500),(-380,0),ratio=0.6,dxfattribs={'layer':'A-EQPM'})
rect(3100,7550,500,550,'A-EQPM'); msp.add_circle((3350,7800),170,dxfattribs={'layer':'A-EQPM'})
label(4600,6450,"WC",2*2.2)
# store
for i in range(3): rect(4450,8400+i*500,450,450)
label(3800,9100,"STORE",2*1.8)
# sterilization
rect(5060,TE/2,600,3800-TE/2,'A-FURN'); rect(5060+600,TE/2,2280,600,'A-FURN')
msp.add_circle((5360,2600),180,dxfattribs={'layer':'A-EQPM'}); rect(6400,250,700,500,'A-EQPM')
msp.add_text("AUTOCLAVE",height=110,dxfattribs={'layer':'A-ANNO'}).set_placement((6750,950),align=TA.MIDDLE_CENTER)
label(6800,2400,"STERILIZATION",3*4)
# xray
rect(8600,800,1300,1300,'A-EQPM'); msp.add_circle((9250,1450),300,dxfattribs={'layer':'A-EQPM'})
msp.add_text("OPG / CBCT",height=120,dxfattribs={'layer':'A-ANNO'}).set_placement((9250,600),align=TA.MIDDLE_CENTER)
label(9250,2900,"X-RAY",2.5*4); msp.add_text("(Pb-lined walls)",height=110,dxfattribs={'layer':'A-ANNO'}).set_placement((9250,2350),align=TA.MIDDLE_CENTER)
label(10000,4800,"CORRIDOR",10*1.6)
# dimensions
def dim(p1,p2,base,angle=0):
    msp.add_linear_dim(base=base,p1=p1,p2=p2,angle=angle,dimstyle="EZDXF",dxfattribs={'layer':'A-DIMS'}).render()
dim((0,0),(W,0),(0,-1800)); dim((0,0),(0,H),(-1500,0),90)
xs=[0,5000,8500,12000,W]
for a,b in zip(xs,xs[1:]): dim((a,H),(b,H),(0,H+800))
xs=[0,5000,8000,10500,W]
for a,b in zip(xs,xs[1:]): dim((a,0),(b,0),(0,-950))
ys=[0,4000,5600,H]
for a,b in zip(ys,ys[1:]): dim((W,a),(W,b),(W+800,0),90)
ys=[0,6000,H]
for a,b in zip(ys,ys[1:]): dim((0,a),(0,b),(-800,0),90)
# frame + title block
fx0,fy0,fx1,fy1=-2600,-4600,W+2400,H+2000
msp.add_lwpolyline([(fx0,fy0),(fx1,fy0),(fx1,fy1),(fx0,fy1)],close=True,dxfattribs={'layer':'A-TTLB','const_width':40})
tx=fx1-8000; ty=fy0
msp.add_lwpolyline([(tx,ty),(fx1,ty),(fx1,ty+2200),(tx,ty+2200)],close=True,dxfattribs={'layer':'A-TTLB'})
for yy in (ty+1400,ty+700): msp.add_line((tx,yy),(fx1,yy),dxfattribs={'layer':'A-TTLB'})
msp.add_line((tx+4000,ty),(tx+4000,ty+1400),dxfattribs={'layer':'A-TTLB'})
T=lambda s,x,y,h: msp.add_text(s,height=h,dxfattribs={'layer':'A-TTLB'}).set_placement((x,y),align=TA.MIDDLE_LEFT)
T("HYATT ELITE DENTAL CLINIC - GROUND FLOOR PLAN",tx+200,ty+1800,200)
T("SCALE 1:100   UNITS: mm",tx+200,ty+1050,180); T("GROSS AREA: 150 m²",tx+4200,ty+1050,180)
T("DWG No. HE-A-101  REV 0",tx+200,ty+350,180); T("DATE: 2026-11-14",tx+4200,ty+350,180)
# north arrow
nx,ny=fx0+1200,fy0+1300
msp.add_circle((nx,ny),500,dxfattribs={'layer':'A-ANNO'})
msp.add_solid([(nx,ny+600),(nx-200,ny-300),(nx+200,ny-300)],dxfattribs={'layer':'A-ANNO'})
msp.add_text("N",height=250,dxfattribs={'layer':'A-ANNO'}).set_placement((nx,ny+850),align=TA.MIDDLE_CENTER)
doc.saveas(OUT+".dxf")
# render
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
fig=plt.figure(figsize=(16.5,11.7)); ax=fig.add_axes([0,0,1,1])
cfg=Configuration(background_policy=BackgroundPolicy.WHITE,color_policy=ColorPolicy.BLACK)
Frontend(RenderContext(doc),MatplotlibBackend(ax),config=cfg).draw_layout(msp,finalize=True)
fig.savefig(OUT+".png",dpi=150); fig.savefig(OUT+".pdf")
print("ok")
