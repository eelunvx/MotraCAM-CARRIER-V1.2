import pcbnew
def load(p):
 b=pcbnew.LoadBoard(p);return {f.GetReference():(round(pcbnew.ToMM(f.GetPosition().x),2),round(pcbnew.ToMM(f.GetPosition().y),2),round(f.GetOrientationDegrees(),1)) for f in b.GetFootprints()}
a=load('/work/audit/_v12_opt5_before_local.kicad_pcb');b=load('/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb')
ch=[(r,a[r],b[r]) for r in sorted(a) if a[r]!=b[r]]
print('changed',len(ch))
for r,x,y in ch: print(r,x,'->',y)
