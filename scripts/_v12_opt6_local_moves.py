import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
b=pcbnew.LoadBoard(P); V=pcbnew.VECTOR2I; FM=pcbnew.FromMM
moves={
 # U1 peripheral
 'R1':(51.10,2.80,90),'R2':(51.10,6.60,90),'R3':(51.10,10.10,90),
 'C3':(54.30,1.55,0),'C5':(58.00,1.75,0),
 'R4':(55.00,9.90,0),'R5':(55.00,11.65,0),
 'R6':(58.70,9.85,0),'C4':(58.70,11.65,0),
 'C6':(72.80,3.60,0),'C8':(72.00,6.90,0),
 # U3 peripheral
 'R19':(56.35,28.40,90),'C7':(58.10,24.80,0),'C9':(62.40,26.80,0),
 'R16':(62.40,28.70,0),'R17':(62.40,30.70,0),
 'R14':(57.80,31.40,0),'R15':(57.80,33.20,0),
 'C15':(58.90,22.10,0),'C11':(65.15,28.50,90),'C17':(63.50,36.00,90),
 'R46':(62.76,33.06,0),
}
fs={f.GetReference():f for f in b.GetFootprints()}
for r,(x,y,rot) in moves.items():
 f=fs[r]; f.SetOrientationDegrees(rot); f.SetPosition(V(FM(x),FM(y)))
 print(r,round(pcbnew.ToMM(f.GetPosition().x),2),round(pcbnew.ToMM(f.GetPosition().y),2),f.GetOrientationDegrees())
b.Save(P)
