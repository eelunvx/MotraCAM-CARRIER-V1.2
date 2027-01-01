import pcbnew, math
NEW='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
OLD='/work/audit/_v12_opt5_before_local.kicad_pcb'
mm=pcbnew.ToMM
def load(p):
 b=pcbnew.LoadBoard(p); fs={f.GetReference():f for f in b.GetFootprints()}; return b,fs
def pad(f,num=None,net=None):
 ps=list(f.Pads())
 if num is not None:
  for p in ps:
   if p.GetNumber()==num: return p
 if net is not None:
  for p in ps:
   if p.GetNetname()==net: return p
 raise Exception((f.GetReference(),num,net))
def d(a,b):
 return math.hypot(mm(a.GetPosition().x)-mm(b.GetPosition().x),mm(a.GetPosition().y)-mm(b.GetPosition().y))
checks=[
 ('U1','R2','EN_BUCK','3'),('U1','R3','RT_BUCK','4'),('U1','R4','FB_5V','5'),('U1','R5','FB_5V','5'),
 ('U1','R6','COMP_BUCK','6'),('U1','C4','COMP_RC','6'),('U1','C3','EN_BUCK','3'),('U1','C5','BOOT','1'),('U1','C5','SW_BUCK','8'),
 ('U3','R14','OVLO_5V','2'),('U3','R15','OVLO_5V','2'),('U3','R16','PGTH_5V','4'),('U3','R17','PGTH_5V','4'),
 ('U3','R19','ILM_5V','9'),('U3','C9','DVDT_5V','7'),
]
for lab in ['NEW','OLD']:
 b,fs=load(NEW if lab=='NEW' else OLD)
 print('==',lab)
 for ic,ref,net,pin in checks:
  p1=pad(fs[ref],net=net); p2=pad(fs[ic],num=pin)
  print(f'{ref:>3} {net:<10} -> {ic}.{pin:<2} {d(p1,p2):5.2f} mm  center {math.hypot(mm(fs[ref].GetPosition().x)-mm(fs[ic].GetPosition().x),mm(fs[ref].GetPosition().y)-mm(fs[ic].GetPosition().y)):5.2f}')
 for ref in ['C6','C8']:
  p1=pad(fs[ref],net='5V_BUCK'); p2=pad(fs['L1'],net='5V_BUCK')
  print(f'{ref:>3} 5V_BUCK -> L1 5V_BUCK pad {d(p1,p2):5.2f} mm')
# bbox/rot summary new
b,fs=load(NEW)
print('== bbox new')
for r in ['R1','R2','R3','C3','C5','R4','R5','R6','C4','C6','C8','R19','C7','C9','R16','R17','R14','R15','C15','C11','C17','R46','J5','C29','U6','U7','J1']:
 f=fs[r]; bb=f.GetBoundingBox(False,False)
 print(r,'rot',f.GetOrientationDegrees(),'xy',round(mm(f.GetPosition().x),2),round(mm(f.GetPosition().y),2),'bbox',[round(mm(v),2) for v in [bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()]])
print('footprints',len(b.GetFootprints()),'tracks',len(b.GetTracks()),'zones',len(b.Zones()))
print('non F.Cu footprints',[f.GetReference() for f in b.GetFootprints() if f.GetLayer()!=pcbnew.F_Cu])
print('fixed moved?',[(r,round(mm(fs[r].GetPosition().x)-ox,3),round(mm(fs[r].GetPosition().y)-oy,3)) for r,(ox,oy) in {'J5':(76,17.75),'C29':(47.9,7),'U6':(34,40),'U7':(46,13),'J1':(5,19.7)}.items()])
