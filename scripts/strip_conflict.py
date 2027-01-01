import pcbnew,os,math
mm=pcbnew.ToMM
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
ref=pcbnew.LoadBoard('/work/audit/'+os.environ['PATHBOARD'])
base=pcbnew.LoadBoard('/work/audit/_stage24_final.kicad_pcb')
def key(t):
 s=t.GetStart();e=t.GetEnd();return (t.GetLayer(),round(mm(s.x),3),round(mm(s.y),3),round(mm(e.x),3),round(mm(e.y),3))
basek={key(t) for t in base.GetTracks() if not isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()==os.environ['PATHNET']}
new=[key(t) for t in ref.GetTracks() if not isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()==os.environ['PATHNET'] and key(t) not in basek]
def ptseg(px,py,x1,y1,x2,y2):
 vx=x2-x1;vy=y2-y1;L=vx*vx+vy*vy;t=0 if L==0 else max(0,min(1,((px-x1)*vx+(py-y1)*vy)/L));return math.hypot(px-(x1+t*vx),py-(y1+t*vy))
def dseg(a,b,c,d,e,f,g,h):
 best=1e9
 for i in range(11):
  t=i/10;best=min(best,ptseg(a+(c-a)*t,b+(d-b)*t,e,f,g,h))
 return best
nets=set(os.environ['NETS'].split(','));rm=[]
for t in b.GetTracks():
 if t.GetNetname() not in nets:continue
 if isinstance(t,pcbnew.PCB_VIA):
  x,y=mm(t.GetPosition().x),mm(t.GetPosition().y); hit=False
  for l,ax,ay,bx,by in new:
   if ptseg(x,y,ax,ay,bx,by)<0.65: hit=True;break
  if hit: rm.append(t)
  continue
 s=t.GetStart();e=t.GetEnd();x1,y1,x2,y2=mm(s.x),mm(s.y),mm(e.x),mm(e.y);L=t.GetLayer()
 for l,ax,ay,bx,by in new:
  if l==L and dseg(ax,ay,bx,by,x1,y1,x2,y2)<0.50: rm.append(t);break
print('remove',len(rm),[ (t.GetNetname()) for t in rm[:3]],flush=True)
for t in rm:b.Remove(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
