import pcbnew, re, os
OUT='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
NETLIST='/work/audit/netlist.net'
s=open(NETLIST).read()
# comps
comps={}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]+)"\)\s*\(footprint "([^"]+)"\)',s):
    comps[m.group(1)]=(m.group(2),m.group(3))
# nets
pin2net={}; net_names=[]
blocks=re.split(r'\n    \(net \(code ',s)[1:]
for blk in blocks:
    mn=re.search(r'\(name "([^"]+)"\)',blk)
    if not mn: continue
    nn=mn.group(1); net_names.append(nn)
    for r,p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',blk):
        pin2net[(r,p)]=nn

b=pcbnew.NewBoard(OUT)
b.SetCopperLayerCount(4)
b.SetLayerName(pcbnew.In1_Cu,'GND')
b.SetLayerName(pcbnew.In2_Cu,'PWR')
b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
# outline 70x70
rect=pcbnew.PCB_SHAPE(b); rect.SetShape(pcbnew.SHAPE_T_RECT); rect.SetLayer(pcbnew.Edge_Cuts)
rect.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(0),pcbnew.FromMM(0)))
rect.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(80),pcbnew.FromMM(80)))
rect.SetWidth(pcbnew.FromMM(0.1)); b.Add(rect)
# nets
netobj={}
for nn in net_names:
    ni=pcbnew.NETINFO_ITEM(b,nn); b.Add(ni); netobj[nn]=ni
# footprint library resolution
fproot='/usr/share/kicad/footprints'
def fpload(lib,name):
    if lib=='MotraCAM': path='/work/lib/MotraCAM.pretty'
    else: path=os.path.join(fproot,lib+'.pretty')
    fp=pcbnew.FootprintLoad(path,name)
    if fp is None: raise RuntimeError('missing footprint '+lib+':'+name)
    return fp
# placement map: ref -> (x,y,rot_deg)
P={
 'J3':(36.44,8.53,0),      # top edge center x=40
 'J2':(40.0,74.71,180),    # bottom edge center
 'J5':(71.8,24.0,90),      # right edge upper, card opens right
 'U6':(34.0,42.0,0),       # CM0 center
 'J4':(4.5,55.0,0),        # left edge IR 4-pin
 'J1':(5.5,20.0,90),       # left upper 15-pin FPC placeholder
 'J6':(5.0,34.0,90),       # left mid CTRL5 placeholder
 'F1':(17.0,4.0,0),'D1':(25.0,4.0,0),'D2':(20.0,11.0,0),
 'U1':(55.0,5.5,0),'L1':(64.0,6.0,0),'D3':(55.5,14.5,0),
 'U3':(15.0,72.0,0),'U2':(23.0,72.5,0),'U4':(9.0,40.0,0),'F2':(7.0,48.0,0),
 'D5':(8.0,69.5,0),'LED1':(7.0,44.0,0),
 'U14':(62.0,40.0,0),'U9':(72.0,40.0,0),'U10':(62.0,47.0,0),'U11':(72.0,47.0,0),
 'U8':(63.0,55.0,0),'U12':(72.0,55.0,0),'U15':(62.0,64.0,0),'U13':(72.0,64.0,0),
 'U7':(50.0,73.0,0),
}
placed=[]
for ref,(x,y,rot) in P.items():
    val,fpname=comps[ref]; lib,name=fpname.split(':')
    fp=fpload(lib,name)
    fp.SetReference(ref); fp.SetValue(val)
    fp.Value().SetVisible(False)
    b.Add(fp)
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    fp.SetOrientationDegrees(rot)
    # assign nets to pads
    for pad in fp.Pads():
        pn=pad.GetNumber()
        nn=pin2net.get((ref,pn))
        if nn and nn in netobj: pad.SetNet(netobj[nn])
    placed.append(ref)
# mounting holes
for i,(hx,hy) in enumerate([(4,4),(76,4),(4,76),(76,76)],1):
    fp=fpload('MotraCAM','MountingHole_3.2mm_M3')
    fp.SetReference('H%d'%i); fp.SetValue('M3')
    b.Add(fp); fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(hx),pcbnew.FromMM(hy)))
# silk notes
for txt,pos,size in [('MotraCAM-CARRIER V1.1',(40,64.0),1.0),('J1/J6 PACKAGE PENDING - NOT FOR RELEASE',(40,19.5),0.8)]:
    t=pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(pos[0]),pcbnew.FromMM(pos[1])))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size),pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(0.15)); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); b.Add(t)
b.Save(OUT)
print('saved',OUT,'placed',len(placed))
for ref in placed:
    fp=b.FindFootprintByReference(ref)
    bb=fp.GetBoundingBox(False,False)
    print(ref,'bbox',round(pcbnew.ToMM(bb.GetLeft()),1),round(pcbnew.ToMM(bb.GetTop()),1),round(pcbnew.ToMM(bb.GetRight()),1),round(pcbnew.ToMM(bb.GetBottom()),1))
