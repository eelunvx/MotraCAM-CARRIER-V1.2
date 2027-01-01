import pcbnew,subprocess,json,collections,re,os
W='/work'; bp=W+'/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
base=W+'/audit/_before_stage20.kicad_pcb'
agg=pcbnew.LoadBoard(W+'/audit/_stage20_aggr.kicad_pcb')
def run_drc():
 out=W+'/audit/_hyb_drc.json'
 subprocess.run(['kicad-cli','pcb','drc','--format','json','--output',out,bp],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 return json.load(open(out))
d0=json.load(open(W+'/audit/_b20_drc.json'))
un0=collections.Counter()
for u in d0['unconnected_items']:
 s=' '.join(it.get('description','') for it in u['items'])
 for m in re.findall(r'\[([^\]]+)\]',s): un0[m]+=1; break
def gettracks(board):
 d=collections.defaultdict(list)
 for t in board.GetTracks(): d[t.GetNetname()].append(t)
 return d
old=gettracks(pcbnew.LoadBoard(base)); new=gettracks(agg)
def setnet(b,net,tracks):
 for t in list(b.GetTracks()):
  if t.GetNetname()==net: b.Remove(t)
 nid=-1
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==net: nid=p.GetNetCode(); break
  if nid>=0: break
 for t in tracks:
  if isinstance(t,pcbnew.PCB_VIA):
   v=pcbnew.PCB_VIA(b);v.SetPosition(t.GetPosition());v.SetWidth(t.GetWidth(pcbnew.F_Cu));v.SetDrill(t.GetDrillValue());v.SetLayerPair(t.TopLayer(),t.BottomLayer());v.SetNetCode(nid);b.Add(v)
  else:
   tr=pcbnew.PCB_TRACK(b);tr.SetStart(t.GetStart());tr.SetEnd(t.GetEnd());tr.SetWidth(t.GetWidth());tr.SetLayer(t.GetLayer());tr.SetNetCode(nid);b.Add(tr)
PROT=('USB_','CSI_','CAM_RX_','CAM_TX_')
def isprot(n): return n.startswith(PROT)
b=pcbnew.LoadBoard(base); b.Save(bp)
targets=['NRST_MCU','I2C_SCL_CM0','EN_DBG','FSIN_SENSOR','SHUTTER_SENSOR','CM0_nRPIBOOT','SWDIO','COMP_BUCK','ILM_5V']
accepted=[]; dropped=set()
for net in targets:
 oldn=old.get(net,[]); newn=new.get(net,[])
 if not newn: continue
 cur=pcbnew.LoadBoard(bp); setnet(cur,net,newn); cur.Save(bp)
 d=run_drc(); viols=[v for v in d['violations'] if v['type']!='copper_edge_clearance']
 conf=set()
 for v in viols:
  nets=set()
  for itm in v['items']:
   for m in re.findall(r'\[([^\]]+)\]',itm.get('description','')): nets.add(m)
  if net in nets:
   for m in nets:
    if m!=net and not isprot(m): conf.add(m)
 # cost = unconn items lost if drop conf; only accept if target gain >= cost? Gain approximate oldun-un newun (we can't know new un without parse); use gain old un0[net]
 gain=un0.get(net,0)
 cost=sum(un0.get(c,0) for c in conf if c not in dropped)
 print(net,'viol',len(viols),'conf',sorted(conf),'gain',gain,'cost',cost)
 if not viols:
  accepted.append(net)
 elif gain>cost:
  cur=pcbnew.LoadBoard(bp)
  for c in conf:
   for t in list(cur.GetTracks()):
    if t.GetNetname()==c: cur.Remove(t)
   dropped.add(c)
  cur.Save(bp); accepted.append(net); print('  accept dropping',sorted(conf))
 else:
  setnet(cur,net,oldn); cur.Save(bp); print('  revert')
print('ACCEPTED',accepted,'DROPPED',sorted(dropped))
