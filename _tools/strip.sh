#!/bin/zsh
# Frames at exact times side by side (to find a cut point).
# usage: strip.sh <video> <out.jpg> t1 t2 ...
H=${0:A:h}; PY=~/.claude/skills/vfx-texture-gen/.venv/bin/python
V=$1; O=$2; shift 2; D=$(mktemp -d "${TMPDIR:-/tmp}/stripXXXX")
for t in "$@"; do $H/vidtool frame "$V" $t $D/$t.jpg 320 >/dev/null; done
$PY - $D $O "$@" <<'PY'
import sys
from PIL import Image,ImageDraw
d,o,ts=sys.argv[1],sys.argv[2],sys.argv[3:]
ims=[Image.open(f'{d}/{t}.jpg') for t in ts]; w,h=ims[0].size
out=Image.new('RGB',(w*len(ims),h))
for i,(t,im) in enumerate(zip(ts,ims)): out.paste(im,(i*w,0)); ImageDraw.Draw(out).text((i*w+5,5),t,fill='yellow')
out.save(o)
PY
rm -rf $D
