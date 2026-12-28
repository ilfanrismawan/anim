import sys; from PIL import Image, ImageDraw; from pathlib import Path
Q=Path(__file__).resolve().parents[1]/"qa"; ids=sys.argv[2:]; w,h=270,480; k=min(7,len(ids)); b=-(-len(ids)//k)
S=Image.new("RGB",(k*(w+4),b*(h+18)),"white"); d=ImageDraw.Draw(S)
for i,s in enumerate(ids):
    p=Q/"shots"/f"{s}.png"; x,y=(i%k)*(w+4),(i//k)*(h+18); d.text((x+4,y+3),s,fill="black")
    if p.exists():
        im=Image.open(p).convert("RGB"); m=sum(im.resize((20,20)).convert("L").tobytes())/400
        if m<8: print("GELAP",s,round(m,1))
        S.paste(im.resize((w,h)),(x,y+16)); d.line([(x,y+16+h*.70),(x+w,y+16+h*.70)],fill=(255,60,60)) if "-g" in sys.argv[1] else None
S.save(Q/sys.argv[1].replace("-g",""))
