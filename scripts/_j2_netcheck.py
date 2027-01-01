import pcbnew, collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
def comps(netname):
 nc=b.FindNet(netname).GetNetCode()
 # build graph nodes quantized 0.01 between pads/tracks/vias
 parent={}
 def find(a):
  parent.setdefault(a,a)
  while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
  return a
 def union(a,b):
  ra,rb=find(a),find(b)
  if ra!=rb: parent[rb]=ra
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetCode()!=nc: continue
   pos=p.GetPosition(); union(('p',fp.GetReference(),p.GetNumber()),('xy',round(mm(pos.x),2),round(mm(pos.y),2)))
 for t in b.GetTracks():
  if t.GetNetCode()!=nc: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); union(('t',t.m_Uuid.AsString()),('xy',round(mm(p.x),2),round(mm(p.y),2)))
  else:
   s=t.GetStart(); e=t.GetEnd(); union(('t',t.m_Uuid.AsString()),('xy',round(mm(s.x),2),round(mm(s.y),2))); union(('t',t.m_Uuid.AsString()),('xy',round(mm(e.x),2),round(mm(e.y),2)))
 return parent,find
def test(netname, cond):
 parent,find=comps(netname); nc=b.FindNet(netname).GetNetCode()
 # tags removable
 rem=set()
 for t in b.GetTracks():
  if t.GetNetCode()!=nc: continue
  if cond(t): rem.add(t.m_Uuid.AsString())
 # build modified
 items=[]
 for t in b.GetTracks():
  if t.GetNetCode()!=nc or t.m_Uuid.AsString() in rem: continue
  if isinstance(t,pcbnew.PCB_VIA):
   p=t.GetPosition(); k=('x',round(mm(p.x),2),round(mm(p.y),2))
   items.append([k,k])
  else:
   s=t.GetStart(); e=t.GetEnd(); items.append([('x',round(mm(s.x),2),round(mm(s.y),2)),('x',round(mm(e.x),2),round(mm(e.y),2))])
 pads=[]
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetCode()!=nc: continue
   pos=p.GetPosition(); pads.append((fp.GetReference()+'.'+p.GetNumber(),('x',round(mm(pos.x),2),round(mm(pos.y),2))))
 par={}
 def f(a):
  par.setdefault(a,a)
  while par[a]!=a: par[a]=par[par[a]]; a=par[a]
  return a
 def u(a,b):
  ra,rb=f(a),f(b)
  if ra!=rb: par[rb]=ra
 for a,c in items: u(a,c)
 groups=collections.defaultdict(list)
 for name,k in pads: groups[f(k)].append(name)
 print('  rem',len(rem),'pad groups',len(groups),dict((k,[x[:12] for x in v[:4]]) for k,v in groups.items()))
for net,cond in [
 ('LED_A',lambda t: not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==pcbnew.F_Cu and mm(t.GetStart().y)>70.9 and mm(t.GetStart().x)>27.6 and mm(t.GetEnd().x)>27.6 and mm(t.GetEnd().y)>70.9),
 ('SHUTTER_SENSOR',lambda t: not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==pcbnew.F_Cu and mm(t.GetStart().x)>42.0 and mm(t.GetEnd().x)>42.0 and min(mm(t.GetStart().y),mm(t.GetEnd().y))>70),
 ('ILM_5V',lambda t: False),
]:
 print(net); test(net,cond)
# dump ILM_5V tracks all F and vias
print('ILM full')
nc=b.FindNet('ILM_5V').GetNetCode()
for fp in b.GetFootprints():
 for p in fp.Pads():
  if p.GetNetCode()==nc:
   pos=p.GetPosition(); print(' pad',fp.GetReference(),p.GetNumber(),round(mm(pos.x),2),round(mm(pos.y),2))
for t in b.GetTracks():
 if t.GetNetCode()!=nc: continue
 if isinstance(t,pcbnew.PCB_VIA):
  p=t.GetPosition(); print(' V',round(mm(p.x),2),round(mm(p.y),2),round(mm(t.GetWidth()),2))
 elif t.GetLayer()==pcbnew.F_Cu:
  s=t.GetStart();e=t.GetEnd(); print(' F',round(mm(s.x),2),round(mm(s.y),2),'->',round(mm(e.x),2),round(mm(e.y),2),'w',round(mm(t.GetWidth()),2))
