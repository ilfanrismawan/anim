"""Melukis makeup wajah & softlens. python scripts/paint_sundel_textures.py"""
import math,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from sundel_face import eye,brow,lip
OUT=Path(__file__).resolve().parents[1]/"assets/sundel_baddie/textures"; N=2048; W=.44
P=lambda x,z:((x/W+.5)*N,(.5-z/W)*N)
px=lambda m:m/W*N
img=Image.new("RGB",(N,N),(206,192,198))
def lay(color,draw,blur=0.,alpha=1.,mirror=True):
    global img
    m=Image.new("L",(N,N),0); d=ImageDraw.Draw(m)
    for s in ((1,-1) if mirror else (1,)): draw(d,s)
    if blur: m=m.filter(ImageFilter.GaussianBlur(px(blur)))
    img=Image.composite(Image.new("RGB",(N,N),color),img,m.point(lambda v:int(v*alpha)))
def ell(x,z,rx,rz):
    def f(d,s): a=P(s*x-rx,z+rz);b=P(s*x+rx,z-rz); d.ellipse([*a,*b],fill=255)
    return f
def poly(pts): return lambda d,s:d.polygon([P(s*x,z) for x,z in pts],fill=255)
S=[i/40 for i in range(41)]
# contour, blush, highlighter
lay((150,112,126),poly([(.150,-.035),(.060,-.085),(.070,-.100),(.150,-.075)]),.011,.75)
lay((150,112,126),poly([(.16,.06),(.105,.13),(.16,.17),(.20,.08)]),.016,.6)
lay((150,112,126),poly([(.13,-.11),(.04,-.185),(.05,-.21),(.15,-.16)]),.011,.6)
lay((168,126,138),poly([(.010,.035),(.014,.035),(.014,-.045),(.010,-.045)]),.0035,.65)
lay((186,104,122),ell(.104,-.052,.030,.014),.012,.65)
lay((250,243,250),poly([(.085,-.034),(.140,-.008),(.140,-.020),(.090,-.046)]),.006,.75)
lay((250,243,250),ell(0,-.008,.0035,.030),.003,.7,False)
lay((250,243,250),ell(0,-.077,.007,.004),.002,.6,False)
# smokey eye
up=[(eye(s)[0],eye(s)[1]) for s in S]; lo=[(eye(s)[0],eye(s)[2]) for s in S]
lay((112,34,52),poly([(.018,-.012)]+[(x+.004*i/40,z+.020+.004*i/40) for i,(x,z) in enumerate(up)]+[(.136,.044),(.112,.0)]),.007,.85)
lay((46,12,24),poly([(.020,-.014)]+[(x,z+.009+.004*i/40) for i,(x,z) in enumerate(up)]+[(.134,.036),(.110,.002)]),.004,.92)
lay((62,18,32),poly(lo+[(x,z-.009) for x,z in lo[::-1]]),.0042,.85)
lay((246,236,244),ell(.092,.051,.020,.004),.0035,.5)
lay((250,243,250),ell(.023,-.016,.004,.004),.0025,.8)
# siren liner + wing
lay((10,6,9),poly([(.012,-.0215)]+[(x,z+.0025+.005*i/40) for i,(x,z) in enumerate(up)]+[(.139,.037),(.110,.004)]+up[::-1]),.0006)
lay((14,8,11),poly(lo+[(x,z-.0022) for x,z in lo[::-1]]),.0006,.9)
# maskara luntur
def tears(d,s):
    r=random.Random(7+s)
    for f,L,w in ((.22,.040,.0016),(.45,.088,.0026),(.66,.062,.0019),(.80,.030,.0014)):
        x,_,z=eye(f); ph=r.random()*6; n=60
        for i in range(n):
            t=i/n; xx=x+.0022*math.sin(t*5+ph)+.006*t*(f-.2); zz=z-L*t; ww=w*(1-.55*t)*(1+.2*math.sin(t*17+ph))
            a=P(s*xx-ww,zz+ww*1.6);b=P(s*xx+ww,zz-ww*1.6); d.ellipse([*a,*b],fill=int(235*(1-.5*t)))
        a=P(s*xx-w*.9,zz+w*1.3);b=P(s*xx+w*.9,zz-w*1.3); d.ellipse([*a,*b],fill=190)
lay((60,42,54),tears,.0028,.45); lay((18,12,17),tears,.0005,.88)
# liner bibir dibuat sebagai mesh (ikut shape key), bukan dicat
# retak tipis di ujung bibir & pelipis
def crack(x,z,ang,L,seed):
    def f(d,s):
        r=random.Random(seed+s); 
        def go(x,z,a,L,w,dep):
            n=9
            for i in range(n):
                a2=a+r.uniform(-.45,.45); nx=x+math.cos(a2)*L/n; nz=z+math.sin(a2)*L/n
                d.line([P(s*x,z),P(s*nx,nz)],fill=255,width=max(1,int(px(w*(1-i/n*.8))))); x,z=nx,nz
                if dep and i in(3,6): go(x,z,a+r.choice((-.9,.9)),L*.35,w*.6,dep-1)
        go(x,z,ang,L,.0017,1)
    return f
lay((84,52,70),crack(.041,-.097,.55,.046,3),.0005,.85)
d=ImageDraw.Draw(img); a=P(.061-.0019,-.056);b=P(.061+.0019,-.0598); d.ellipse([*a,*b],fill=(44,20,30))
img.save(OUT/"sundel_face.png")
# softlens: 1.0 UV = 0.10 m
M=1024; e=Image.new("RGB",(M,M),(226,214,214)); d=ImageDraw.Draw(e); c=M/2
def ring(r,col): d.ellipse([c-r,c-r,c+r,c+r],fill=col)
r=random.Random(5)
for i in range(46):                                    # urat halus
    a=r.random()*6.28; R=480
    p=[(c+math.cos(a+r.uniform(-.06,.06))*q,c+math.sin(a+r.uniform(-.06,.06))*q) for q in range(R,185,-40)]
    d.line(p,fill=(196,150,154),width=3)
ring(176,(22,16,24)); ring(162,(128,138,150))
for i in range(260):
    a=r.random()*6.28; q0=r.uniform(50,80);q1=r.uniform(115,160); v=r.randint(150,240)
    d.line([(c+math.cos(a)*q0,c+math.sin(a)*q0),(c+math.cos(a)*q1,c+math.sin(a)*q1)],fill=(v-12,v-2,v+8 if v<247 else 255),width=4)
ring(47,(120,40,52)); ring(38,(4,3,5))
e.filter(ImageFilter.GaussianBlur(1.6)).save(OUT/"sundel_softlens.png")
print("ok")
