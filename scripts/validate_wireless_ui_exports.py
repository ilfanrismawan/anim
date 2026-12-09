"""Inspect actual RGBA pixels and make a QA contact sheet, without altering exports."""
from PIL import Image, ImageDraw, ImageFont, ImageChops
from pathlib import Path
import json,zipfile
root=Path('D:/Anim/Assets/WirelessChargingUI');png=root/'overlays';results=[]
for p in sorted(png.glob('*.png')):
    with Image.open(p) as im:
        im.load();rgba=im.convert('RGBA');a=rgba.getchannel('A');corners=[a.getpixel(pt) for pt in [(0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)]]
        results.append(dict(file=p.name,mode=im.mode,size=list(im.size),alpha_extrema=list(a.getextrema()),corner_alpha=corners,visible_bbox=a.getbbox(),pass_=im.mode=='RGBA' and a.getextrema()==(0,255) and not any(corners)))
idle=Image.open(png/'battery_idle.png').convert('RGB');active=Image.open(png/'battery_charging.png').convert('RGB')
state_diff=ImageChops.difference(idle,active).getbbox() is not None
report=dict(passed=len(results)==12 and all(r['pass_'] for r in results) and state_diff,overlays=results,icon_states_differ=state_diff,notes='Checks full image decode, RGBA, real alpha values, corner transparency and icon state difference. No claim of subtitle timing.')
(root/'alpha_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
sheet=Image.new('RGB',(1080,1060),'#0D1724');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf',22)
draw.text((28,18),'UI_CHARGE / 9 LABEL SCENE',font=font,fill='#F2F6F9')
for i,p in enumerate(sorted(png.glob('SC*_label.png'))):
    col=i%2;row=i//2;x=col*540;y=70+row*195
    draw.text((x+28,y),p.stem,font=font,fill='#A6B9C7')
    im=Image.open(p).convert('RGBA');im.thumbnail((540,160),Image.Resampling.LANCZOS);sheet.paste(im,(x,y+30),im)
sheet.save(root/'previews/ui_labels_contact_sheet.png')
if not report['passed']:raise SystemExit('RGBA export validation failed')
with zipfile.ZipFile(root/'ui_overlays_capcut.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(png.glob('*.png')):z.write(p,'overlays/'+p.name)
    for name in ['labels.json','README.md']:z.write(root/name,name)
print(json.dumps(dict(passed=report['passed'],overlays=len(results),icon_states_differ=state_diff,contact_sheet=str(root/'previews/ui_labels_contact_sheet.png'),zip=str(root/'ui_overlays_capcut.zip')),indent=2))
