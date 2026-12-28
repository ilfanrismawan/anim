"""VO PEMANDU (edge-tts) + timing kata -> vo_pemandu.wav, scripts/timing.json.
Kalau VO asli sudah direkam: ganti timing.json dari alignment Whisper, lalu jalankan ulang subtitle/render."""
import asyncio, json, re, subprocess, sys, pathlib
import numpy as np, edge_tts
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from naskah import NASKAH
sys.stdout.reconfigure(encoding="utf-8")
R = pathlib.Path(__file__).resolve().parents[1]; SR = 44100
async def ucap(i, teks):
    v, rate, pitch = "id-ID-ArdiNeural", "+20%", "-2Hz"
    if i == "09": v, rate, pitch = "ar-SA-HamedNeural", "-5%", "-12Hz"
    if i == "14": rate, pitch = "-8%", "+22Hz"
    ucapan = teks.replace("INNAMAA SYUDUDUU!!", "Innamaa syududuuu!").replace("kek ", "kék ")
    buf, w = b"", []
    async for c in edge_tts.Communicate(ucapan, v, rate=rate, pitch=pitch, boundary="WordBoundary").stream():
        if c["type"] == "audio": buf += c["data"]
        elif c["type"] == "WordBoundary": w.append((c["offset"]/1e7, (c["offset"]+c["duration"])/1e7, c["text"]))
    p = subprocess.run(["ffmpeg","-v","error","-i","-","-f","f32le","-ac","1","-ar",str(SR),"-"], input=buf, capture_output=True, check=True)
    return i, np.frombuffer(p.stdout, "<f4"), w
async def main():
    sem = asyncio.Semaphore(6)
    async def satu(i, t):
        async with sem: return await ucap(i, t)
    hasil = await asyncio.gather(*[satu(i, " ".join(v for v, _ in seg)) for i, _, seg in NASKAH])
    t, trek, out = 0.0, [], []
    hr = lambda s: len(re.sub(r"[^\w]", "", s))
    for (i, jeda, seg), (_, x, w) in zip(NASKAH, hasil):
        a0, z0 = max(0, w[0][0]-.02), w[-1][1]+.06
        x = x[int(a0*SR):int(z0*SR)].copy(); n = int(.012*SR); x[:n] *= np.linspace(0,1,n); x[-n:] *= np.linspace(1,0,n)
        trek += [(t, x)]
        # batas potongan: posisi huruf kumulatif di deretan kata TTS
        kum = np.cumsum([hr(k[2]) for k in w]); tot = kum[-1]; pjg = [hr(v) for v, _ in seg]; s = 0; ps = []; j = 0
        for q, ((v, sub), L) in enumerate(zip(seg, pjg)):
            s += L; k = len(w)-1 if q == len(seg)-1 else int(np.argmin(abs(kum/tot - s/sum(pjg))))
            k = max(k, j); ps.append(dict(a=round(t+w[j][0]-a0,3), z=round(t+w[k][1]-a0,3), vo=v, sub=sub)); j = min(k+1, len(w)-1)
        out.append(dict(id=i, a=round(t,3), z=round(t+len(x)/SR,3), seg=ps)); t += len(x)/SR + jeda
    y = np.zeros(int(t*SR)+1, "f4")
    for a, x in trek: k = int(a*SR); y[k:k+len(x)] += x
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af","loudnorm=I=-16:TP=-1.5","-ar","48000",str(R/"postproduction/capcut_handoff/vo_pemandu_TTS.wav")], input=y.tobytes(), check=True)
    (R/"scripts/timing.json").write_text(json.dumps(dict(durasi=round(t,3), baris=out), ensure_ascii=False, indent=1), "utf8")
    for o in out: print(o["id"], f'{o["a"]:6.2f}-{o["z"]:6.2f} {o["a"]/t*100:3.0f}%', " | ".join(f'{p["a"]:.2f} {p["vo"][:22]}' for p in o["seg"]))
    print("durasi", round(t,2))
asyncio.run(main())
