import pcbnew,sys
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb');mm=pcbnew.ToMM
zs=[]
for z in b.Zones():
 if z.GetLayer()==pcbnew.In2_Cu and not z.GetIsRuleArea(): zs.append((z,z.GetFilledPolysList(z.GetLayer())))
code={'5V_BUCK':'K','5V_CM0':'C','3V3_MCU':'3','CM0_3V3':'M','3V3_SENSOR':'S','20V_PROTECTED':'P','ADJ_3V3':'A','ILM_5V':'I','CM0_1V8':'E','20V_IR':'R','CHASSIS_GND':'H'}
x0,x1,y0,y1=map(int,sys.argv[1:5])
print('    '+''.join(f'{x%10}' for x in range(x0,x1)))
for y in range(y0,y1):
 row=''
 for x in range(x0,x1):
  p=pcbnew.VECTOR2I(pcbnew.FromMM(x+0.5),pcbnew.FromMM(y+0.5)); ch='.'
  for z,pol in zs:
   if pol.Contains(p): ch=code.get(z.GetNetname(),'?'); break
  row+=ch
 print(f'{y:3d} '+row)
