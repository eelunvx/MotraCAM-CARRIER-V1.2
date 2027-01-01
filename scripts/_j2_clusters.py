import pcbnew, collections, math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
mm=pcbnew.ToMM
class UF:
 def __init__(self): self.p={}
 def find(self,a):
  self.p.setdefault(a,a)
  while self.p[a]!=a:
   self.p[a]=self.p[self.p[a]]; a=self.p[a]
  return a
 def union(self,a,b):
  ra,rb=self.find(a),self.find(b)
  if ra!=rb: self.p[rb]=ra
def key(x,y): return (round(x,2),round(y,2))
for name in ['USB_DP','USB_DN','USB_CC1','USB_CC2','CHASSIS_GND','USB_VBUS','GND']:
 print('\n###',name)
 nc=b.FindNet(name).GetNetCode()
 uf=UF(); items=[]
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetCode()!=nc: continue
   pos=p.GetPosition(); k=('P',fp.GetReference(),p.GetNumber()); kk=('XY',*key(mm(pos.x),mm(pos.y))); uf.union(k,kk); items.append((k,pos.x,pos.y,'pad',fp.GetReference()+'.'+p.GetNumber()))
 for t in b.GetTracks():
  if t.GetNetCode()!=nc: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); k=('T',t.m_Uuid.AsString()); uf.union(k,('XY',*key(mm(p.x),mm(p.y)))); items.append((k,p.x,p.y,'via',''))
  else:
   s=t.GetStart(); e=t.GetEnd(); k=('T',t.m_Uuid.AsString()); uf.union(k,('XY',*key(mm(s.x),mm(s.y)))); uf.union(k,('XY',*key(mm(e.x),mm(e.y))));
   items.append((k,s.x,s.y,'seg-'+str(t.GetLayer()),'%.2f,%.2f->%.2f,%.2f'%(mm(s.x),mm(s.y),mm(e.x),mm(e.y))))
 comps=collections.defaultdict(list)
 for it in items: comps[uf.find(it[0])].append(it)
 print(' components',len(comps))
 for cid,its in sorted(comps.items(),key=lambda kv:-len(kv[1])):
  pads=[it[4] for it in its if it[3]=='pad']
  xs=[mm(it[1]) for it in its]; ys=[mm(it[2]) for it in its]
  if len(its)>5 or pads:
   print('  comp n=%d pads=%s bbox=(%.2f,%.2f)-(%.2f,%.2f)'%(len(its),pads,min(xs),min(ys),max(xs),max(ys)))
