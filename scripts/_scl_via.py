import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P)
def F(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
n=None
for nn in b.GetNetInfo().NetsByNetcode().values():
 if nn.GetNetname()=='I2C_SCL_CM0': n=nn
v=pcbnew.PCB_VIA(b);v.SetPosition(F(2.0,22.8));v.SetWidth(pcbnew.FromMM(0.6));v.SetDrill(pcbnew.FromMM(0.3));v.SetNet(n);b.Add(v)
t=pcbnew.PCB_TRACK(b);t.SetStart(F(3.04,22.8));t.SetEnd(F(2.0,22.8));t.SetWidth(pcbnew.FromMM(0.15));t.SetLayer(pcbnew.F_Cu);t.SetNet(n);b.Add(t)
pcbnew.SaveBoard(P,b);print('via+stub added')
