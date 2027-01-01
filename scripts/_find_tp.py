import pcbnew,math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
# obstacles copper F.Cu tracks/pads/vias non-GND; ignore J1 footprint pads? include all except none
pads=[];segs=[];vias=[]
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetname()=='GND': continue
  bb=p.GetBoundingBox(); pads.append((mm(bb.GetX()),mm(bb.GetY()),mm(bb.GetX()+bb.GetWidth()),mm(bb.GetY()+bb.GetHeight())))
for t in b.GetTracks():
 if t.GetNetname()=='GND': continue
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); vias.append((mm(q.x),mm(q.y),0.25))
 elif t.GetLayer()==pcbnew.F_Cu:
  s=t.GetStart();e=t.GetEnd(); segs.append((mm(s.x),mm(s.y),mm(e.x),mm(e.y),mm(t.GetWidth())/2))
def sd(px,py,x1,y1,x2,y2):
 dx=x2-x1;dy=y2-y1;L=dx*dx+dy*dy
 if L==0:return math.hypot(px-x1,py-y1)
 t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L));return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def rd(px,py,x0,y0,x1,y1):
 return math.hypot(max(x0-px,0,px-x1),max(y0-py,0,py-y1))
cys=[]
for fp in b.GetFootprints():
 if fp.GetReference() in ('TP30','TP31','TP10'): continue
 cy=fp.GetCourtyard(pcbnew.F_CrtYd); bb=cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox()
 cys.append((mm(bb.GetX())-0.2,mm(bb.GetY())-0.2,mm(bb.GetX()+bb.GetWidth())+0.2,mm(bb.GetY()+bb.GetHeight())+0.2))
def ok(x,y):
 for x0,y0,x1,y1 in cys:
  if x0-1.05<x<x1+1.05 and y0-1.05<y<y1+1.05: return False
 if not(2<x<78 and 2<y<78): return False
 r=0.7
 for x0,y0,x1,y1 in pads:
  if x0-r<=x<=x1+r and y0-r<=y<=y1+r and rd(x,y,x0,y0,x1,y1)<r: return False
 for x1,y1,x2,y2,tr in segs:
  if min(x1,x2)-1<=x<=max(x1,x2)+1 and min(y1,y2)-1<=y<=max(y1,y2)+1 and sd(x,y,x1,y1,x2,y2)<tr+r: return False
 for vx,vy,vr in vias:
  if abs(x-vx)<1.2 and abs(y-vy)<1.2 and math.hypot(x-vx,y-vy)<vr+r: return False
 return True
cands=[]
for gy in range(4,156):
 for gx in range(4,156):
  x,y=gx*0.5,gy*0.5
  if ok(x,y): cands.append((x,y))
print('count',len(cands))
# cluster/select spaced candidates
sel=[]
for x,y in cands:
 if all(math.hypot(x-a,y-b)>2.0 for a,b in sel): sel.append((x,y))
print(sel[:40])
