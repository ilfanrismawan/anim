"""Ubah rekaman suara asli menjadi data latih LoRA VoxCPM2.

  python tools/suara_lora/siapkan.py            # baca Assets/suara-pemilik/vo, tulis hasil/lora_suara
Rekaman boleh satu file panjang atau beberapa file (wav/m4a/mp3/ogg/flac). Baca naskah_rekam.txt per baris,
jeda +-1,5 dtk antarbaris. Salah baca? Diam sebentar, ulangi barisnya: ulangan terakhir yang dipakai.
File buatan ElevenLabs/AI (bertanda C2PA) ditolak.
"""
import argparse, difflib, hashlib, json, random, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

AKAR = Path(__file__).resolve().parents[2]
SR = 44100
JEDA = 0.55          # dtk hening yang dianggap batas potongan
EKST = {".wav", ".m4a", ".mp3", ".ogg", ".opus", ".flac", ".aac"}


def norm(t):
    return re.sub(r"[^a-z]", "", t.lower().replace("nyah", "nya"))


def baca(f, sr):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def buatan_ai(f):
    b = f.read_bytes()
    return b"trainedAlgorithmicMedia" in b or bool(re.search(rb"(?i)eleven ?labs", b)) or "elevenlabs" in f.name.lower()


def potong(x):
    """Kembalikan daftar (awal, akhir) detik yang berisi suara, dan lantai derau (dB)."""
    n = SR // 50
    e = 20 * np.log10(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-7)
    derau, keras = np.percentile(e, 5), np.percentile(e, 95)
    ambang = max(derau + 8, keras - 38)
    seg = []
    for i in np.flatnonzero(e > ambang):
        if seg and (i - seg[-1][1]) / 50 < JEDA:
            seg[-1][1] = i + 1
        else:
            seg.append([i, i + 1])
    return [(a / 50, b / 50) for a, b in seg if b - a >= 10], derau, keras


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--rekaman", type=Path, default=AKAR / "Assets/suara-pemilik/vo")
    p.add_argument("--naskah", type=Path, default=Path(__file__).with_name("naskah_rekam.txt"))
    p.add_argument("--keluar", type=Path, default=AKAR / "hasil/lora_suara")
    p.add_argument("--min-skor", type=float, default=0.62, help="kemiripan minimum ucapan dengan naskah")
    a = p.parse_args()
    baris = [b.strip() for b in a.naskah.read_text(encoding="utf-8").splitlines() if b.strip() and not b.startswith("#")]
    files = sorted(f for f in a.rekaman.rglob("*") if f.suffix.lower() in EKST) if a.rekaman.is_dir() else []
    ai = [f for f in files if buatan_ai(f)]
    for f in ai:
        print(f"DITOLAK (buatan AI): {f.name}")
    files = [f for f in files if f not in ai]
    if not files:
        sys.exit(f"Belum ada rekaman asli di {a.rekaman}")

    from faster_whisper import WhisperModel
    model = None
    (a.keluar / "wav").mkdir(parents=True, exist_ok=True)
    simpan = a.keluar / "transkrip_cache.json"
    cache = json.loads(simpan.read_text(encoding="utf-8")) if simpan.exists() else {}
    hasil, asing = {}, []
    for f in files:
        x = baca(f, SR)
        seg, derau, keras = potong(x)
        clip = int((np.abs(x) > 0.999).sum())
        print(f"{f.name}: {len(x) / SR:.0f} dtk, {len(seg)} potongan, derau {derau:.0f} dB, suara {keras:.0f} dB"
              + ("  <- BISING, cari ruangan lebih sepi" if keras - derau < 35 else "")
              + (f"  <- PECAH ({clip} sampel), jauhkan mikrofon" if clip > 20 else ""))
        kunci = hashlib.md5(f.read_bytes()).hexdigest() + f"_{JEDA}"
        if kunci not in cache:
            model = model or WhisperModel("small", device="cpu", compute_type="int8")
            x16 = baca(f, 16000)
            # satu kali baca untuk seluruh file (jauh lebih cepat), lalu kata dibagi ke potongan menurut waktunya
            kata = [[] for _ in seg]
            for s in model.transcribe(x16, language="id", beam_size=1, word_timestamps=True, condition_on_previous_text=False)[0]:
                for w in s.words:
                    t = (w.start + w.end) / 2
                    kata[min(range(len(seg)), key=lambda n: max(seg[n][0] - t, t - seg[n][1], 0))].append(w.word)
            cache[kunci] = ["".join(k) if k else " ".join(s.text for s in model.transcribe(
                x16[int(max(0, s0 - .1) * 16000):int((s1 + .2) * 16000)], language="id", beam_size=1)[0])
                for k, (s0, s1) in zip(kata, seg)]
            simpan.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
        tr, n = cache[kunci], len(seg)
        # Pembagian terbaik untuk seluruh file: satu baris boleh terdiri dari 1-4 potongan (jeda koma),
        # potongan di luar naskah (batuk, salah baca) dilewati, bukan ikut disambung.
        nilai, langkah = [0.0] * (n + 1), [None] * n
        for i in range(n - 1, -1, -1):
            nilai[i] = nilai[i + 1]
            for j in range(i, min(i + 4, n)):
                if seg[j][1] - seg[i][0] > 28:
                    break
                u = norm("".join(tr[i:j + 1]))
                s, k = max((difflib.SequenceMatcher(None, u, norm(b), autojunk=False).ratio(), -k) for k, b in enumerate(baris))
                if s >= a.min_skor and s - a.min_skor + nilai[j + 1] > nilai[i]:
                    nilai[i], langkah[i] = s - a.min_skor + nilai[j + 1], (s, -k, j)
        i = 0
        while i < n:
            if langkah[i] is None:
                asing.append((f.name, seg[i], tr[i].strip(), 0.0))
                i += 1
                continue
            s, k, j = langkah[i]
            if k not in hasil or s >= hasil[k][0] - 0.12:   # ulangan terakhir menang kecuali jauh lebih buruk
                y = x[int(max(0, seg[i][0] - .08) * SR):int((seg[j][1] + .2) * SR)].copy()
                hasil[k] = (s, y, " ".join(tr[i:j + 1]).strip(), f.name, seg[i][0])
            i = j + 1

    for w in (a.keluar / "wav").glob("*.wav"):
        w.unlink()
    data = []
    for k in sorted(hasil):
        s, y, ucap, nama, t = hasil[k]
        aktif = np.abs(y) > np.abs(y).max() * 0.05
        y *= min(0.1 / np.sqrt((y[aktif] ** 2).mean()), 0.89 / np.abs(y).max())
        m = int(.01 * SR); y[:m] *= np.linspace(0, 1, m); y[-m:] *= np.linspace(1, 0, m)
        rel = f"wav/{k + 1:03d}.wav"
        with wave.open(str(a.keluar / rel), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        data.append(dict(audio=rel, text=baris[k], duration=round(len(y) / SR, 3), _s=s, _u=ucap, _f=nama, _t=t))
    acak = random.Random(7)
    panjang = [d for d in data if d["duration"] >= 3]
    val = acak.sample(panjang, 4) if len(panjang) >= 30 else []
    latih = [d for d in data if d not in val]
    for d in latih:                                          # 40% diberi contoh suara lain (saran panduan: 30-50%)
        calon = [r for r in latih if r is not d and r["duration"] >= 3]
        if calon and acak.random() < 0.4:
            r = acak.choice(calon)
            d["ref_audio"], d["ref_duration"] = r["audio"], r["duration"]
    for nama, isi in (("train.jsonl", latih), ("val.jsonl", val)):
        (a.keluar / nama).write_text("".join(json.dumps({k: v for k, v in d.items() if k[0] != "_"}, ensure_ascii=False) + "\n"
                                             for d in isi), encoding="utf-8")
    if panjang:
        ref = min(panjang, key=lambda d: (abs(d["duration"] - 9), -d["_s"]))
        (a.keluar / "acuan.json").write_text(json.dumps({"audio": ref["audio"], "text": ref["text"]}, ensure_ascii=False), encoding="utf-8")
    total = sum(d["duration"] for d in data) / 60
    L = [f"# Laporan data LoRA\n\n{len(data)}/{len(baris)} baris, {total:.1f} menit (latih {len(latih)}, uji {len(val)}).\n",
         "Dengarkan dulu baris bertanda CEK: ucapan harus sama persis dengan teks.\n", "| No | Skor | Teks naskah | Terdengar Whisper | Asal |", "|---|---|---|---|---|"]
    L += [f"| {d['audio'][4:7]} | {d['_s']:.2f}{' **CEK**' if d['_s'] < .8 else ''} | {d['text']} | {d['_u']} | {d['_f']} {d['_t']:.0f} dtk |" for d in data]
    L += ["\n## Baris yang belum terekam\n"] + [f"- {k + 1:03d} {b}" for k, b in enumerate(baris) if k not in hasil]
    L += ["\n## Potongan yang tidak cocok dengan naskah (tidak dipakai)\n"] + [f"- {n} {t[0]:.1f} dtk: {u}" for n, t, u, _ in asing]
    (a.keluar / "laporan.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"\n{len(data)}/{len(baris)} baris jadi, {total:.1f} menit. Baca {a.keluar / 'laporan.md'}")
    if total < 5:
        print("BELUM CUKUP: targetnya 5-10 menit. Rekam baris yang belum ada.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
