import pcbnew, re, os
OUT='/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
s=open('/work/audit/netlist.net').read()
comps={}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]+)"\)\s*\(footprint "([^"]+)"\)',s):
    comps[m.group(1)]=(m.group(2),m.group(3))
pin2net={}; net_names=[]
for blk in re.split(r'\n    \(net \(code ',s)[1:]:
    mn=re.search(r'\(name "([^"]+)"\)',blk)
    if not mn: continue
    nn=mn.group(1); net_names.append(nn)
    for r,p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',blk):
        pin2net[(r,p)]=nn

b=pcbnew.NewBoard(OUT)
b.SetCopperLayerCount(4)
b.SetLayerName(pcbnew.In1_Cu,'GND'); b.SetLayerName(pcbnew.In2_Cu,'PWR')
b.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(1.6))
rect=pcbnew.PCB_SHAPE(b); rect.SetShape(pcbnew.SHAPE_T_RECT); rect.SetLayer(pcbnew.Edge_Cuts)
rect.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(0),pcbnew.FromMM(0)))
rect.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(80),pcbnew.FromMM(80)))
rect.SetWidth(pcbnew.FromMM(0.1)); b.Add(rect)
netobj={}
for nn in net_names:
    ni=pcbnew.NETINFO_ITEM(b,nn); b.Add(ni); netobj[nn]=ni
fproot='/usr/share/kicad/footprints'
def fpload(lib,name):
    path='/work/lib/MotraCAM.pretty' if lib=='MotraCAM' else os.path.join(fproot,lib+'.pretty')
    fp=pcbnew.FootprintLoad(path,name)
    if fp is None: raise RuntimeError('missing footprint '+lib+':'+name)
    return fp
def add_ref(ref,x,y,rot):
    val,fpname=comps[ref]; lib,name=fpname.split(':')
    fp=fpload(lib,name); fp.SetReference(ref); fp.SetValue(val); fp.Value().SetVisible(False)
    b.Add(fp); fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))); fp.SetOrientationDegrees(rot)
    for pad in fp.Pads():
        nn=pin2net.get((ref,pad.GetNumber()))
        if nn and nn in netobj: pad.SetNet(netobj[nn])
    return fp
def bbmm(fp):
    bb=fp.GetBoundingBox(False,False)
    return [pcbnew.ToMM(bb.GetLeft()),pcbnew.ToMM(bb.GetTop()),pcbnew.ToMM(bb.GetRight()),pcbnew.ToMM(bb.GetBottom())]
def overlaps(a,o,gap=0.0):
    return not (a[2]+gap<=o[0] or a[0]-gap>=o[2] or a[3]+gap<=o[1] or a[1]-gap>=o[3])

P={
 'J3':(36.44,8.53,0),'J2':(40.0,74.71,180),'J5':(71.8,24.0,90),'U6':(34.0,42.0,0),
 'J4':(4.5,55.0,0),'J1':(5.5,20.0,90),'J6':(5.0,34.0,90),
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
    add_ref(ref,x,y,rot); placed.append(ref)
for i,(hx,hy) in enumerate([(4,4),(76,4),(4,76),(76,76)],1):
    fp=fpload('MotraCAM','MountingHole_3.2mm_M3'); fp.SetReference('H%d'%i); fp.SetValue('M3')
    b.Add(fp); fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(hx),pcbnew.FromMM(hy)))

occupied=[]
for fp in b.GetFootprints():
    occupied.append(bbmm(fp))

def pack_zone(zone, refs, gap=0.5, step=0.1):
    zx0,zy0,zx1,zy1=zone
    out=[]
    for ref in refs:
        if ref in placed: continue
        val,fpname=comps[ref]; lib,name=fpname.split(':')
        tmp=fpload(lib,name); tmp.SetPosition(pcbnew.VECTOR2I(0,0)); tmp.SetOrientationDegrees(0)
        l,t,r,bt=bbmm(tmp); w=r-l; h=bt-t
        # attempt row-major scan
        yy=zy0
        done=False
        while yy+h<=zy1+1e-6 and not done:
            xx=zx0
            while xx+w<=zx1+1e-6:
                # note footprint center vs bbox center offset; compute center offset
                cx=xx-w/2-( (l+r)/2 - 0) # since bbox around origin: center of bbox is (l+r)/2; to get bbox left=xx, pos_x = xx - l
                cy=yy-t
                cand=[xx,yy,xx+w,yy+h]
                if all(not overlaps(cand,o,gap) for o in occupied):
                    px=xx-l; py=yy-t
                    fp=add_ref(ref,px,py,0)
                    occupied.append(bbmm(fp)); out.append(ref); placed.append(ref); done=True; break
                xx+=step
            yy+=step
        if not done:
            print('OVERFLOW',ref,'zone',zone,'size',round(w,2),round(h,2))
    return out

# zone groups
g_input=['C1','C2','R13','R42']
g_buck=['C3','C4','C5','C8','R1','R2','R3','R4','R5','R6']
g_buck_big=['C6','C7']
g_power=['C16','C9','C11','C12','C13','C14','C15','C17','C18','C19','C20','C21','C22','C23','C24','C36','C37','R7','R8','R10','R11','R12','R14','R15','R16','R17','R18','R19','R26']
g_usb_cc=['R20','R21']
g_right=['C25','C26','C27','C28','C29','C30','C31','C32','C33','C34','C35','R25','R27','R28','R29','R30','R31','R32','R36','R37','R38','R39','R40','R41','R43','R44','R45','R46']
for z,refs,gp in [
 ((9,14.2,31,23.3),g_input,0.6),
 ((46,17.3,63,23.4),g_buck,0.55),
 ((68.8,8.5,79.5,15.8),g_buck_big,0.5),
 ((12,60.2,55,68.0),g_power,0.8),
 ((28,73,34.5,79),g_usb_cc,0.6),
 ((56,33.5,79.5,72.0),g_right,0.85),
]:
    pack_zone(z,refs,gap=gp)
# test points: auto place in free board area, avoid all occupied
tps=[r for r in comps if r.startswith('TP') and r not in placed]
pack_zone((1,1,79,79),tps,gap=0.7,step=0.5)

# silk notes
for txt,pos,size in [('MotraCAM-CARRIER V1.1',(64,69.0),0.9),('J1/J6 PACKAGE PENDING - NOT FOR RELEASE',(40,19.5),0.8)]:
    t=pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(pos[0]),pcbnew.FromMM(pos[1])))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size),pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(0.15)); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); b.Add(t)
b.Save(OUT)
print('TOTAL footprints',len(list(b.GetFootprints())),'placed',len(placed),'missing',len([r for r in comps if r not in placed]))
print('UNPLACED',sorted([r for r in comps if r not in placed]))
