#!/bin/zsh
# Contact sheet: one frame every <step> seconds, 6 per row, time labels.
# usage: sheet.sh <video> <out.jpg> <step seconds> <count>
H=${0:A:h}; PY=~/.claude/skills/vfx-texture-gen/.venv/bin/python
D=$(mktemp -d "${TMPDIR:-/tmp}/sheetXXXX")
for i in $(seq 0 $(($4-1))); do t=$(( i * $3 + 1 )); $H/vidtool frame "$1" $t $D/$(printf %04d $t).jpg 384 >/dev/null; done
$PY - "$D" "$2" <<'PY'
import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[1]+'/*.jpg')); ims=[Image.open(f) for f in fs]
w,h=ims[0].size; c=6; r=(len(ims)+c-1)//c
o=Image.new('RGB',(w*c,h*r))
for i,(f,im) in enumerate(zip(fs,ims)):
    o.paste(im,((i%c)*w,(i//c)*h)); ImageDraw.Draw(o).text(((i%c)*w+6,(i//c)*h+4),str(int(os.path.basename(f)[:4]))+'s',fill='yellow')
o.save(sys.argv[2],quality=80)
PY
rm -rf $D
