"""Subtitle Indonesia dari waktu rekaman -> postproduction/capcut_handoff/."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R/'scripts'), str(R.parent/'tools/post')]
from waktu_vo import DUR, kata
from kit import Proyek
# satu baris = satu potongan ucapan; jumlah kata sama dengan ucapan VO
BARIS = '''Ibu ngelarang kamu nikah,|"Langkahi dulu mayat Ibu!"|Ya udah,|sekarang kamu tinggal melangkah|ke jenjang lebih serius.
Kakek belum mati,|tapi warisannya udah|kamu pakai DP motor.|Begitu motornya datang,|kakeknya kamu tabrak.
Kata dokter,|umur Ayah tinggal seminggu lagi.|Kamu ngamuk,|soalnya katering tahlilannya|udah kamu pesan buat besok.
Istrimu minta cerai.|Kamu malu jadi duda cerai,|jadi kamu pilih|duda ditinggal mati.
Dokter bilang,|"Maaf, istri Bapak meninggal."|Kamu peluk dokternya,|"Makasih, Dok.|Sisanya saya transfer."
Arwah istrimu datang tiap malam,|"Kenapa kamu bunuh aku?"|Kamu bunuh lagi.|Berisik.
Di pemakaman mertua,|kamu nangis paling kenceng.|Soalnya yang mati baru satu.
Pas mau dikubur,|mayatnya bangun,|"Saya masih hidup!"|Kamu pukul pakai sekop.|Enak aja,|udah capek gali.
Seorang kanibul itu|paling susah lupa sama mantan.|Tiap buka kulkas,|ketemu lagi.
Restoran kanibul|ulasannya bintang lima semua.|Yang ngasih bintang satu|udah dimasak.
Kamu kabur dari kanibul.|Dia ngejar sambil marah,|"Jangan lari!|Nanti dagingnya alot!"
Pembunuh nyuruh milih,|kamu atau temanmu yang mati.|Dia belum selesai ngomong,|temanmu udah kamu dorong.'''.replace('\n','|').split('|')
K = kata(); i = 0; out = []
for b in BARIS:
    w = b.split(); k = K[i:i+len(w)]; i += len(w)
    out.append((' '.join(f"@{q['mulai']:.2f} {x}" for x, q in zip(w, k)), round(k[-1]['selesai'], 2)))
assert [q['kata'].lower().strip('!.') for q in K[i:]] == ['keprok', 'atuh'], K[i:]
a, c, z = K[i]['mulai'], K[i+1]['mulai'], K[i+1]['selesai']
out.append((f"@{a:.2f} TEPUK @{(a+c)/2+.04:.2f} TANGAN @{c:.2f} DONG!!!", round(min(z, DUR), 2)))
Proyek(R, 'vo.mp3', DUR, 'langkahidulu').subtitle(out)
