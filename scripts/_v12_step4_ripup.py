import json,re,sys; sys.path.insert(0,'/work/scripts')
import pcbnew
P='/work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb'; b=pcbnew.LoadBoard(P)
d=json.load(open('/work/audit/drc_step3b.json')); nets=[]
for it in d['unconnected_items']:
 n=re.search(r'\[([^\]]+)\]',it['items'][0]['description']).group(1)
 if n not in nets: nets.append(n)
rm=set(nets); c=0
for t in list(b.GetTracks()):
 if t.GetNetname() in rm: b.Remove(t); c+=1
b.Save(P); print('removed',c,'nets',len(rm))
