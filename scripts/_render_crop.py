import subprocess,re,sys
board=sys.argv[1]; out=sys.argv[2]; x0,y0,x1,y1=map(float,sys.argv[3:7])
svg=out+'.svg'
subprocess.run(['./tools/krun.sh','kicad-cli','pcb','export','svg','--page-size-mode','2','--exclude-drawing-sheet','--layers','F.Cu,Edge.Cuts,F.Silkscreen','--output','/work/'+svg,'/work/'+board],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
s=open(svg).read(); m=re.search(r'viewBox="([^"]+)"',s); print('orig',m.group(1)); a=m.group(1).split(); w=float(a[2]); h=float(a[3]);
# board coords likely viewBox offset 0 0? print; try replace viewBox with region scaled to w/h? need know transform: use board 80 -> width? 
print('w,h',w,h)
