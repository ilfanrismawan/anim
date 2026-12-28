"""BGM + SFX + VO asli + subtitle kata per kata untuk video Jule. Jalankan setelah align.py."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R.parents[1] / "tools/post"))
from kit import N, SR, T, TAU, pita, debam, desir, klik, retak, noise
import horor; from horor import Horor, rek, ruang
L = {l["id"]: l for l in json.loads((R / "src/jule/words.json").read_text("utf8"))}
w = lambda i, k=0: L[i]["words"][k][1]
D = json.loads((R / "src/jule/durasi.json").read_text("utf8"))["D"]; O = R / "out/jule_v2"; O.mkdir(parents=True, exist_ok=True)

# ---------------- VO: rekaman asli, apa adanya (hanya disamakan level)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(R / "out/jule_v2/voice over.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, "<f4").astype(float); vo = np.zeros(int(D * SR) + 1); vo[:min(len(x), len(vo))] = x[:len(vo)]
vo = vo / np.sqrt((vo[np.abs(vo) > .02] ** 2).mean()) * .16

# ---------------- musik (horor gelap) & SFX (rekaman asli)
m, s = Horor(D), Horor(D); aj, ju = w("j", 17), w("j", 25)
m.bed(0, aj - .1, 1, denyut=False); m.bed(ju, D, 1, denyut=True)
t, k = aj + .05, 0
while t < ju - .1:                                             # ajeb-ajeb versi gelap, 138 bpm (ketukan = lampu)
    m.tendang(t, .34); m.bas(t + .217, 38 if k % 8 < 4 else 34, .2, .2); m.desis(t + .217, .05)
    if k % 2: m.senar(t, .06)
    m.kotak(t, [62, 65, 69, 68][k % 4], .05, .16, -.3); t += .4348; k += 1
def S(t, x, g, pan=0., basah=False): s.bunyi(max(0, t), x, g, pan, basah)
def r(nama, d=1., a=0., n=1., **kw):                           # potong hening di depan rekaman
    x = horor._muat(nama); y = np.abs(x[int(a * SR):]); q = np.argmax(y > .12 * y.max()) / SR
    return rek(nama, a + max(0, q - .015), d, nada_=n, **kw)
for q in (.02, .62, 1.2, 1.82): S(q, r("keripik", .45, q * 2), .20, .2)          # nyemil
for q in (w("a", 3), w("a", 4) + .1, w("a", 6) + .1): S(q, r("saklar", .12), .16, -.3)
S(w("a", 7) - .1, r("motor", 1.3, 0, .62), .17, .3)                                # mesin stum
S(w("b", 0) - .9, desir(.8, 250, 2400, .9), .10)
S(w("b", 3), r("alarm", .9), .13); S(w("b", 2), r("jam", .9), .15)
for i in range(4): S(w("b", 8) + i * .14 + .12, ruang(r("pukul", .5, 0, 1.2 + i * .12), .5, .25), .24, (-1) ** i * .4)
S(w("b", 12), r("dengung_listrik", 1.2), .16); S(w("b", 14) + .1, r("dengung_listrik", .8, 0, 1.4), .12)
LIFT = w("x", 4) + .1                                                               # kalimat Arab: makan nasi + ayam, lalu terbang
S(w("x", 0) - .12, r("koin", .6), .16, -.3); S(w("x", 0) - .05, r("pukul", .4, 0, 1.4), .14, -.3)
for q in (w("x", 1) + .12, w("x", 3) + .08): S(q, r("keripik", .4, q % 5), .26, .2)
S(w("x", 2), r("koin", .5, 2, 1.5), .12, -.4)
S(LIFT, r("petir", 1.5, 0, 1.3), .16); S(LIFT, desir(1.4, 300, 3500, .5), .16); S(LIFT + 1.0, r("pukul", .4, 0, .9), .10, -.5)
S(w("c", 5) + .42, r("pukul", .6, 0, .8), .34); S(w("c", 7) - .1, r("kertas", .6), .16)
S(w("d", 2) + .62, ruang(r("pukul", .6, 0, .7), .6, .3), .26); S(w("d", 2) + .6, r("jaket", .7), .15)
S(w("d", 6), r("gelembung", .35, 1), .2, .3)
for q in (w("d", 4), w("d", 9) + .5, L["d"]["end"] + .1): S(q, r("ngorok", 1.3, q % 7), .11)
S(w("e", 1), r("serangga", 3.1), .10, -.3); S(w("e", 6), r("jam", w("e", 9) - w("e", 6) + .2), .22); S(w("e", 9) + .1, r("alarm", .75), .12)
s.dengung(w("e", 10), T0 := w("f", 0) + 1, 55, .01, .09); S(w("e", 13), r("dengung_listrik", 1.9, 0, .7), .12)
Y0, Y1 = w("y", 0), w("y", 1)                                                       # INNAMAA SYUDUDUU: kucing kaget lalu sujud
S(Y0 - .08, r("kucing", 1.1), .26, -.3); S(Y0 - .05, ruang(r("petir", 1.4, 0, .7), .8, .3), .30); S(Y0 - .1, desir(.35, 400, 3000, .3), .14)
S(Y1 + .05, ruang(r("pukul", .6, 0, .6), .6, .3), .34, -.2); S(Y1, desir(.5, 2400, 200, .4), .12); S(L["y"]["end"] + .1, desir(.6, 300, 2200, .6), .10)
S(w("f", 0) + .2, desir(.8, 200, 1800, .9), .10); S(T0 + .05, r("gelembung", 3, 4), .10)
for q in (T0 + .2, T0 + 1.0): S(q, ruang(r("jantung", .8), .7, .4), .24)
S(w("f", 5) - .1, r("saklar", .3), .28); S(w("g", 1), r("kertas", .4, 3), .13); S(w("g", 3) + .1, r("pukul", .6, 0, 1.4), .22); S(w("g", 4) + .42, ruang(r("toa", .9), .8, .3), .17)
S(w("h", 0) - .7, desir(.85, 250, 2600, .9), .10); s.dengung(w("h", 3), w("h", 9), 73.4, .02, .09); S(w("h", 4), r("angin", 1.8, 5, 1.5), .16)
S(w("h", 9) - .05, r("ketel", .0 + .5, 30), .05); S(w("h", 9), r("pintu", .5, 0, 1.5), .22); S(w("h", 9) + .12, r("gelembung", .6, 9), .18)
S(w("h", 13) - .1, ruang(r("petir", 1.6, 0, .55), 1, .3), .40)                      # raungan
for i in range(7): S(w("h", 17) - .2 + i * .075, r("pukul", .35, 0, .8 + i * .09), .22, (-1) ** i * .5)
S(w("i", 0) - .2, desir(.7, 300, 2600, .8), .10); S(w("i", 1) - .05, r("ayam_jago", 1.5), .15, .3)
S(w("i", 4), r("pukul", .5, 0, .7), .24); S(w("i", 7) - .05, N(desir(.5, 200, 2600, .3)), .22)
x = T(2.6); S(w("i", 7), N(pita(noise(2.6), 120, 2600) * (.6 + .4 * pita(noise(2.6), 1, 9) / .02 * .02)) * np.minimum(1, (2.6 - x) / .5), .06)
for i in range(3): S(w("i", 9) + .12 + i * .1, r("pukul", .4, 0, 1.0 + i * .2), .22, (i - 1) * .5)
for q in np.arange(np.ceil((w("i", 12)) * 3) / 3, w("i", 17) + .5, 1 / 3): S(q, r("saklar", .09, 0, 1.15 if round(q * 3) % 2 else .95), .26)
S(w("i", 15) - .1, r("motor", 2.6), .20, -.2); S(w("i", 16) + .25, r("klakson", .5), .12)
S(w("j", 0) - .15, r("saklar", .2), .18); S(w("j", 3), r("angin", 1.3, 9, 1.4), .13); S(w("j", 9), r("pensil", .6), .13)
for q in (0, .42, .83): S(w("j", 12) + q, N(klik(3800, .08, 60) + pita(noise(.08), 3000, 9000) * .6), .13)
S(w("j", 13) + .05, ruang(retak(.4, 30), .5, .3), .16); S(w("j", 16) + .1, r("tawa", 1.0), .12, .2)
S(aj - .15, desir(.6, 2400, 180, .4), .16); S(ju, r("pintu", .4, 0, .8), .12); S(w("j", 27), r("jantung", 1.5), .2)
S(w("j", 32) - .1, r("kertas", .7, 2), .22); S(w("j", 33) + .18, ruang(r("pukul", .6, 0, .8), .5, .3), .38); S(w("j", 35), r("pensil", .7, 3), .18)
S(w("k", 0) - .3, desir(.6, 300, 2000, .5), .11); S(w("k", 3), r("pukul", .5, 0, 1), .24); S(w("k", 7) - .05, r("pintu", .8, 0, .8), .2)
for q in np.arange(w("k", 10), w("k", 13) + .2, .4545): S(q, r("pintu", .4, 2, 1.5), .15)
S(w("k", 10), r("kertas", 1.2, 8), .1); S(w("k", 15) + .33, ruang(r("pukul", .7, 0, .55), .7, .35), .36); S(w("k", 15) + .58, r("pukul", .5, 0, 1), .28)
S(w("k", 18) - .1, r("koin", .9), .17)
S(w("l", 0) - .2, r("angin", 3.2, 20), .14); S(w("l", 4), r("koin", .7, 3), .18); S(w("l", 5), r("dengung_listrik", 1.1), .12)
S(w("l", 7), r("tuang", D - w("l", 7) - .1, 1), .10); S(w("l", 7), N(pita(noise(D - w("l", 7) - .02), 1500, 9000)), .035); S(w("l", 8) + .12, r("petir", 1.9), .42)
for q in (w("l", 8) + 1.1, ): S(q, r("keripik", .5, 4), .18)

n = len(vo); mus, sfx = m.hasil()[:, :n], s.hasil(1.0, .18)[:, :n]
env = np.sqrt(np.maximum(0, np.convolve(vo ** 2, np.ones(4410) / 4410, "same"))); duck = 1 - .5 * np.clip(env / .08, 0, 1)
duck = np.convolve(duck, np.ones(6615) / 6615, "same"); mus = mus * duck * 1.15; sfx = sfx * (1 - .25 * np.clip(env / .08, 0, 1))
e = np.ones(n); e[:int(.02 * SR)] = np.linspace(0, 1, int(.02 * SR)); e[-int(.05 * SR):] = np.linspace(1, 0, int(.05 * SR))
def simpan(x, nama, lufs):
    raw = (np.tanh(x * e * 1.1) / 1.1).T.astype("<f4").tobytes(); src = ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-"]
    q = subprocess.run(["ffmpeg", "-hide_banner", *src, "-af", "ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode(errors="ignore")
    I = float(q.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); g = lufs - I
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=2:release=60", "-c:a", "pcm_s16le", "-ar", "48000", str(O / nama)], input=raw, check=True); print(nama, round(I, 1), "->", lufs)
v2 = np.vstack([vo, vo])
simpan(v2 + mus + sfx, "jule_mix_lengkap.wav", -14); simpan(mus + sfx, "jule_bgm_sfx_tanpa_vo.wav", -20)

# ---------------- subtitle: Indonesia penuh, kata per kata
ARAB = "نَحْنُ نَأْكُلُ الرُّزَّ وَالدَّجَاجَةَ"
TEKS = dict(x="Nahnu na'kulur ruzza wad dajaajah!", y="INNAMAA SYUDUDUU!!", a="Jangan pernah kamu scroll TikTok sambil nyemilin ban stum.", b="Soalnya, di kondisi tertentu, tubuh manusia bisa mengalami perubahan fungsi menjadi perangkat canggih Iron Man.", c="Seperti yang dialami oleh seorang lelaki bernama Jule.", d="Malam itu, Jule tertidur dengan jarinya menempel pada ban stum.",
 e="Awalnya, tidak terjadi sesuatu yang aneh. Namun, tepat tengah malam, pusar Jule mulai mengeluarkan cahaya berwarna pink kecoklatan.", f="Beberapa saat kemudian, terdengar suara Pak Wowo dari dalam perutnya:", g="“Tolong, belikan saya speaker masjid.”",
 h="Anehnya, tubuh Jule terus menyerap energi kosmik hingga menyebabkan otak manusia berubah menjadi Godzilla jilid 2 di tujuh benua.", i="Keesokan paginya, Jule ditemukan terkapar dengan kondisi menyala abangku smongko, dengan kedua matanya berfungsi sebagai lampu sein motor.",
 j="Dikabarkan dari pihak Avatar the Legend of Aang_dan serta pemerintah setempat, mengalami kesulitan memutus hubungan dengan Markondah. Aliran bawah tanah pada tubuh Jule mengalami ajeb-ajeb. Sebab, setelah diperiksa, Jule ternyata sudah memiliki sertifikat resmi orowodol dari Pak Wowo.",
 k="Sementara pihak keluarga menolak membawa Jule ke rumah duka, karena biaya perbaikan engselnya tidak ditanggung BPJS, melainkan oleh Indihome.", l="Maka dari itu, segeralah beli tiang listrik sebelum hujan.")
jam = lambda t, p=",", d=1000: (lambda q: f"{q//d//3600:02d}:{q//d//60%60:02d}:{q//d%60:02d}{p}{q%d:0{len(str(d))-1}d}")(int(round(t * d)))
srt, ev = [], []
for i, l in L.items():
    if i == "x":   # kalimat Arab ditulis apa adanya (huruf Arab berharakat), satu baris utuh
        srt.append((l["start"], l["end"] + .25, ARAB)); ev.append(f"Dialogue: 0,{jam(l['start'], '.', 100)[1:]},{jam(l['end'] + .25, '.', 100)[1:]},Arab,,0,0,0,,{{\\pos(540,1430)\\fscx86\\fscy86\\t(0,120,\\fscx100\\fscy100)}}" + ARAB); continue
    ks = TEKS[i].split(); ws = l["words"]; assert len(ks) == len(ws), (i, len(ks), len(ws))
    grup, g = [], []
    for j, x in enumerate(ks):
        g.append(j)
        if len(g) == 3 or x[-1] in ".,:”" or sum(len(ks[q]) + 1 for q in g) + (len(ks[j + 1]) if j + 1 < len(ks) else 0) > 17: grup.append(g); g = []
    if g: grup.append(g)
    for gi, g in enumerate(grup):
        for q, j in enumerate(g):
            z = ws[j + 1][1] if j + 1 < len(ws) else ws[j][2] + .2
            if z - ws[j][2] > .45: z = ws[j][2] + .25
            srt.append((ws[j][1], z, ks[j].replace("_", " "))); teks = " ".join(("{\\c&H33D6FF&}" + ks[p].upper().replace("_", " ") + "{\\c&HFFFFFF&}") if p == j else ks[p].upper().replace("_", " ") for p in g)
            ev.append(f"Dialogue: 0,{jam(ws[j][1], '.', 100)[1:]},{jam(z, '.', 100)[1:]},Kata,,0,0,0,,{{\\pos(540,1430)" + ("\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)" if q == 0 else "") + "}" + teks)
(O / "jule_subtitle_per_kata.srt").write_text("\n".join(f"{n}\n{jam(a)} --> {jam(b)}\n{x}\n" for n, (a, b, x) in enumerate(srt, 1)), "utf8")
(O / "jule_subtitle.ass").write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kata,Arial Black,80,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,0,0,0,0,100,100,0,0,1,9,3,5,70,70,0,1
Style: Arab,Arial,92,&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,-1,0,0,0,100,100,0,0,1,8,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n", "utf-8-sig"); print("subtitle", len(srt), "kata; durasi", D)
