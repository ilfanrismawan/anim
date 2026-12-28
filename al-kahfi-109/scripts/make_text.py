"""Render teks Al-Kahfi 109 (shaping HarfBuzz lewat Edge headless) -> assets/line1-4.png"""
import subprocess, tempfile, os
from PIL import Image
L=["قُل لَّوْ كَانَ الْبَحْرُ مِدَادًا","لِّكَلِمَاتِ رَبِّي لَنَفِدَ الْبَحْرُ","قَبْلَ أَن تَنفَدَ كَلِمَاتُ رَبِّي","وَلَوْ جِئْنَا بِمِثْلِهِ مَدَدًا"]
W,H=2048,440
html="<meta charset=utf-8><style>*{margin:0}body{background:#000;width:2048px}div{height:440px;line-height:440px;width:2048px;text-align:center;color:#fff;font:230px/440px 'Times New Roman';white-space:nowrap;overflow:hidden}</style>"+"".join(f"<div dir=rtl lang=ar>{t}</div>" for t in L)
root=os.path.abspath("."); tmp=tempfile.mkdtemp()
p=os.path.join(tmp,"t.html"); open(p,"w",encoding="utf-8").write(html)
out=os.path.join(root,"qa","text_sheet.png")
subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe","--headless=new","--disable-gpu","--hide-scrollbars",f"--user-data-dir={tmp}\\u",f"--window-size={W},{H*4}",f"--screenshot={out}","file:///"+p.replace("\\","/")],timeout=60,check=True)
im=Image.open(out).convert("L"); print(im.size)
for i in range(4):
    c=im.crop((0,H*i,W,H*(i+1))); print(i+1,c.getbbox()); c.save(f"assets/line{i+1}.png")
