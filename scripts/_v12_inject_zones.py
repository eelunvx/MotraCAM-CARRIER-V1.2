import uuid,sys
p=sys.argv[1] if len(sys.argv)>1 else '/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'
s=open(p).read()
def zone(net,num,name,pts):
 u=str(uuid.uuid4()); xy=' '.join(f'(xy {x} {y})' for x,y in pts)
 return f'''\t(zone
\t\t(net {num})
\t\t(net_name "{net}")
\t\t(layer "{name}")
\t\t(uuid "{u}")
\t\t(hatch edge 0.5)
\t\t(connect_pads yes
\t\t\t(clearance 0.2)
\t\t)
\t\t(min_thickness 0.2)
\t\t(filled_areas_thickness no)
\t\t(fill yes
\t\t\t(thermal_gap 0.25)
\t\t\t(thermal_bridge_width 0.3)
\t\t)
\t\t(polygon
\t\t\t(pts
\t\t\t\t{xy}
\t\t\t)
\t\t)
\t)
'''
zs=zone('GND',36,'In1.Cu',[(0.3,0.3),(89.7,0.3),(89.7,79.7),(0.3,79.7)])
zs+=zone('5V_BUCK',3,'In2.Cu',[(0.3,0.3),(89.7,0.3),(89.7,20.0),(0.3,20.0)])
zs+=zone('5V_CM0',4,'In2.Cu',[(0.3,20.5),(89.7,20.5),(89.7,79.7),(0.3,79.7)])
i=s.rfind('\n)'); s=s[:i]+'\n'+zs+s[i:]; open(p,'w').write(s); print('zones injected')
