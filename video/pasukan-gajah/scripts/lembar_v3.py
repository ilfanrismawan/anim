from PIL import Image, ImageDraw, ImageFont
Q="D:/Anim/video/pasukan-gajah/qa/"; t=lambda s,f:f"{Q}tmp_{s}/{s}_{f:04d}.png"; k=lambda n:f"{Q}v3/k_{n}.png"
L=[(t('A',1),"0 dtk · BARU"),(t('A',75),"1,3 · BARU"),(t('A',240),"4 · BARU"),(t('S02',240),"4–7 · diperbaiki"),(k('S03a'),"7 · lama"),(k('S03b'),"9 · lama"),
(t('B1',5),"10 · BARU"),(t('B1',150),"12,5 · BARU"),(t('B2',100),"14 · BARU"),(t('B3',144),"17 · BARU"),(k('S04'),"17–18,5 · lama"),(k('S05'),"18,5–22 · lama"),
(k('S06A'),"22–24,5 · lama"),(k('S06Bb'),"24,5–28 · lama"),(t('C',150),"28–31 · BARU"),(k('S07'),"31–33,5 · lama"),(t('D1',108),"33,5 · BARU"),(t('D2',174),"35–38 · BARU")]
W,H,g,b=367,652,10,40; im=Image.new("RGB",(6*(W+g)+g,3*(H+b+g)+g),(18,18,18)); d=ImageDraw.Draw(im); f=ImageFont.truetype("arialbd.ttf",23)
for i,(p,s) in enumerate(L):
    x,y=g+i%6*(W+g),g+i//6*(H+b+g); d.text((x+4,y+6),f"{i+1}.  {s}",font=f,fill=(255,190,90) if "BARU" in s else (215,215,215)); im.paste(Image.open(p).convert("RGB").resize((W,H)),(x,y+b))
im.save(Q+"lembar_v3.png")
