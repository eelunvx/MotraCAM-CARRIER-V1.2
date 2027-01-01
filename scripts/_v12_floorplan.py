import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM; V=pcbnew.VECTOR2I; FM=pcbnew.FromMM
# clear routing and zones, keep footprints/nets
for t in list(b.GetTracks()): b.Delete(t)
for z in list(b.Zones()): b.Delete(z)
# resize outline 90x90
for d in list(b.GetDrawings()):
 if d.GetLayer()==pcbnew.Edge_Cuts: b.Delete(d)
r=pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(V(0,0)); r.SetEnd(V(FM(90),FM(90))); r.SetWidth(FM(0.1)); r.SetLayer(pcbnew.Edge_Cuts); b.Add(r)
# update values
vals={'R8':'34.0k 1%','R15':'27.4k 1%','R17':'36.5k 1%','R19':'2.21k 1%'}
moved8=[]; movedj2=[]
for f in b.GetFootprints():
 ref=f.GetReference(); p=f.GetPosition(); x,y=mm(p.x),mm(p.y)
 if ref in vals: f.SetValue(vals[ref])
 if ref=='H2': f.SetPosition(V(FM(86),FM(4))); continue
 if ref=='H3': f.SetPosition(V(FM(4),FM(86))); continue
 if ref=='H4': f.SetPosition(V(FM(86),FM(86))); continue
 if x>67.0:
  f.SetPosition(V(int(p.x+FM(8.0)),p.y)); moved8.append(ref)
 if ref=='J2': f.SetPosition(V(FM(40),FM(85.8)))
 if ref in ('R20','R21'):
  f.SetPosition(V(int(p.x),int(p.y+FM(10.0)))); movedj2.append(ref)
print('moved x+8',len(moved8),'J2 block',movedj2)
b.Save(P)
