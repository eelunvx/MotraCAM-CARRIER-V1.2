import pcbnew,subprocess,json,collections,re
W='/work'; bp=W+'/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
old=collections.defaultdict(list); new=collections.defaultdict(list)
for t in json.load(open(W+'/audit/_old_tracks.json')): old[t['net']].append(t)
for t in json.load(open(W+'/audit/_agg_tracks.json')): new[t['net']].append(t)
d0=json.load(open(W+'/audit/_b20_drc.json')); un0=collections.Counter()
for u in d0['unconnected_items']:
 s=' '.join(it.get('description','') for it in u['items'])
 for m in re.findall(r'\[([^\]]+)\]',s): un0[m]+=1; break
b=pcbnew.LoadBoard(W+'/audit/_before_stage20.kicad_pcb')
def nid(net):
 for fp in b.GetFootprints():
  for p in fp.Pads():
   if p.GetNetname()==net: return p.GetNetCode()
 return -1
def clear_net(net):
 for t in list(b.GetTracks()):
  if t.GetNetname()==net: b.Remove(t)
def add_net(net,lst):
 code=nid(net)
 for t in lst:
  if t['via']:
   v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(t['x'],t['y']));v.SetWidth(t['w']);v.SetDrill(t['drill']);v.SetLayerPair(t['l1'],t['l2']);v.SetNetCode(code);b.Add(v)
  else:
   tr=pcbnew.PCB_TRACK(b);tr.SetStart(pcbnew.VECTOR2I(t['x1'],t['y1']));tr.SetEnd(pcbnew.VECTOR2I(t['x2'],t['y2']));tr.SetWidth(t['w']);tr.SetLayer(t['layer']);tr.SetNetCode(code);b.Add(tr)
def save(): b.Save(bp)
def drc():
 subprocess.run(['kicad-cli','pcb','drc','--format','json','--output',W+'/audit/_hyb_drc.json',bp],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 return json.load(open(W+'/audit/_hyb_drc.json'))
PROT=('USB_','CSI_','CAM_RX_','CAM_TX_')
def isprot(n): return n.startswith(PROT)
targets=['NRST_MCU','I2C_SCL_CM0','EN_DBG','FSIN_SENSOR','SHUTTER_SENSOR','CM0_nRPIBOOT','SWDIO','COMP_BUCK','ILM_5V']
accepted=[]; dropped=set(); save()
for net in targets:
 oldn=old.get(net,[]); newn=new.get(net,[])
 if not newn: continue
 clear_net(net); add_net(net,newn); save()
 d=drc(); viols=[v for v in d['violations'] if v['type']!='copper_edge_clearance']
 conf=set()
 for v in viols:
  nets=set()
  for itm in v['items']:
   for m in re.findall(r'\[([^\]]+)\]',itm.get('description','')): nets.add(m)
  if net in nets:
   for m in nets:
    if m!=net and not isprot(m): conf.add(m)
 gain=un0.get(net,0); cost=sum(un0.get(c,0) for c in conf if c not in dropped)
 print(net,'viol',len(viols),'conf',sorted(conf),'gain',gain,'cost',cost,flush=True)
 if not viols:
  accepted.append(net)
 elif gain>cost:
  for c in conf:
   clear_net(c); dropped.add(c)
  save(); accepted.append(net); print('  accept drop',sorted(conf),flush=True)
 else:
  clear_net(net); add_net(net,oldn); save(); print('  revert',flush=True)
print('ACCEPTED',accepted,'DROPPED',sorted(dropped))
