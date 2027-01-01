import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
fps=list(b.GetFootprints())
bs={}
for f in fps:
 bb=f.GetBoundingBox(False,False); bs[f.GetReference()]=[pcbnew.ToMM(bb.GetLeft()),pcbnew.ToMM(bb.GetTop()),pcbnew.ToMM(bb.GetRight()),pcbnew.ToMM(bb.GetBottom())]
def ov(a,o,g=0.0):
 return not (a[2]+g<=o[0] or a[0]-g>=o[2] or a[3]+g<=o[1] or a[1]-g>=o[3])
bad=[]
refs=list(bs)
for i in range(len(refs)):
 for j in range(i+1,len(refs)):
  if ov(bs[refs[i]],bs[refs[j]],0.0): bad.append((refs[i],refs[j]))
out=[r for r,x in bs.items() if x[0]<-0.01 or x[1]<-0.01 or x[2]>80.01 or x[3]>80.01]
print('footprints',len(fps),'overlaps',len(bad),bad[:20])
print('outside_or_overhang',[(r,[round(v,1) for v in bs[r]]) for r in out])
