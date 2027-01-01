import pcbnew,collections
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
for net in ['5V_BUCK','5V_CM0']:
 L=collections.Counter(); W=collections.Counter(); vias=0
 for t in b.GetTracks():
  if t.GetNetname()!=net: continue
  if isinstance(t,pcbnew.PCB_VIA): vias+=1; continue
  lay=t.GetLayerName(); seg=mm(t.GetLength()); L[lay]+=seg; W[(lay,round(mm(t.GetWidth()),2))]+=seg
 print(net,'len', {k:round(v,1) for k,v in L.items()},'vias',vias,'width_len',{str(k):round(v,1) for k,v in W.items()})
for z in b.Zones():
 if z.GetLayer()==pcbnew.In2_Cu and z.GetNetname() in ('5V_BUCK','5V_CM0'):
  print('zone',z.GetNetname(),z.GetZoneName(),'area',round(z.GetFilledArea()/1e12,2))
