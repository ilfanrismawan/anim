"""Subtitle Indonesia dari waktu Whisper VO final -> postproduction/capcut_handoff/subtitle_id_{chunks,words}.srt"""
import re
from pathlib import Path
A=Path(__file__).resolve().parents[1]
P="""0 .48 Di kampung|.48 .85 ini,|1.12 2.62 dilarang menyalakan api|2.62 3.70 dekat pohon beringin tua|3.70 4.44 pada saat|4.44 5.45 malam tahun baru.
5.80 6.86 Jangan dinyalakan!|7.24 7.94 Aku masih belum|7.94 8.50 mau mati!
8.90 10.24 Jule selalu paling|10.24 10.76 nekat.|11.15 11.92 Tapi malam itu,|12.32 13.02 kenekatannya|13.02 14.06 membawa petaka|14.06 15.60 kepada dua temannya.
15.92 16.62 Halah,|16.82 17.45 mitos.|17.94 18.30 Sep,|18.54 18.98 berani nggak?|19.46 20.20 Cekés!|20.58 21.15 Udah.
21.75 22.12 Tuh,|22.42 23.44 nggak ada apa-apa,|23.56 23.80 Bel.|24.24 25.40 Kamu tuh orangnya|25.40 26.62 penakut banget.
26.70 27.05 Eh,|27.36 28.20 kedengaran nggak,|28.84 30.08 ada suara langkah kaki.|30.70 31.40 Tapi itu bukan|31.40 32.54 suara kembang api.
32.92 33.90 Mereka pun lari,|34.24 35.10 tapi Abel Gehu|35.10 36.15 tiba-tiba berhenti.|36.56 37.20 Katanya,|37.42 38.68 ada yang pegang tengkuknya.
39.08 40.42 Aku nggak lihat sih,|41.08 42.26 tapi aku dengar,|42.80 43.32 si dia|43.32 45.14 sebut-sebut namaku.
45.52 47.20 Mereka lari secepat mungkin,|47.50 48.72 tapi suara langkah kaki|48.72 50.00 semakin mendekat.
50.38 51.35 Abel pingsan,|51.62 52.38 sedang tangannya|52.38 54.02 berada di mulutnya.
55.92 57.43 الذُّرَةُ لَا تُرِيدُ الزَّوَاجَ
57.80 58.70 Apa katanya?|59.03 59.92 Nggak tahu.|60.30 61.80 Ada yang pegang tengkukku!
62.10 64.02 INNAMAA SYUDUDUU!!
64.38 65.70 Itu aku!|66.08 66.60 Terus tadi yang|66.60 67.28 pegang kakiku|67.28 67.92 siapa, ha?
68.24 69.60 Semua api mengecil.|69.94 71.26 Akar beringin bangkit,|71.44 72.96 membentuk sosok tinggi|72.96 74.26 bermata kosong.
74.54 75.98 Matikan apinya!|76.26 77.36 Matikan!|77.68 78.32 Sosok itu|78.32 79.44 melongo|79.44 80.33 ke Abel Gehu.
80.65 81.68 Tangan Abel Gehu pun|81.68 83.08 nggak bisa bergerak,|83.38 83.88 ujungnya|83.88 85.20 menyala abangku|85.20 85.72 semongko.
86.02 86.50 Jule,|86.63 87.31 lari!|87.56 88.12 Jule!|88.40 88.88 Jul—|89.17 90.33 Mulut Abel Gehu|90.33 91.36 tetap menjerit,|91.62 92.75 tapi suaranya hilang.
92.96 94.12 Jurignya mencoba|94.12 95.80 memakan teman si Jule.|96.12 97.45 Balikin temanku!
97.78 98.50 Tepat pukul|98.50 99.80 00:00,|99.82 101.46 kembang api meledak,|101.46 102.72 dan Asep Stum pun|102.72 103.67 berteriak:
103.98 104.95 Sini kamu!|105.28 106.56 Aku aduin kamu|106.56 107.62 sama bapakku!|107.96 109.38 Bapakku tentara!|109.70 110.42 Tapi kan kamu|110.42 111.30 yatim.
111.63 112.86 Untungnya si jurig|112.86 114.34 mantap itu nggak dengar,|114.60 115.94 dia pergi sambil bilang:|116.24 117.60 Dasar tukang ngadu!
117.96 119.42 Malam tahun baru selesai,|119.76 120.54 dan malam itu pun|120.54 121.80 kembali normal.|122.30 123.12 Trio bandel pun|123.12 124.76 menikmati sisa malamnya|124.76 126.00 dengan ngemukbang|126.00 126.60 batu nisan."""
C=[(float(x.split(" ",2)[0]),float(x.split(" ",2)[1]),x.split(" ",2)[2]) for b in P.splitlines() for x in b.split("|")]
huruf=lambda w:max(2,len(re.sub(r"[\u064b-\u0652\W]","",w)))
K=[]
for a,b,s in C:
    if a in(55.92,62.10): K.append((a,b,s+("\nAdz-dzuratu laa turiiduz-zawaaj" if a==55.92 else ""))); continue
    w=s.split(); n=sum(map(huruf,w)); t=a
    for i,q in enumerate(w): z=b if i==len(w)-1 else t+(b-a)*huruf(q)/n; K.append((t,z,q)); t=z
C=[(a,b,s+("\nAdz-dzuratu laa turiiduz-zawaaj" if a==55.92 else "")) for a,b,s in C]
tc=lambda x:(lambda m:f"{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}")(round(x*1000))
O=A/"postproduction/capcut_handoff"
for nama,X in (("chunks",C),("words",K)):
    assert all(a<b for a,b,_ in X) and all(p[1]<=q[0]+1e-6 for p,q in zip(X,X[1:])) and X[-1][1]<=126.77,nama
    (O/f"subtitle_id_{nama}.srt").write_text("\n".join(f"{i}\n{tc(a)} --> {tc(b)}\n{s}\n" for i,(a,b,s) in enumerate(X,1)),encoding="utf8",newline="\n")
print(len(C),"potongan",len(K),"kata, tersingkat",round(min(b-a for a,b,_ in K),2))
