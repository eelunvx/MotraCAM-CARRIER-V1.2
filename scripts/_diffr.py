import pcbnew
def sig(t):
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition();return ('V',round(pcbnew.ToMM(q.x),2),round(pcbnew.ToMM(q.y),2),t.GetNetname())
 q1=t.GetStart();q2=t.GetEnd(); a=(round(pcbnew.ToMM(q1.x),2),round(pcbnew.ToMM(q1.y),2));b=(round(pcbnew.ToMM(q2.x),2),round(pcbnew.ToMM(q2.y),2));
 return ('T',)+tuple(sorted([a,b]))+(t.GetLayerName(),t.GetNetname())
a=pcbnew.LoadBoard('/work/audit/_stage74_step1h_clean.kicad_pcb'); b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
sa={sig(t) for t in a.GetTracks()}; sb={sig(t) for t in b.GetTracks()}
for net in ['CSI_CK_P','CSI_CK_N','CSI_D2_P','CSI_D2_N','CSI_D1_P']:
 print('\n',net)
 for s in sorted(sb-sa,key=lambda z:(z[-1],z[0],z[1:3])):
  if s[-1]==net: print(' ',s[:-1])
 print(' vias',[(s[1],s[2]) for s in sb-sa if s[0]=='V' and s[-1]==net])
