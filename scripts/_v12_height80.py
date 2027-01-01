import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); V=pcbnew.VECTOR2I; FM=pcbnew.FromMM; mm=pcbnew.ToMM
# resize outline to 90x80
for d in list(b.GetDrawings()):
 if d.GetLayer()==pcbnew.Edge_Cuts: b.Delete(d)
r=pcbnew.PCB_SHAPE(b); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetStart(V(0,0)); r.SetEnd(V(FM(90),FM(80))); r.SetWidth(FM(0.1)); r.SetLayer(pcbnew.Edge_Cuts); b.Add(r)
for f in b.GetFootprints():
 ref=f.GetReference(); p=f.GetPosition(); x,y=mm(p.x),mm(p.y)
 if ref in ('H3','H4'): f.SetPosition(V(p.x,FM(76.0)))
 if ref=='J2': f.SetPosition(V(FM(40.0),FM(75.8)))
 if ref in ('R20','R21'): f.SetPosition(V(p.x,int(p.y-FM(10.0))))
 if ref=='TP6': f.SetPosition(V(FM(11.0),FM(76.3)))
print('H',[(f.GetReference(),mm(f.GetPosition().x),mm(f.GetPosition().y)) for f in b.GetFootprints() if f.GetReference().startswith('H')])
print('J2',[(mm(f.GetPosition().x),mm(f.GetPosition().y)) for f in b.GetFootprints() if f.GetReference()=='J2'])
b.Save(P)
