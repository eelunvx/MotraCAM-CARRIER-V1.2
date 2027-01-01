import subprocess,json,re,collections,shutil,os
root='/home/user/Doubao/chats/38461906057975042/MotraCAM-CARRIER-V1.1'
def kr(*args,env=None):
 e=os.environ.copy()
 if env: e.update(env)
 return subprocess.run(['./tools/krun.sh']+list(args),cwd=root,env=e,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=180)
def drc():
 kr('kicad-cli','pcb','drc','--format','json','--output','/work/audit/_hyb_drc.json','/work/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb')
 return json.load(open(root+'/audit/_hyb_drc.json'))
d0=json.load(open(root+'/audit/_b20_drc.json')); un0=collections.Counter()
for u in d0['unconnected_items']:
 s=' '.join(it.get('description','') for it in u['items'])
 for m in re.findall(r'\[([^\]]+)\]',s): un0[m]+=1; break
PROT=('USB_','CSI_','CAM_RX_','CAM_TX_')
def isprot(n): return n.startswith(PROT)
targets=['NRST_MCU','I2C_SCL_CM0','EN_DBG','FSIN_SENSOR','SHUTTER_SENSOR','CM0_nRPIBOOT','SWDIO','COMP_BUCK','ILM_5V']
kicad=root+'/kicad/MotraCAM-CARRIER-V1.1.kicad_pcb'
shutil.copyfile(root+'/audit/_before_stage20.kicad_pcb',kicad)
accepted=[]; dropped=set()
for net in targets:
 snap=root+'/audit/_hybsnap.kicad_pcb'; shutil.copyfile(kicad,snap)
 if os.path.exists(f'{root}/audit/_aggtracks_by_net/{net}.json'):
  if os.path.exists(f'{root}/audit/_oldtracks_by_net/{net}.json'):
   kr('python3','/work/scripts/strip_nets.py',env={'NETS':net})
  kr('python3','/work/scripts/add_tracks.py',env={'NET':net,'JSON':f'/work/audit/_aggtracks_by_net/{net}.json'})
  d=drc(); viols=[v for v in d['violations'] if v['type']!='copper_edge_clearance']
  conf=set()
  for v in viols:
   nets=set()
   for itm in v['items']:
    for m in re.findall(r'\[([^\]]+)\]',itm.get('description','')): nets.add(m)
   if net in nets:
    for m in nets:
     if m!=net and not isprot(m): conf.add(m)
  gain=un0.get(net,0); cost=sum(un0.get(c,0) for c in conf if c not in dropped)
  print(net,'viol',len(viols),'conf',sorted(conf),'gain',gain,'cost',cost,flush=True)
  if not viols:
   accepted.append(net)
  elif gain>=cost and gain>0:
   for c in conf:
    kr('python3','/work/scripts/strip_nets.py',env={'NETS':c}); dropped.add(c)
   accepted.append(net); print('  accept drop',sorted(conf),flush=True)
  else:
   shutil.copyfile(snap,kicad); print('  revert',flush=True)
print('ACCEPTED',accepted,'DROPPED',sorted(dropped))
