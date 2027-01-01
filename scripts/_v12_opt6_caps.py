import pcbnew,math
mm=pcbnew.ToMM
for lab,path in [('NEW','/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'),('OLD','/work/audit/_v12_opt5_before_local.kicad_pcb')]:
 b=pcbnew.LoadBoard(path);fs={f.GetReference():f for f in b.GetFootprints()}
 def p(f,net):
  for x in f.Pads():
   if x.GetNetname()==net:return x
  return None
 def d(a,b):return math.hypot(mm(a.GetPosition().x)-mm(b.GetPosition().x),mm(a.GetPosition().y)-mm(b.GetPosition().y))
 u3=fs['U3']; pin={'5V_BUCK':'5','5V_CM0':'6','DVDT_5V':'7','ILM_5V':'9'}
 print(lab)
 for r,net in [('C11','5V_CM0'),('C15','5V_CM0'),('C17','5V_CM0'),('C7','5V_BUCK'),('C9','DVDT_5V'),('R19','ILM_5V'),('C4','COMP_RC')]:
  pa=p(fs[r],net)
  if pa:
   if r=='C4':
    pr=p(fs['R6'],'COMP_RC'); print(r,net,'->R6 COMP_RC pad',round(d(pa,pr),2),'->U1.6',round(d(pa,[x for x in fs['U1'].Pads() if x.GetNumber()=='6'][0]),2))
   else:
    pinno={'5V_BUCK':'5','5V_CM0':'6','DVDT_5V':'7','ILM_5V':'9'}[net] if r not in ['C11','C15','C17','C7','C9'] else None
    target={'C11':'5V_CM0','C15':'5V_CM0','C17':'5V_CM0','C7':'5V_BUCK','C9':'DVDT_5V'}.get(r)
    if r in ['C11','C15','C17']:
     pu=[x for x in u3.Pads() if x.GetNumber()=='6'][0]; print(r,net,'->U3.6',round(d(pa,pu),2))
    elif r=='C7':
     pu=[x for x in u3.Pads() if x.GetNumber()=='5'][0]; print(r,net,'->U3.5',round(d(pa,pu),2))
    elif r=='C9':
     pu=[x for x in u3.Pads() if x.GetNumber()=='7'][0]; print(r,net,'->U3.7',round(d(pa,pu),2))
