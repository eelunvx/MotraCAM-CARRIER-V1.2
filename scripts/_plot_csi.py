import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
d=json.load(open('audit/_region_csi.json'))
fig,ax=plt.subplots(figsize=(14,15),dpi=130)
for ref,x,y in d['fps']: ax.text(x,y,ref,ha='center',va='center',fontsize=7,color='green')
for ref,pad,net,l,t,r,b,lay in d['pads']:
 if lay not in ('F.Cu','*.Cu'): continue
 c='magenta' if net.startswith('CSI_D2') else ('cyan' if net.startswith('CSI_CK') else ('lime' if net.startswith('CSI_D1') else 'tan'))
 ax.add_patch(Rectangle((l,t),r-l,b-t,facecolor=c,edgecolor='k',lw=0.2,alpha=0.8))
 ax.text((l+r)/2,(t+b)/2,ref+'.'+pad,fontsize=4,ha='center',va='center')
for net,layer,sx,sy,ex,ey,w in d['tracks']:
 if layer==0: continue
 c='magenta' if net.startswith('CSI_D2') else ('cyan' if net.startswith('CSI_CK') else ('lime' if net.startswith('CSI_D1') else 'gray'))
 ax.plot([sx,ex],[sy,ey],c=c,lw=max(w*10,1),alpha=0.7,solid_capstyle='round')
for net,x,y in d['vias']:
 c='magenta' if net.startswith('CSI_D2') else ('cyan' if net.startswith('CSI_CK') else ('lime' if net.startswith('CSI_D1') else 'skyblue'))
 ax.plot(x,y,'o',ms=4,mfc=c,mec='k'); 
ax.set_xlim(0,42); ax.set_ylim(60,15); ax.set_aspect('equal'); ax.grid(True,lw=0.2); ax.set_xticks(range(0,43,2)); ax.set_yticks(range(15,61,2));
plt.tight_layout(); plt.savefig('audit/_csi_bcu_map.png');
