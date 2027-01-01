import pcbnew,subprocess,json,collections,os
W='/work'; bpath=W+'/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
src=pcbnew.LoadBoard(W+'/audit/_before_stage20.kicad_pcb')
# nets to try restore: all signal nets with unconnected in current aggr
b=pcbnew.LoadBoard(bpath)
missing=['ADJ_3V3','CAM_GPIO','COMP_RC','DVDT_5V','EN_BUCK','FSIN_BUF_IN','FSIN_MCU','I2C_SDA_CM0','I2C_SDA_MCU','IR_STROBE','IR_STROBE_SEL','RT_BUCK','SD_CLK','SD_CMD','SD_DAT0','SHUTTER_MCU','SWCLK_BOOT0','UART_CM0_RX','UART_CM0_TX','UART_CM0_TX_BUF','UART_MCU_TX']
# copy old tracks for nets that had old tracks; remove current tracks for these nets first
old=collections.defaultdict(list)
for t in src.GetTracks():
 n=t.GetNetname()
 if n in missing: old[n].append(t)
for n in missing:
 for t in list(b.GetTracks()):
  if t.GetNetname()==n: b.Remove(t)
 nid=b.GetNetInfo().GetNetItem(n).GetNetCode() if b.GetNetInfo().GetNetItem(n) else -1
 for t in old.get(n,[]):
  if isinstance(t,pcbnew.PCB_VIA):
   v=pcbnew.PCB_VIA(b);v.SetPosition(t.GetPosition());v.SetWidth(t.GetWidth(pcbnew.F_Cu));v.SetDrill(t.GetDrillValue());v.SetLayerPair(t.TopLayer(),t.BottomLayer());v.SetNetCode(nid);b.Add(v)
  else:
   tr=pcbnew.PCB_TRACK(b);tr.SetStart(t.GetStart());tr.SetEnd(t.GetEnd());tr.SetWidth(t.GetWidth());tr.SetLayer(t.GetLayer());tr.SetNetCode(nid);b.Add(tr)
b.Save(bpath)
# iterate DRC remove restored nets causing violations
def drc():
 subprocess.run(['kicad-cli','pcb','drc','--format','json','--output','/work/audit/_restore_drc.json','/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 return json.load(open(W+'/audit/_restore_drc.json'))
active=set(n for n in missing if old.get(n))
for it in range(15):
 d=drc(); viols=[v for v in d['violations'] if v['type']!='copper_edge_clearance']
 bad=set()
 for v in viols:
  txt=' '.join(it.get('description','') for it in v['items'])
  for itm in v['items']:
   des=itm.get('description','')
   # extract net bracket
   import re
   for m in re.findall(r'\[([^\]]+)\]',des):
    if m in active: bad.add(m)
 print('iter',it,'viol',len(viols),'bad',sorted(bad))
 if not viols: break
 if not bad:
  # cannot attribute: remove all remaining active? break
  print('unattributed',viols[:2]); break
 # remove bad restored nets
 b=pcbnew.LoadBoard(bpath)
 for t in list(b.GetTracks()):
  if t.GetNetname() in bad: b.Remove(t)
 b.Save(bpath); active-=bad
print('kept restored',sorted(active))
