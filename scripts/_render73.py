import pcbnew
P='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'; b=pcbnew.LoadBoard(P)
fp=b.FindFootprintByReference('J2')
for m in fp.Models(): print('MODEL',m.m_Filename)
for m in fp.Models():
 if 'USB_C' in m.m_Filename:
  m.m_Filename='/usr/share/kicad/demos/royalblue54L_feather/lib/3dmodels/Connector_USB.3dshapes/USB_C_Receptacle_HRO_TYPE-C-31-M-12.STEP'
b.Save('/work/audit/_render73.kicad_pcb')
