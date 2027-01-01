import pcbnew
mm=pcbnew.ToMM; FM=pcbnew.FromMM
B='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'; b=pcbnew.LoadBoard(B)
J1NETS={'3V3_SENSOR','I2C_SDA_CM0','I2C_SCL_CM0','CSI_CK_P','CSI_CK_N','CSI_D2_P','CSI_D2_N','CSI_D1_P','CSI_D1_N'}
old=b.FindFootprintByReference('J1'); nets={p.GetNumber():p.GetNet() for p in old.Pads()}
fp=pcbnew.FootprintLoad('/work/lib/MotraCAM.pretty','LT9281_FPC15_1.0mm_CANDIDATE')
fp.SetFPID(pcbnew.LIB_ID('MotraCAM','LT9281_FPC15_1.0mm_CANDIDATE')); fp.SetReference('J1'); fp.SetValue('LT-9281 FPC15 1.0mm CANDIDATE')
fp.SetPosition(pcbnew.VECTOR2I(FM(3.95),FM(18.4))); fp.SetOrientationDegrees(90)
for p in fp.Pads():
 n=p.GetNumber()
 if n in nets and nets[n].GetNetCode()>0: p.SetNet(nets[n])
tr=list(b.GetTracks()); rm=[]; rmv=[]
b.Remove(old); b.Add(fp)
for ref,x,y in [('TP30',13.0,2.5),('TP31',15.0,6.5),('TP10',9.0,4.5)]:
 f=b.FindFootprintByReference(ref); f.SetPosition(pcbnew.VECTOR2I(FM(x),FM(y))); print('moved',ref,round(mm(f.GetPosition().x),2),round(mm(f.GetPosition().y),2))
# vias remove old 3V3 ones colliding new J1
for t in tr:
 if isinstance(t,pcbnew.PCB_VIA):
  q=t.GetPosition(); x,y=mm(q.x),mm(q.y)
  if t.GetNetname()=='3V3_SENSOR' and ((abs(x-3.05)<0.05 and abs(y-25.8)<0.05) or (abs(x-3.2)<0.05 and abs(y-24.05)<0.05)):
   rmv.append(t)
  continue
 nm=t.GetNetname(); s=t.GetStart(); e=t.GetEnd(); xs=[mm(s.x),mm(e.x)]; ys=[mm(s.y),mm(e.y)]
 if nm in J1NETS and t.GetLayer()==pcbnew.F_Cu and min(xs)<10.5 and max(ys)<34.5 and max(xs)>0 and min(ys)>0: rm.append(t)
 if nm in ('CM0_RUN_PG','CM0_GLOBAL_EN') and min(xs)<12.0 and max(ys)<20.0 and max(xs)>0 and min(ys)>0: rm.append(t)
print('rm tracks',len(rm),'rm vias',len(rmv))
for t in rm: b.Remove(t)
for t in rmv: b.Remove(t)
pcbnew.SaveBoard(B,b); print('saved')
