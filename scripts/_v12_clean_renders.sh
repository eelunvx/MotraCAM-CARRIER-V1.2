#!/bin/bash
set -e
cd /home/user/Doubao/chats/38461906057975042/MotraCAM-CARRIER-V1.1
mkdir -p audit/_render
strip() { python3 - "$1" <<'PY'
import re,sys
p=sys.argv[1]; s=open(p).read(); s=re.sub(r'<text[\s\S]*?</text>\s*','',s); open(p,'w').write(s)
PY
}
render() {
 name=$1; layers=$2
 tools/krun.sh kicad-cli pcb export svg --page-size-mode 2 --exclude-drawing-sheet --layers "$layers" --output /work/audit/_render/$name.svg /work/kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb >/dev/null 2>&1
 strip audit/_render/$name.svg
 convert -background white -flatten -density 480 audit/_render/$name.svg audit/_render/$name.png
}
render full 'F.Cu,B.Cu,F.Silkscreen,F.Fab,F.Courtyard,Edge.Cuts'
render in1 'In1.Cu,Edge.Cuts'
render in2 'In2.Cu,Edge.Cuts'
