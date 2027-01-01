import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
d=json.load(open('audit/_region_top.json'))
fig,ax=plt.subplots(figsize=(16,12),dpi=120)
for ref,x,y in d['fps']: ax.text(x,y,ref,ha='center',va='center',fontsize=7,color='green')
for ref,pad,net,l,t,r,b,lay in d['pads']:
 if 'F' not in lay and lay!='F.Cu': continue
 c='red' if net=='SW_BUCK' else ('orange' if net in ('GND','5V_BUCK','20V_PROTECTED','BOOT') else 'tan')
 ax.add_patch(Rectangle((l,t),r-l,b-t,facecolor=c,edgecolor='k',lw=0.3,alpha=0.7))
 ax.text((l+r)/2,(t+b)/2,ref+'.'+pad,fontsize=5,ha='center',va='center')
for net,layer,sx,sy,ex,ey,w in d['tracks']:
 if layer!=0: continue
 c='red' if net=='SW_BUCK' else ('orange' if net in ('GND','5V_BUCK','20V_PROTECTED','BOOT') else 'gray')
 ax.plot([sx,ex],[sy,ey],c=c,lw=w*12,alpha=0.6,solid_capstyle='round')
for net,x,y in d['vias']:
 ax.plot(x,y,'o',ms=6,mfc='skyblue',mec='k'); ax.text(x,y,net[:4],fontsize=5)
ax.set_xlim(48,73); ax.set_ylim(18,0); ax.set_aspect('equal'); ax.grid(True,which='both',lw=0.2); ax.set_xticks(range(48,74)); ax.set_yticks(range(0,19));
plt.tight_layout(); plt.savefig('audit/_top_fcu_map.png');
