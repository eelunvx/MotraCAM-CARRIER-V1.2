import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb';b=pcbnew.LoadBoard(P)
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
n=b.FindNet('I2C_SCL_CM0')
def seg(x1,y1,x2,y2,w=0.127):
 t=pcbnew.PCB_TRACK(b);t.SetStart(V(x1,y1));t.SetEnd(V(x2,y2));t.SetLayer(pcbnew.F_Cu);t.SetWidth(pcbnew.FromMM(w));t.SetNet(n);b.Add(t)
seg(3.04,22.8,3.75,23.30)
seg(3.75,23.30,5.40,23.30)
seg(5.40,23.30,5.50,23.475)
v=pcbnew.PCB_VIA(b);v.SetPosition(V(5.5,23.475));v.SetWidth(pcbnew.FromMM(0.4));v.SetDrill(pcbnew.FromMM(0.2));v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu);v.SetNet(n);b.Add(v)
pcbnew.SaveBoard(P,b);print('added SCL right via')
