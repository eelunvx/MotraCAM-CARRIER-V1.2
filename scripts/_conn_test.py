import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
b.BuildConnectivity(); c=b.GetConnectivity()
print([m for m in dir(c) if 'Item' in m or 'Net' in m or 'Connected' in m])

n=b.FindNet('CM0_RUN_PG')
items=c.GetNetItems(n.GetNetCode(), pcbnew.KICAD_T_ALL)
print('items',len(items))
# print connected clusters via GetConnectedItems
seen=set()
for it in items:
 if it.m_Uuid.AsString() in seen: continue
 try:
  ci=c.GetConnectedItems(it,[pcbnew.PCB_TRACE_T,pcbnew.PCB_VIA_T,pcbnew.PCB_PAD_T])
 except Exception as e:
  print('err',e); break
 print('CLUSTER anchor',it.GetClass(), getattr(it,'GetNetname',lambda:'' )())
 break
