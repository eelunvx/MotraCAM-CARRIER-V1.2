import pcbnew, math
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'); mm=pcbnew.ToMM
DP=b.FindNet('USB_DP').GetNetCode(); DN=b.FindNet('USB_DN').GetNetCode()
# occupancy 0.1mm grid x38.0..42.2 y69.0..75.4
x0,x1,y0,y1=38.0,42.2,69.0,75.4; step=0.1
W=int(round((x1-x0)/step)); H=int(round((y1-y0)/step))
g=[[' ']*W for _ in range(H)]
for t in b.GetTracks():
 if t.GetNetCode() not in (DP,DN): continue
 if t.GetLayer()!=pcbnew.B_Cu: continue
 r=0.075 if not isinstance(t,pcbnew.PCB_VIA) else 0.25
 bb=t.GetBoundingBox(); bx0,bx1,by0,by1=mm(bb.GetX())-r,mm(bb.GetX()+bb.GetWidth())+r,mm(bb.GetY())-r,mm(bb.GetY()+bb.GetHeight())+r
 ch='P' if t.GetNetCode()==DP else 'N'
 for j in range(H):
  yy=y0+(j+0.5)*step
  if yy<by0 or yy>by1: continue
  for i in range(W):
   xx=x0+(i+0.5)*step
   if bx0<=xx<=bx1:
    g[j][i]=ch if g[j][i] in (' ',ch) else '*'
print('x range',x0,x1,'step',step)
for i in range(0,W,10): print('xlabel',round(x0+i*step,1))
for j in range(H-1,-1,-1):
 print('%5.1f '%(y0+(j+0.5)*step)+''.join(g[j]))
