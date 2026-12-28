#!/bin/bash
# usage: _wip.sh <script> <asset_id> <shots...>   (dev helper: build v2, render to previews/_wip, make a contact sheet)
cd /d/Anim/video/iphone-duo-fold
B="/c/Users/user/AppData/Local/Programs/Blender/blender-5.2.3-windows-x64/blender.exe"
S=$1; A=$2; shift 2
$B -b --python scripts/$S -- . 2>&1 | grep -E "SAVED|Error|Traceback|line [0-9]"
rm -rf previews/_wip; mkdir -p previews/_wip
$B -b --python scripts/render_v2.py -- . $A "$(pwd -W)/previews/_wip" 2>&1 | grep -E "RENDERED|Error|Traceback|line [0-9]"
cd previews/_wip && python - "$@" <<'PEOF'
import sys
from PIL import Image
fs=sys.argv[1:]; w=360
s=Image.new('RGB',(w*len(fs),640))
for i,f in enumerate(fs): s.paste(Image.open(f+'.png').convert('RGB').resize((w,640)),(i*w,0))
s.save('sheet.png')
PEOF
