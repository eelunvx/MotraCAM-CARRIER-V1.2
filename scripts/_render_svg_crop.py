import subprocess,re,sys,pcbnew
board='/work/'+sys.argv[1].replace('/work/',''); out=sys.argv[2]; x0,y0,x1,y1=map(float,sys.argv[3:7])
svg='/work/audit/tmpcrop_full.svg'
subprocess.run(['kicad-cli','pcb','export','svg','--page-size-mode','2','--exclude-drawing-sheet','--layers','F.Cu,Edge.Cuts,F.Silkscreen','--output',svg,board],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
s=open(svg).read();m=re.search(r'viewBox="([^"]+)"',s);a=list(map(float,m.group(1).split()));vx,vy,vw,vh=a
b=pcbnew.LoadBoard(board)
bb=b.GetBoardEdgesBoundingBox();bx0,by0=pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY());bw,bh=pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight())
print('edge',bx0,by0,bw,bh,'vb',vw,vh)
mx=(vw-bw)/2;my=(vh-bh)/2
dpi=600; scl=dpi/25.4
subprocess.run(['convert','-density',str(dpi),'-background','white',svg,'-flatten','/work/audit/tmpcrop_full.png'],check=True)
W=int((x1-x0)*scl);H=int((y1-y0)*scl)
px=int((x0-bx0+mx)*scl);py=int((y0-by0+my)*scl)
subprocess.run(['convert','/work/audit/tmpcrop_full.png','-crop',f'{W}x{H}+{px}+{py}','+repage','/work/'+out],check=True)
