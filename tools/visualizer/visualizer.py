"""Render video visualizer 9:16 60 fps dari audio (GPU, OpenGL). Butuh: numpy, pillow, moderngl, ffmpeg.
  python visualizer.py crooked audio.wav keluar.mp4            video penuh
  python visualizer.py macabre audio.mp3 --foto 10,45 keluar   frame contoh keluar_10.png, ...
  opsi: --potong 20,30 (detik awal,akhir)"""
import argparse, subprocess, sys, time
from pathlib import Path
import numpy as np, moderngl
from analisis import analisis, SR, NB, NW
W, H, FPS = 1080, 1920, 60; SINI = Path(__file__).parent
VERT = "#version 330\nin vec2 v; out vec2 uv; void main(){uv=v*.5+.5; gl_Position=vec4(v,0,1);}"
KECIL = """#version 330
uniform sampler2D a; uniform vec2 px; in vec2 uv; out vec4 O; void main(){vec3 c=vec3(0); for(int i=0;i<4;i++)for(int j=0;j<4;j++) c+=min(texture(a,uv+(vec2(i,j)-1.5)*px).rgb,4.); c/=16.; float l=max(c.r,max(c.g,c.b)); O=vec4(c*smoothstep(.22,.95,l),1);}"""
BLUR = """#version 330
uniform sampler2D a; uniform vec2 d; in vec2 uv; out vec4 O; void main(){vec3 c=vec3(0);float s=0.;for(int i=-12;i<=12;i++){float w=exp(-float(i*i)/50.);c+=w*texture(a,uv+d*float(i)).rgb;s+=w;}O=vec4(c/s,1);}"""
SINAR = """#version 330
uniform sampler2D a; uniform vec2 pusat; uniform float batas; in vec2 uv; out vec4 O; void main(){vec3 c=vec3(0);vec2 s=(uv-pusat)*.82/40.;float w=1.,j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5);vec2 q=uv-s*j;for(int i=0;i<40;i++){c+=texture(a,q).rgb*w*smoothstep(batas+.03,batas,length((q-pusat)*vec2(2.,3.5556)));w*=.965;q-=s;}O=vec4(c/20.,1);}"""
AKHIR = """#version 330
uniform sampler2D a,b1,b2,sn; uniform float t,pudar,ab; uniform vec3 ws; uniform float ks; in vec2 uv; out vec4 O;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec2 u=vec2(uv.x,1.-uv.y),k=u-.5;vec2 o=k*dot(k,k)*ab;vec3 c=vec3(texture(a,u+o).r,texture(a,u).g,texture(a,u-o).b);
c+=texture(b1,u).rgb*.42+texture(b2,u).rgb*.55+texture(sn,u).rgb*ws*ks; c*=1.-.62*smoothstep(.22,.78,length(k*vec2(1.05,.92)));
c*=pudar; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.05)); float g=h(gl_FragCoord.xy+fract(t*7.13)*917.)+h(gl_FragCoord.yx+fract(t*3.77)*613.)-1.; O=vec4(c+g*(.014+.012*(1.-c.g)),1);}"""
NV12 = """#version 330
uniform sampler2D a; out vec4 O; void main(){ivec2 p=ivec2(gl_FragCoord.xy);int H=textureSize(a,0).y; // RGB -> NV12 BT.709 terbatas, di GPU
if(p.y<H){O=vec4((16.+219.*dot(texelFetch(a,p,0).rgb,vec3(.2126,.7152,.0722)))/255.);return;}
ivec2 q=ivec2(p.x/2*2,(p.y-H)*2);vec3 c=(texelFetch(a,q,0).rgb+texelFetch(a,q+ivec2(1,0),0).rgb+texelFetch(a,q+ivec2(0,1),0).rgb+texelFetch(a,q+ivec2(1),0).rgb)*.25;float y=dot(c,vec3(.2126,.7152,.0722));
O=vec4((128.+224.*(p.x%2==0?(c.b-y)/1.8556:(c.r-y)/1.5748))/255.);}"""
GAYA = {"crooked": dict(pusat=(.5, .5 + .42 / 3.5556), ws=(.75, .80, .58), ks=.32, ab=.006, batas=1.0), "macabre": dict(pusat=(.5, .5 + .62 / 3.5556), ws=(1., .74, .52), ks=.80, ab=.005, batas=.80)}

def bising(n=1024):
    r = np.random.default_rng(13); fx = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(fx, fx)); k[0, 0] = 1
    z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * k ** -1.75 * (k > 1.5) * np.exp(-(k / 260) ** 2)).real; z = np.argsort(np.argsort(z.ravel())).reshape(n, n) / n**2
    return (z * .8 + .1).astype("f4")

def main():
    A = argparse.ArgumentParser(); A.add_argument("gaya", choices=GAYA); A.add_argument("audio"); A.add_argument("keluar"); A.add_argument("--foto"); A.add_argument("--potong"); a = A.parse_args()
    D = analisis(a.audio, FPS); G = GAYA[a.gaya]; c = moderngl.create_standalone_context(); vb = c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4"))
    def prog(fs): p = c.program(vertex_shader=VERT, fragment_shader=fs); return p, c.vertex_array(p, [(vb, "2f", "v")])
    def tuj(w, h): x = c.texture((w, h), 4, dtype="f2"); x.repeat_x = x.repeat_y = False; return x, c.framebuffer([x])
    P, V = prog((SINI / "umum.glsl").read_text("utf8") + "\n#line 1\n" + (SINI / f"{a.gaya}.glsl").read_text("utf8")); K, KV = prog(KECIL); L, LV = prog(BLUR); R, RV = prog(SINAR); F, FV = prog(AKHIR); Y, YV = prog(NV12); fy = c.framebuffer([c.renderbuffer((W, H * 3 // 2), 1)])
    def isi(p, **k):
        for n, v in k.items():
            if n in p: p[n].value = v
    tx, fb = tuj(W, H); q = (W // 4, H // 4); s = (W // 12, H // 12); (k0, f0), (k1, f1), (k2, f2), (m0, g0), (m1, g1), (sn, fs) = tuj(*q), tuj(*q), tuj(*q), tuj(*s), tuj(*s), tuj(*q)
    ak = c.texture((W, H), 4); fa = c.framebuffer([ak]); ts = c.texture((NB, 1), 1, dtype="f4"); tw = c.texture((NW, 1), 1, dtype="f4"); tb = c.texture((1024, 1024), 1, bising().tobytes(), dtype="f4"); tb.build_mipmaps(); tb.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); tb.anisotropy = 4
    for x in (ts, tw): x.repeat_x = x.repeat_y = False
    isi(P, res=(W, H), spek=0, wave=1, bising=2); isi(K, a=0, px=(1 / W, 1 / H)); isi(L, a=0); isi(R, a=0, pusat=G["pusat"], batas=G["batas"]); isi(F, a=0, b1=1, b2=2, sn=3, ws=G["ws"], ks=G["ks"], ab=G["ab"])
    def blur(x, f, dx, dy): f.use(); x.use(0); L["d"].value = (dx, dy); LV.render()
    def gambar(i):
        ts.write(D["spek"][i].tobytes()); tw.write(D["wave"][i].tobytes()); ts.use(0); tw.use(1); tb.use(2)
        isi(P, t=i / FPS, akhir=i / D["n"], **{k: float(D[k][i]) for k in ("keras", "bass", "mid", "tinggi", "hentak", "ket", "energi")}); fb.use(); V.render()
        f0.use(); tx.use(0); KV.render(); blur(k0, f1, 1 / q[0], 0); blur(k1, f2, 0, 1 / q[1]); blur(k2, g0, 1.6 / s[0], 0); blur(m0, g1, 0, 1.6 / s[1]); fs.use(); k0.use(0); RV.render()
        fa.use(); tx.use(0); k2.use(1); m1.use(2); sn.use(3); x = i / FPS; sisa = (D["n"] - 1 - i) / FPS; isi(F, t=x, pudar=min(1, .25 + x / .8) * min(1, sisa / 1.5)); FV.render()
    if a.foto:
        from PIL import Image
        for x in a.foto.split(","):
            gambar(min(int(float(x) * FPS), D["n"] - 1)); Image.frombytes("RGBA", (W, H), fa.read(components=4)).convert("RGB").save(f"{a.keluar}_{x}.png")
        return
    i0, i1 = [int(float(x) * FPS) for x in a.potong.split(",")] if a.potong else (0, D["n"]); i1 = min(i1, D["n"])
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "nv12", "-color_range", "tv", "-colorspace", "bt709", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(i0 / FPS), "-t", str((i1 - i0) / FPS), "-i", a.audio, "-map", "0:v", "-map", "1:a:0", "-map_metadata", "-1",
        "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-maxrate", "26M", "-bufsize", "52M", "-aq-mode", "3", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", a.keluar], stdin=subprocess.PIPE)
    pbo = [c.buffer(reserve=W * H * 3 // 2) for _ in range(3)]; t0 = time.time()
    for j, i in enumerate(range(i0, i1)):
        if j >= 3: ff.stdin.write(pbo[j % 3].read())
        gambar(i); fy.use(); ak.use(0); YV.render(); fy.read_into(pbo[j % 3], components=1, alignment=1)
        if j % 600 == 599: print(f"{j + 1}/{i1 - i0} frame, {(j + 1) / (time.time() - t0):.1f} fps", flush=True)
    n = i1 - i0
    for j in range(max(0, n - 3), n): ff.stdin.write(pbo[j % 3].read())
    ff.stdin.close(); sys.exit(ff.wait())
main()
