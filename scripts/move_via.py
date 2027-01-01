import pcbnew,os
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
net=os.environ['NET']; ox,oy=map(float,os.environ['OLD'].split(',')); nx,ny=map(float,os.environ['NEW'].split(','))
oldv=None
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()==net:
  x=pcbnew.ToMM(t.GetPosition().x);y=pcbnew.ToMM(t.GetPosition().y)
  if abs(x-ox)<0.1 and abs(y-oy)<0.1: oldv=t;break
assert oldv is not None,'via not found'
n=oldv.GetNet()
b.Remove(oldv)
v=pcbnew.PCB_VIA(b);v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(nx),pcbnew.FromMM(ny)));v.SetWidth(pcbnew.FromMM(0.6));v.SetDrill(pcbnew.FromMM(0.3));v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNet(n);b.Add(v)
# B connect old->new
t=pcbnew.PCB_TRACK(b);t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(ox),pcbnew.FromMM(oy)));t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(nx),pcbnew.FromMM(ny)));t.SetWidth(pcbnew.FromMM(0.15));t.SetLayer(pcbnew.B_Cu);t.SetNet(n);b.Add(t)
# F connect optional pad point
if os.environ.get('FEND'):
 fx,fy=map(float,os.environ['FEND'].split(','))
 t=pcbnew.PCB_TRACK(b);t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(fx),pcbnew.FromMM(fy)));t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(nx),pcbnew.FromMM(ny)));t.SetWidth(pcbnew.FromMM(0.15));t.SetLayer(pcbnew.F_Cu);t.SetNet(n);b.Add(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
