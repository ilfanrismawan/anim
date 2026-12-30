"""Subtitle Indonesia dari waktu Whisper vo.mp3 (scripts/whisper.json) -> postproduction/capcut_handoff/subtitle_id_{chunks,words}.srt. python scripts/buat_subtitle.py
Waktu potongan = waktu kata VO, awal/akhir kalimat dirapikan ke batas hening; waktu per kata di dalam potongan dibagi menurut panjang huruf.
"josjis" memakai waktu efek suaranya (JOSJIS, dipakai juga oleh tempel_sfx.py)."""
import re
import sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]
JOSJIS = (4.935, 7.21, 15.34, 31.04, 57.73); PANJANG = .52
P = """0 .70 Jangan pernah|.70 1.42 scroll TikTok|1.42 2.18 pakai pantat,|2.36 3.02 kalau nggak mau|3.02 3.72 kesurupan|3.72 4.92 siluman mie ayam.
5.46 6.30 Ini yang dialami|6.30 7.12 Deyan Bonteng.
7.76 8.80 Deyan Bonteng nekat,|9.14 10.26 soalnya jempolnya|10.26 11.44 lagi liburan ke Garut.
11.98 13.36 Baru tiga kali geser,|13.68 14.40 ada ceker|14.40 15.32 keluar dari HP.
15.86 16.34 Silumannya|16.34 17.50 masuk lewat telinga,|17.88 18.28 sandalnya|18.28 19.27 dilepas dulu.
19.72 21.42 اَلسَّلَامُ عَلَيْكُمْ as-salāmu ʿalaykum
21.89 22.68 Tiap ngomong,|22.86 23.92 yang keluar mie.|24.40 25.71 Keringatnya jadi kuah.
26.15 27.16 Teman-teman KKN-nya|27.30 27.78 panik,|28.13 28.54 terus...|28.54 29.79 pesan satu,|30.10 31.01 nggak pakai sawi.
31.59 32.22 Malamnya,|32.45 33.77 lampu posko mati.|34.16 35.59 Deyan Bonteng melayang,|35.82 36.94 matanya merah.
37.34 39.08 INNAMAA SYUDUDUU!!
39.48 39.98 Sambalnya...|39.98 40.98 dicampur|40.98 41.74 atau dipisah?
42.26 43.26 Warga nyoba ngusir|43.26 43.89 pakai garam,|44.22 44.96 tapi kuahnya|44.96 46.32 malah makin enak.
46.70 47.75 Jadi Pak Wowo nanya,|48.18 49.59 "Kamu itu maunya apa?"
49.96 51.54 Silumannya ngeluarin struk.|51.99 52.60 Ternyata,|52.60 53.76 pas scroll tadi,|53.76 54.66 pantat Deyan|54.66 55.51 mencet checkout:|55.82 56.69 empat puluh mangkok,|56.90 57.69 bayar di tempat.
58.27 59.09 Masalahnya,|59.34 60.30 nagih Deyan Bonteng|60.30 61.28 itu lebih susah|61.28 62.31 dari ngusir siluman.
62.75 63.41 Kata Deyan,|63.67 64.90 "Pakai uang kamu dulu."
65.34 66.23 Besoknya,|66.43 67.06 silumannya|67.06 67.78 yang kesurupan|67.78 68.55 Deyan Bonteng."""
ARAB = re.compile(r"[\u0600-\u06ff]")
huruf = lambda w: max(2, len(re.sub(r"\W", "", w)))  # noqa: E731


def susun():
    C = [(float(a), float(b), s) for brs in P.splitlines() for x in brs.split("|") for a, b, s in [x.split(" ", 2)]]
    C = sorted(C + [(t, t + PANJANG, "josjis") for t in JOSJIS])
    K = []
    for a, b, s in C:
        if ARAB.search(s): K.append((a, b, s)); continue      # kartu Arab utuh: tulisan asli lalu cara baca
        w = s.split(); n = sum(map(huruf, w)); t = a
        for i, q in enumerate(w):
            z = b if i == len(w) - 1 else t + (b - a) * huruf(q) / n
            K.append((t, z, q)); t = z
    return C, K


def tc(x):
    m = round(x * 1000); return f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); C, K = susun()
    O = A / "postproduction/capcut_handoff"; O.mkdir(parents=True, exist_ok=True)
    dua = lambda s: s.replace(" as-", "\nas-") if ARAB.search(s) else s  # noqa: E731
    for nama, X in (("chunks", C), ("words", K)):
        assert all(a < b for a, b, _ in X) and X[-1][1] <= 68.68, nama
        for p, q in zip(X, X[1:]): assert p[1] <= q[0] + 1e-6, ("bertumpuk", p, q)
        (O / f"subtitle_id_{nama}.srt").write_text("\n".join(f"{i}\n{tc(a)} --> {tc(b)}\n{dua(s)}\n" for i, (a, b, s) in enumerate(X, 1)), encoding="utf8", newline="\n")
    nas = " ".join(r.split("|")[4].strip() for r in (A / "script_vo.md").read_text(encoding="utf8").splitlines() if re.match(r"\| \d+ \|", r)).split()
    isi = " ".join(s.replace(" as-salāmu ʿalaykum", "") for _, _, s in C if s != "josjis").split()
    if nas != isi: sys.exit("GAGAL: beda dengan script_vo.md: " + str([x for x in zip(nas, isi) if x[0] != x[1]][:5]))
    print(f"LOLOS {len(C)} potongan, {len(K)} kata, tersingkat {min(b - a for a, b, _ in K):.2f} dtk per kata")
