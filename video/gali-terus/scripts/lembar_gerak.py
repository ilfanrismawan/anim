import sys; from PIL import Image, ImageDraw; from pathlib import Path
Q=Path(__file__).resolve().parents[1]/"qa"; ids=sys.argv[2:]; w,h=190,338; S=Image.new("RGB",(len(ids)*(w+5),4*(h+3)+14),"white"); d=ImageDraw.Draw(S)
for i,s in enumerate(ids):
    d.text((i*(w+5)+3,1),s,fill="black")
    for j in range(4):
        p=Q/"gerak"/f"{s}_{j}.png"
        if p.exists(): S.paste(Image.open(p).convert("RGB").resize((w,h)),(i*(w+5),14+j*(h+3)))
S.save(Q/sys.argv[1])
