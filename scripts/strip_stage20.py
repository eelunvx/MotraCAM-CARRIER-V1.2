import pcbnew
b=pcbnew.LoadBoard('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
PROTECT_PREFIX=('USB_','CSI_','CAM_')
PROTECT={'LED_A','SHDN_3V3','IGND','SW_BUCK','BOOT','5V_BUCK','20V_PROTECTED','PORT_VCC_FUSED',
         'GND','3V3_MCU','3V3_SENSOR','5V_CM0','CHASSIS_GND','CM0_3V3','CM0_1V8','20V_IR','PORT_VCC_RAW','USB_VBUS'}
def protected(n):
 return n in PROTECT or any(n.startswith(p) for p in PROTECT_PREFIX)
tracks=list(b.GetTracks())
rm=[t for t in tracks if not protected(t.GetNetname())]
print('total tracks/vias',len(tracks),'remove',len(rm),'keep',len(tracks)-len(rm),flush=True)
keepnets=sorted(set(t.GetNetname() for t in tracks if protected(t.GetNetname())))
print('keep nets',keepnets,flush=True)
for t in rm:
 b.Remove(t)
b.Save('/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
print('saved stripped board',flush=True)