#!/bin/bash
# 设计方向预览出图：量真实页高 → 桌面 1440 整页 + 手机 390（iframe 视口）→ 拼成一张给用户看的预览 jpg
# 用法: preview_shots.sh <目录> <名称>[:标题] ...   例: preview_shots.sh design-demos A-pixel-arcade:"A 像素街机" B-sticker-bento:"B 贴纸"
# 产物: <目录>/shots/<名称>-1440.png  <名称>-390.png  preview-<名称>.jpg
set -e
DIR=$(cd "$1" && pwd); shift; mkdir -p "$DIR/shots"; cd "$DIR"
CH="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"  # 非 macOS: export CHROME=/path/to/chrome
run(){ "$CH" --headless=new --hide-scrollbars --allow-file-access-from-files --virtual-time-budget=4000 "$@" 2>/dev/null; }
height(){ # $1=名称 $2=视口宽；在 iframe 里量 scrollHeight，避免固定窗口高把页尾裁掉
  printf '<html><body style="margin:0"><iframe id=f src="%s.html" style="width:%spx;height:900px;border:0"></iframe><pre id=o></pre><script>f.onload=()=>setTimeout(()=>{o.textContent="H="+f.contentDocument.documentElement.scrollHeight},800)</script></body></html>' "$1" "$2" > _h.html
  run --window-size=$2,900 --dump-dom "file://$DIR/_h.html" | grep -o 'H=[0-9]*' | cut -d= -f2; }
for arg in "$@"; do
  n=${arg%%:*}; t=${arg#*:}; [ "$t" = "$arg" ] && t=$n
  hd=$(height "$n" 1440); hm=$(height "$n" 390); echo "$n desk=$hd mobile=$hm"
  run --window-size=1440,${hd:-2400} --screenshot="shots/$n-1440.png" "file://$DIR/$n.html"
  printf '<html><body style="margin:0"><iframe src="%s.html" style="width:390px;height:%spx;border:0"></iframe></body></html>' "$n" "${hm:-3600}" > _m.html
  run --window-size=390,${hm:-3600} --screenshot="shots/$n-390.png" "file://$DIR/_m.html"
  N="$n" T="$t" python3 - <<'EOF'
import os
from PIL import Image, ImageDraw, ImageFont
n,t=os.environ['N'],os.environ['T']
font=next((f for f in ['/System/Library/Fonts/Hiragino Sans GB.ttc','/System/Library/Fonts/STHeiti Medium.ttc'] if os.path.exists(f)),None)
fz=ImageFont.truetype(font,44) if font else ImageFont.load_default()
d=Image.open(f'shots/{n}-1440.png').convert('RGB'); m=Image.open(f'shots/{n}-390.png').convert('RGB')
H=1500; c=Image.new('RGB',(2010,H+140),'#f2efe9'); ImageDraw.Draw(c).text((60,40),t+'   桌面 1440 + 手机 390',fill='#1b1426',font=fz)
c.paste(d.crop((0,0,1440,min(d.height,H))),(60,120)); c.paste(m.crop((0,0,390,min(m.height,H))),(1560,120))
c.save(f'shots/preview-{n}.jpg',quality=86); print('preview',f'shots/preview-{n}.jpg')
EOF
done
rm -f _h.html _m.html
