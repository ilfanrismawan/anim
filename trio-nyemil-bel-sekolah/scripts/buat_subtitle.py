"""Subtitle Indonesia dari waktu Whisper vo.mp3 -> postproduction/capcut_handoff/subtitle_id_{chunks,words}.srt. python scripts/buat_subtitle.py
Waktu potongan = waktu kata VO; waktu per kata di dalam potongan dibagi menurut panjang huruf."""
import re
import sys
from pathlib import Path
A = Path(__file__).resolve().parents[1]
P = """0 .88 Jangan pernah|.88 1.56 kamu makan|1.56 2.24 bel sekolah,|2.44 3.32 meskipun pengen|3.32 4.32 cepat-cepat pulang.
4.55 5.12 Jule,|5.44 6.00 Asep Stum,|6.36 7.30 sama Abel Gehu|7.30 8.48 menghabiskan bel sekolah|8.48 9.38 hingga tersisa|9.38 10.44 bautnya doang.
10.80 11.64 Besoknya,|12.02 12.78 di kepala mereka|12.78 14.26 tumbuh kepala sekolah.
14.50 15.34 Selain itu|15.62 16.82 tiap Jule nyerocos,|17.02 18.08 bunyinya bel masuk.
18.20 19.32 Tiap Asep Stum|19.32 20.14 ketawa-ketawa,|20.14 21.16 bel istirahat.
21.40 22.24 Tapi tiap|22.24 23.34 Abel Gehu kentut,|23.62 24.88 bunyinya bel pulang.
25.20 25.98 Masalahnya,|26.38 27.68 Abel Gehu belum|27.68 28.62 sarapan power bank,|28.65 29.60 kentutnya jadi|29.60 30.36 mengeras.
30.48 31.32 Perutnya|31.32 32.12 makin membesar,|32.36 33.14 sekelas berebut|33.14 33.94 oksigen untuk|33.94 34.86 menghirup kentut|34.86 35.50 Abel Gehu.
35.78 37.60 INNAMAA SYUDUDUU!!
38.10 39.36 Asep Stum pun iba|39.36 40.42 melihat teman-temannya.
40.84 41.76 Jule nyerocos,|42.10 43.24 "Heh, kalian ini|43.24 43.98 apa-apaan".
44.28 45.64 Tiga bel bunyi bareng.|45.92 46.92 Satu sekolah masuk,|47.34 47.78 jajan,|48.04 48.66 sama pulang.
49.04 50.40 Kepala sekolah mau mengeluarkan|50.40 51.80 ketiga anak bandel itu,|52.16 53.38 tapi di data sekolah,|53.60 54.48 mereka anak yang|54.48 55.64 paling berprestasi|55.64 56.88 dalam hal adu ayam,|56.95 58.58 jadinya kepala sekolah|58.58 60.20 susah buat mengeluarkan mereka.
60.64 61.80 اَلْمِمْحَاةُ لَا|61.80 63.70 تُحِبُّ يَوْمَ الِاثْنَيْنِ
64.06 65.06 Pelajaran yang bisa kita|65.06 65.88 petik hari ini,|66.22 66.94 janganlah kamu|66.94 67.80 scroll TikTok|67.80 68.86 menggunakan pantat|68.86 70.00 karena bisa jadi|70.00 70.84 di situ ada|70.84 72.00 siluman mie ayam."""
C = []
for brs in P.splitlines():
    for x in brs.split("|"):
        a, b, s = x.split(" ", 2)
        C.append((float(a), float(b), s))
huruf = lambda w: max(2, len(re.sub(r"[\u064b-\u0652\W]", "", w)))  # noqa: E731
K = []
for a, b, s in C:
    w = s.split(); n = sum(map(huruf, w)); t = a
    for i, q in enumerate(w):
        z = b if i == len(w) - 1 else t + (b - a) * huruf(q) / n
        K.append((t, z, q)); t = z
def tc(x):
    m = round(x * 1000); return f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}"
O = A / "postproduction/capcut_handoff"; O.mkdir(parents=True, exist_ok=True)
for nama, X in (("chunks", C), ("words", K)):
    assert all(a < b for a, b, _ in X) and all(p[1] <= q[0] + 1e-6 for p, q in zip(X, X[1:])) and X[-1][1] <= 72.28
    (O / f"subtitle_id_{nama}.srt").write_text("\n".join(f"{i}\n{tc(a)} --> {tc(b)}\n{s}\n" for i, (a, b, s) in enumerate(X, 1)), encoding="utf8", newline="\n")
nas = " ".join(r.split("|")[4].strip() for r in (A / "script_vo.md").read_text(encoding="utf8").splitlines() if re.match(r"\| \d+ \|", r))
sys.stdout.reconfigure(encoding="utf-8")
if nas.split() != [k[2] for k in K]:
    sys.exit("GAGAL: subtitle tidak sama dengan kolom Subtitle di script_vo.md: " + str([(a, b[2]) for a, b in zip(nas.split(), K) if a != b[2]][:5]))
print(f"LOLOS {len(C)} potongan, {len(K)} kata, tersingkat {min(b - a for a, b, _ in K):.2f} dtk per kata")
