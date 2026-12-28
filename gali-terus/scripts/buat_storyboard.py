"""Hasilkan storyboard.md + shot_plan.json dari data di bawah, sekaligus memeriksa waktu, safe zone, dan kebocoran punchline."""
import json, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R/"scripts")); import waktu_vo as W
FPS = 60; TOTAL = 88.346
K = "KUNCI"   # shot memuat benda rahasia -> wajib panggil kunci_vo
# id, mulai, adegan, set, ukuran, sudut, lensa, subjek, u, v, aturan, foreground, gerak kamera, gambar, ditahan/petunjuk, kunci, SFX
S = [
("S01",0,"galian","Halaman","MLS","low, dari bibir lubang (0,35 m)",28,"mata Bapak",.36,.67,"sepertiga kiri atas, look room ke anak di kanan","gundukan tanah gelap di bawah kiri","statis, getar kecil tiap sekop kena tanah","Malam. Frame 1: sekop Bapak sudah di tengah ayunan, tanah beterbangan. Anak berdiri di kanan dengan sekop kecil, menatap ke belakang Bapak.","Terpal biru gelap dan blur di latar, tertutup rapat.",K,"sekop ke tanah, jangkrik"),
("S02",3.46,"galian","Halaman","CU","eye level anak (0,95 m)",75,"mata Anak",.62,.66,"sepertiga kanan, melihat ke kiri (terpal di luar frame)","sekop kecil, blur","dolly-in pelan","Anak berhenti menggali, kepala miring, menunjuk ke luar frame. Wajah polos.","Yang ditunjuk tidak diperlihatkan.","","sekop berhenti"),
("S03",5.84,"galian","Halaman","MCU","low, dari dalam lubang",50,"mata Bapak",.37,.68,"sepertiga kiri, melihat ke anak di kanan","bibir lubang di bawah","statis","Bapak membeku, melirik terpal, lalu menatap anak: muka marah tepat di \"diam!\" (6,90).","Lirikannya mengarah ke luar frame.","","tarikan napas"),
("S04",7.56,"galian","Halaman","CU","rendah, setinggi karpet (0,45 m)",50,"ujung terpal / kaki",.60,.60,"sepertiga kanan, terpal jadi leading line","gundukan tanah blur","statis","Terpal masih tertutup 10 frame, lalu tersingkap di \"terus!\": karpet gulung dengan dua kaki pucat bersandal pink dan ujung daster koral.","REVEAL 7,72.",K,"terpal terseret, satu nada rendah"),
("S05",9.46,"galian","Halaman","WS","overhead 75 derajat",28,"Bapak di dalam lubang",.50,.60,"tengah/simetris: lubang jadi bingkai, deadpan","daun dan rumput di tepi","naik pelan","Dari atas: lubang persis seukuran karpet. Bapak menepuk tangan puas.","Daster koral terlihat jelas (setup untuk loak).",K,"sekop lanjut, angin"),
("S06",12.10,"loak","Loak","MS","eye level, 30 derajat ke dinding",40,"poster",.62,.66,"sepertiga kanan; Bapak di kiri menghadap poster","punggung Bapak di kiri","statis","Bapak menatap dinding kosong. Tepat di \"hilang\" poster ORANG HILANG menempel sekali pop.","Poster memperlihatkan daster koral. Rel baju di luar frame.",K,"kertas ditempel"),
("S07",14.46,"loak","Loak","MCU","sedikit low",65,"mata Polisi",.64,.67,"OTS: bahu Bapak kiri, Polisi kanan","bahu Bapak","dolly-in sangat pelan","Polisi menunduk sambil menjelaskan. Bahu Bapak diam saja, tidak ikut sedih.","Bapak tidak bereaksi.",K,"HT polisi kresek"),
("S08",17.30,"loak","Loak","MLS","eye level, agak kanan",35,"mata tukang loak",.36,.66,"tukang loak kiri, dua baju gelap kanan","tumpukan baju di meja","geser lateral ke arah baju","POV Bapak di lapak: tukang loak tersenyum ke arah kita, tangannya menunjuk baju di sebelahnya.","Dua baju gelap menutup daster.",K,"gantungan baju bergeser"),
("S09",19.22,"loak","Loak","CU","lurus, setinggi dada (1,3 m)",60,"daster koral",.50,.62,"tengah: objek tunggal harus terbaca","lengan tukang loak di tepi kiri","statis","Dua baju bergeser ke samping di \"rongsok\": daster koral bintik putih, label harga, sorot lampu menyala.","REVEAL 19,62.",K,"sret, lampu klik"),
("S10",20.44,"loak","Loak","ECU","eye level, lensa dekat",35,"mata Bapak",.50,.66,"tengah: konfrontasi, menatap lensa","tidak ada","crash zoom 0,25 dtk, lalu diam","INNAMAA: wajah Bapak kaget memenuhi frame, alis naik, cahaya sorot memantul.","Reaksi, tanpa benda baru.",K,"dentum rendah"),
("S11",22.68,"makam","Rumah malam","WS","high, dari sudut plafon",24,"Bapak duduk sendiri",.36,.52,"ruang negatif kanan: kursi kosong","kap lampu gantung blur di atas","statis","Bapak duduk sendirian di meja makan, dua kursi, satu kosong dengan celemek tergantung.","Kursi bercelemek dikenalkan (setup makan malam).","","jam dinding"),
("S12",24.38,"makam","Halaman","MCU","eye level",60,"mata Pacar",.64,.67,"sepertiga kanan, melihat Bapak di kiri","bahu Bapak","statis","Pacar (perempuan dewasa) tersenyum ke Bapak. Jepit bunga kuning dan cincin di tangan terlihat jelas.","Latar hanya pagar, tanah di luar frame. Setup jepit dan cincin.","","burung malam"),
("S13",26.29,"makam","Halaman","CU","high ringan",85,"buket",.40,.64,"sepertiga kiri; tangan Pacar masuk dari kanan","kelopak mawar dekat lensa","rack focus dari buket ke wajah Bapak","Bapak menyodorkan buket. Pacar mengulurkan tangan, tapi buketnya tidak dilepas.","Buket ternyata bukan untuk Pacar.","","kertas buket"),
("S14",28.80,"makam","Halaman","ECU","eye level",85,"mata Bapak",.38,.66,"sepertiga kiri, melirik ke kanan bawah","tepi buket blur","statis","Mata Bapak pelan-pelan melirik ke tanah.","Petunjuk: arah lirikan. Tanah belum ditunjukkan.","","hening sebentar"),
("S15",30.02,"makam","Halaman","WS","low (0,5 m)",35,"celah di antara dua tokoh / nisan",.50,.50,"tengah/simetris: foto keluarga deadpan","rumput dekat lensa","statis","Dua tokoh di kiri-kanan, rumput kosong di tengah sekejap (20 frame). Di \"tempat\" dua nisan AYAH dan IBU naik, lilin menyala.","REVEAL 30,36.",K,"batu bergeser, korek"),
("S16",31.22,"lemari","Rumah malam","MS","eye level",50,"kepala Bapak",.36,.67,"sepertiga kiri; dinding turus di kanan","kusen gorden blur","statis","Bapak menutup mata menghadap dinding, menghitung. Turus pertama ada di dinding.","Lemari hanya kelihatan tepinya, tertutup.",K,"hitungan bergumam"),
("S17",33.42,"lemari","Rumah malam","CU","3/4 ke dinding",85,"coretan turus",.60,.64,"sepertiga kanan, baris coretan jadi diagonal","tangan Bapak","geser turun mengikuti baris","Coretan hari bertambah baris demi baris, cahaya jendela berganti siang-malam.","Petunjuk: hitungannya sudah kebanyakan.",K,"kapur, detik jam dipercepat"),
("S18",35.48,"lemari","Rumah malam","MLS","lurus (1,0 m)",35,"celah pintu / wajah Pacar",.50,.52,"tengah/simetris: pintu jadi bingkai dalam bingkai","karpet","dolly-in pelan, berhenti di 37,56","Lemari tertutup diam 2 detik. Di \"nyariin\" kedua pintu terbuka: Pacar masih jongkok tersenyum, penuh sarang laba-laba.","REVEAL 37,56.",K,"engsel berderit"),
("S19",38.53,"bayi","Rumah sakit","MS","high ringan (2,0 m), dari sisi Bapak",40,"mata Bapak",.36,.67,"Bapak kiri, ranjang kuning kanan tengah","tidak ada","maju tipis","Bapak menghampiri ranjang yang tertutup selimut kuning. Monitor berdetak.","Selimut rapat, isi tidak kelihatan.",K,"bip monitor teratur"),
("S20",40.68,"bayi","Rumah sakit","CU","eye level",75,"mata Bapak",.38,.67,"sepertiga kiri, melihat ke dokter di kanan","tidak ada","statis","Bapak tersenyum penuh harap.","Senyum dibuat sebesar mungkin.",K,"bip"),
("S21",42.83,"bayi","Rumah sakit","MCU","sedikit low",65,"mata Dokter",.64,.67,"sepertiga kanan, membalas ke kiri","bahu Bapak","statis","Dokter menatap berkas, jeda, lalu menjawab datar. Tangan memegang ujung selimut.","Petunjuk: dokter tidak ikut tersenyum.",K,"bip melambat"),
("S22",45.06,"bayi","Rumah sakit","MLS","high (2,75 m), dari kaki ranjang",32,"ranjang",.50,.50,"tengah: ranjang memanjang ke kamera, dua tokoh mengapit","selimut di kaki ranjang","ikut naik tipis di akhir","Di \"selamat\" selimut tersingkap: jasad ibu dan bayi yang dibedong terbaring tenang, mata terpejam. Dua garis monitor jadi datar. 0,5 dtk kemudian arwah keduanya mulai keluar dari badan.","REVEAL 45,92. Jasad tidak dirender sebelum katanya. Tanpa darah.",K,"bip panjang"),
("S23",46.90,"bayi","Rumah sakit","MS","high (2,55 m), dari kaki ranjang",30,"wajah arwah ibu",.60,.73,"sepertiga kanan atas; arwah bayi di kiri, jasad di bawah","selimut di kaki ranjang","tilt up mengikuti arwah","Kalimat Arab bagian 1. Arwah ibu dan bayi melayang di atas jasadnya, masing-masing dengan lingkaran cahaya. Ibu tersenyum dan melambai, seperti di makam dan lemari.","Jasad dan arwah satu frame, tanpa darah.",K,"paduan suara jauh"),
("S24",50.30,"bayi","Rumah sakit","CU","lurus",50,"mata Bapak",.50,.67,"tengah: menatap lensa, komedi deadpan","tidak ada","dolly-in pelan","Kalimat Arab bagian 2. Bapak kaget, lalu wajahnya berubah jadi senyum tenang yang tidak pas.","Senyum dipasang manual setelah kunci_vo.",K,"lampu berkedip"),
("S25",52.76,"napas","Rumah sakit","MLS","eye level, dari kaki ranjang",32,"masker/wajah Kakek",.27,.60,"diagonal: Kakek kiri, alat napas kanan atas","pagar ranjang","statis","Kakek berbaring bermasker, pompa naik turun. Bapak memegang tangannya.","Stopkontak dan rak tertutup badan Bapak.",K,"pompa napas"),
("S26",55.62,"napas","Rumah sakit","CU","high ringan",75,"mata Bapak",.62,.66,"sepertiga kanan, menunduk ke kiri","tidak ada","statis","Bapak tampak tidak tega. Cahaya merah kecil dari bawah mulai mengenai dagunya.","Petunjuk: matanya melihat HP, bukan Kakek.",K,"pompa napas"),
("S27",56.88,"napas","Rumah sakit","ECU","POV menunduk",85,"layar HP",.50,.62,"tengah: layar tunggal harus terbaca","jempol Bapak","statis","Layar HP merah: baterai 2%.","Rak dan stopkontak di luar frame.",K,"notifikasi baterai"),
("S28",58.50,"napas","Rumah sakit","MCU","high (1,7 m)",45,"HP mengisi + stopkontak",.42,.62,"sepertiga kiri, kabel putih jadi leading line","sepatu Kakek blur","statis","Potong tepat di \"2%\": HP di rak mengisi 3%, charger di stopkontak, steker alat napas tergeletak. Pompa berhenti.","REVEAL 58,50, lewat potongan. HP digeser supaya stopkontak terlihat utuh.",K,"colokan masuk, pompa mati"),
("S29",59.42,"kopi","Rumah siang","CU","setinggi meja",85,"label toples",.42,.62,"sepertiga kiri","tangan Bapak menutup tutup merah","statis","Bapak menaruh toples penuh di meja. Label depan: TOPLES DAPUR.","Label belakang tidak kelihatan.",K,"kaca di kayu"),
("S30",61.44,"kopi","Rumah siang","MCU","eye level",50,"mata Tamu",.63,.67,"Tamu kanan, foto Kakek kiri di latar","ketupat blur","statis","Lebaran. Tamu menyeruput, lalu tertawa memuji. Foto Kakek di belakang tepat menghadap Tamu.","Petunjuk: foto Kakek.",K,"seruput, takbir jauh"),
("S31",64.88,"kopi","Rumah siang","MLS","eye level, 20 derajat",35,"mata Tamu",.22,.68,"tiga tokoh berjajar membentuk segitiga, toples di titik bawah tengah","cangkir di tepi meja","statis","Tamu, anak, dan Bapak sama-sama memegang dada dengan haru. Isi toples di depan mereka terus turun.","Petunjuk: isi toples menyusut. Label masih yang depan.",K,"sendok mengaduk"),
("S32",68.25,"kopi","Rumah siang","CU","setinggi meja",70,"label toples",.50,.47,"tengah: teks harus terbaca","cangkir kosong","statis","Toples berputar sendiri di \"lambung\": ABU KAKEK. Di latar blur, senyum Tamu hilang.","REVEAL 68,86.",K,"kaca berputar, cangkir jatuh"),
("S33",69.85,"makan","Rumah malam","MS","lurus",50,"mata Bapak",.50,.67,"tengah: deadpan menatap lensa","tudung saji mengilap di bawah tengah","statis","Bapak duduk rapi, garpu dan pisau tegak di tangan, lilin menyala.","Tudung saji tertutup.",K,"garpu berdenting"),
("S34",72.44,"makan","Rumah malam","MLS","OTS dari belakang kursi istri",28,"mata Bapak",.63,.67,"kursi bercelemek kiri depan, Bapak kanan jauh","sandaran kursi dan celemek","geser lateral pelan","Bapak masuk mengendap dengan muka bersalah. Dari belakang, kursi bercelemek terkesan ada orangnya.","Geser kamera pelan-pelan memperlihatkan kursinya kosong.",K,"langkah pelan, lantai berderit"),
("S35",74.82,"makan","Rumah malam","CU","high ringan",65,"tangan di tudung saji",.40,.60,"sepertiga kiri","api lilin blur","statis","Tangan Bapak menyentuh tudung saji lalu ditarik karena dingin. Lilin tinggal pendek.","Es baru terlihat setelah tudung dibuka.",K,"logam dingin, angin"),
("S36",76.34,"makan","Rumah malam","ECU","eye level",85,"mata Bapak",.62,.66,"sepertiga kanan, melirik kursi di kiri","tidak ada","statis","Bapak melirik ke arah kursi kosong, sudut bibir sedikit naik.","Petunjuk: tidak ada rasa kehilangan.","","jam berhenti"),
("S37",77.60,"makan","Rumah malam","CU","overhead 65 derajat",50,"isi piring",.45,.60,"piring sedikit kiri, tudung keluar ke kanan atas","tudung saji","statis","Di \"teriak-teriak\" tudung terangkat: jepit bunga kuning dan cincin di piring berhias kristal es.","REVEAL 78,20. Hanya benda, tanpa darah.",K,"tudung berdenting"),
("S38",79.24,"hutan","Hutan","WS","low (0,4 m)",24,"dua siluet berlentera",.40,.52,"sepertiga kiri, lead room ke kanan","semak dan jamur","mengikuti jalan mereka","Bapak dan psikopat berjalan ke kanan di antara pohon, hanya diterangi lentera.","Lubang di luar frame, sekop belum ada.",K,"ranting patah, burung hantu"),
("S39",81.95,"hutan","Hutan","CU","high ringan",75,"mata Bapak",.36,.67,"sepertiga kiri, melihat ke kanan","lentera blur di bawah","statis","Bapak menoleh takut, cahaya lentera bergoyang di wajahnya.","Ruang gelap di kanan.","","napas gemetar"),
("S40",83.32,"hutan","Hutan","MCU","low",35,"mata Psikopat",.64,.68,"sepertiga kanan, melihat ke Bapak di kiri","bahu Bapak","dolly-in pelan","Psikopat tersenyum ramah, kedua tangan di belakang punggung.","Petunjuk: tangan tersembunyi.",K,"hutan mendadak sunyi"),
("S41",85.32,"hutan","Hutan","WS","high (2,35 m), menunduk ke lubang",30,"mata Psikopat",.70,.73,"sepertiga kanan atas; Bapak di kiri, lubang memenuhi bawah frame","hamparan daun, lalu mulut lubang","maju tipis lalu mundur saat lubang terbuka","Psikopat dan Bapak berdiri di belakang hamparan daun; tangan psikopat masih di punggung. Di \"sendirian\" ia mengayunkan lengan dan menunjuk ke bawah dengan telunjuk, daun jatuh, dan terlihat lubang seukuran Bapak. Bapak kaget.","REVEAL 86,24: daun jatuh bersamaan dengan telunjuk. Sekop disimpan untuk S42.",K,"daun runtuh, tanah berguguran"),
("S42",87.10,"hutan","Hutan","MLS","low, dari bibir lubang (0,35 m)",28,"mata Bapak",.36,.67,"posisi sama dengan S01 supaya loop mulus","gundukan tanah gelap di bawah kiri","statis","Bapak sudah berdiri di dalam lubang sambil memegang sekop. Psikopat bertepuk tangan di kanan. Frame terakhir: Bapak mulai mengayun sekop.","Payoff: posisi istri di S01 kini jadi posisi Bapak.",K,"tepuk tangan satu orang"),
]
N = "id mulai adegan set ukuran sudut lensa subjek u v aturan foreground gerak gambar ditahan kunci sfx".split()
D = [dict(zip(N, s)) for s in S]; salah = []; catat = []
kata = json.loads((R/"postproduction/kata_whisper.json").read_text(encoding="utf-8"))["kata"]
GANTI = {"rongsok.": "rongsok.", "panty.": "panti.", "Doktor": "Dokter", "Ya,": "Yah,", "dilambung,": "di lambung.", "capek": "Capek", "ya": "ya", "%": "persen", "Inama": "INNAMAA", "shududu!": "SYUDUDUU!!", "ke": "ke"}
ARAB = ["خَلْفَ كُلِّ ابْتِسَامَةٍ هَادِئَةٍ،", "عَاصِفَةٌ تَنْتَظِرُ الْاِنْفِجَارَ."]
for i, d in enumerate(D):
    d["akhir"] = D[i+1]["mulai"] if i+1 < len(D) else TOTAL
    d["f0"], d["f1"] = round(d["mulai"]*FPS)+1, round(d["akhir"]*FPS); d["awal_shot"] = round((d["f0"]-1)/FPS, 4); d["frames"] = d["f1"]-d["f0"]+1
    d["kunci"] = bool(d["kunci"]); ws = [GANTI.get(w["kata"], w["kata"]) for w in kata if d["mulai"] < w["selesai"]-.05 <= d["akhir"] or (i == len(D)-1 and w["selesai"]-.05 > d["akhir"])]
    v = " ".join(ws)
    for a, b in (("ya tim", "yatim"), (" -", "-"), ("ke prok atuh!", "KEPROK ATUH!!"), ("istri mu", "istrimu"), ("2 persen", "2 persen."), ("keluarga Kamu", "keluarga, kamu"), ("jawab Kamu", "jawab, kamu")): v = v.replace(a, b)
    d["vo"] = {"S23": ARAB[0], "S24": ARAB[1]}.get(d["id"], v)
    m, e = W.ADEGAN[d["adegan"]]
    if not (m-.02 <= d["mulai"] and d["akhir"] <= e+.02): salah.append(f"{d['id']} keluar dari adegan {d['adegan']}")
    if not (.06 <= d["u"] <= .86 and .34 <= d["v"] <= .91): salah.append(f"{d['id']} subjek di luar safe zone")
    if d["frames"]/FPS < .9: salah.append(f"{d['id']} terlalu pendek")
    if i and D[i-1]["subjek"] == d["subjek"] and D[i-1]["ukuran"] == d["ukuran"]: salah.append(f"{d['id']} jump cut dengan {D[i-1]['id']}")
    if i and D[i-1]["f1"]+1 != d["f0"]: salah.append(f"{d['id']} frame tidak nyambung")
    if .45 < d["u"] < .55 and "tengah" not in d["aturan"]: salah.append(f"{d['id']} di tengah tanpa alasan")
rev = []
for a, ks in W.KUNCI.items():
    k = [x for x in ks if x[1] in ("reveal", "samar")][0]; t = k[4]; h = [d for d in D if d["mulai"] <= t+1e-6 < d["akhir"]][0]
    if not (h["kunci"] and "REVEAL" in h["ditahan"]): salah.append(f"reveal {a} jatuh di {h['id']} tanpa tanda REVEAL")
    if f"{t:.2f}".replace(".", ",") not in h["ditahan"]: salah.append(f"{h['id']} angka reveal beda dengan waktu_vo")
    if "REVEAL" in "".join(d["ditahan"] for d in D if d["adegan"] == a and d is not h): salah.append(f"{a} punya dua reveal")
    if h["akhir"]-t-k[5] < .5: salah.append(f"{h['id']} reveal ditahan <0,5 dtk")
    rev.append((a, h["id"], W.KATA[a][0], t, t-h["mulai"], h["akhir"]-t-k[5]))
n = lambda x: f"{x:.2f}".replace(".", ",")
kel = dict(ECU="dekat", CU="dekat", MCU="dekat", MS="sedang", MLS="sedang", FS="lebar", WS="lebar"); c = Counter(kel[d["ukuran"]] for d in D); L = len(D)
o = f"""# Storyboard: Gali Terus

Jalur B2 Hiburan (absurd / dark comedy), fiksi · 9:16 · 1080×1920 · 60 fps · Eevee · clay/stylized · 26 Des 2026.

- **Dikunci ke rekaman** `dark joke.mp3` ({n(TOTAL)} dtk = **{D[-1]['f1']} frame**). VO tidak diubah.
- **Scene sudah disusun** di `scenes/shot_Sxx.blend` lewat `scripts/shots.py` (1080×1920, 60 fps, 32 sampel, gambar tertanam). **Semua 42 shot sudah dianimasikan** (`scripts/anim.py`); lembar gerak: `qa/lembar_gerak_*.png`. **Belum ada render penuh.**
- **File ini dihasilkan** oleh `scripts/buat_storyboard.py` bersama `shot_plan.json`. Ubah di skrip, bukan di sini.
- {L} shot, rata-rata {n(TOTAL/L)} dtk; dekat {c['dekat']*100//L}%, sedang {c['sedang']*100//L}%, lebar {c['lebar']*100//L}%; lensa {sorted(set(d['lensa'] for d in D))}.
- Tanpa teks hook dan tanpa ajakan. Subtitle, SFX, dan musik di CapCut. Serah terima: MP4 per shot.
- Posisi subjek ditulis (x; y) layar, y dari bawah; arahkan dengan `compose_camera.aim_at_screen()`.

## Aturan reveal
Punchline tertutup sampai katanya terucap. Shot bertanda 🔒 memuat benda rahasia, jadi **wajib** memanggil `gt_api.kunci_vo(adegan, awal_shot)`. Shot tanpa 🔒 tidak boleh memuat benda itu di frame. `awal_shot` ada di `shot_plan.json`.

| Adegan | Shot | Kata | Reveal | Terlihat tertutup dulu | Ditahan di shot |
|---|---|---|---|---|---|
"""
for a, s, k, t, p, h in rev: o += f"| {a} | {s} | {k} | {n(t)} | {n(p)} dtk{' (reveal lewat potongan)' if p < .01 else ''} | {n(h)} dtk |\n"
o += "\n## Ringkasan\n| Shot | Detik | Frame | Lama | Set | Ukuran | VO |\n|---|---|---|---|---|---|---|\n"
for d in D: o += f"| {d['id']}{' 🔒' if d['kunci'] else ''} | {n(d['mulai'])}–{n(d['akhir'])} | {d['f0']}–{d['f1']} | {n(d['frames']/FPS)} | {d['set']} | {d['ukuran']} {d['lensa']}mm | {d['vo']} |\n"
o += "\n## Detail shot\n"; ad = None
JUDUL = dict(galian="1. Gali lubang", loak="2. Loak", makam="3. Bawa bunga", lemari="4. Petak umpet", bayi="5. Dokter", napas="6. Kakek", kopi="7. Kopi", makan="8. Makan malam", hutan="9. Hutan")
for d in D:
    if d["adegan"] != ad: ad = d["adegan"]; o += f"\n### {JUDUL[ad]}\n"
    o += f"\n**{d['id']}{' 🔒' if d['kunci'] else ''}** · {n(d['mulai'])}–{n(d['akhir'])} · {d['set']}\n- **Gambar:** {d['gambar']}\n- **Ditahan / petunjuk:** {d['ditahan']}\n- **Kamera:** {d['ukuran']}, {d['sudut']}, {d['lensa']}mm, {d['gerak']}. {d['subjek'][0].upper()+d['subjek'][1:]} di ({n(d['u'])}; {n(d['v'])}); {d['aturan']}. Foreground: {d['foreground']}.\n- **SFX:** {d['sfx']}.\n"
    if d["id"] == "S01": o += "- **Konflik frame 1:** Bapak menggali lubang seukuran orang di malam hari bersama anaknya.\n- **Konflik VO ≤2 dtk:** \"Kalau kamu gali lubang di belakang rumah\".\n"
o += """
## Benda yang harus nyambung
| Benda | Pertama terlihat | Dibayar |
|---|---|---|
| Daster koral bintik putih | S04–S05 (ujung karpet), S06 (poster) | S09 |
| Jepit bunga kuning dan cincin | S12 | S37 |
| Kursi bercelemek | S11 | S34 |
| Lubang dan sekop | S01 | S41–S42, lalu loop ke S01 |

## Catatan scene
- **Pose baru** ada di `scripts/shots.py`: ayun, hitung, garpu, jalan, dada, ulur, sentuh, ngendap.
- **S29–S31:** label belakang toples disembunyikan, karena tulisannya tembus lewat kaca saat isinya turun.
- **S06–S07 memakai SET_Loak**, di sisi dinding poster. Tidak perlu set kantor polisi.
- **S28:** HP sudah digeser; stopkontak terlihat utuh.
- **S17:** pergantian siang-malam memakai kontrol `RUMAH_Root.malam`.
- **Model ISTRI tidak dipakai.** Dia hanya hadir lewat daster dan celemek, supaya lebih misterius dan aman.

## Subtitle
Ikut rekaman, bukan naskah: "tukang rongsok" (naskah: loak), "Dokter menjawab" (naskah: Jawab dokter). Whisper mendengar "anak panti" tanpa "asuhan"; perlu didengar ulang sebelum subtitle dikunci. Kalimat Arab dan INNAMAA ditulis apa adanya.

## QC terhadap aturan channel
| Aturan | Hasil |
|---|---|
| Konflik di frame 1 dan VO ≤2 dtk | Lolos |
| Punchline tidak bocor | Lolos di rencana dan uji kunci 9 adegan; dan di 42 file scene (`scripts/cek_scene.py`) |
| Tanpa teks hook, CTA, Part 2 | Lolos |
| Tanpa gore | Lolos dengan catatan: S04 memperlihatkan dua kaki pucat dari karpet; S22–S23 memperlihatkan jasad ibu dan bayi yang tenang tanpa darah, atas permintaan pemilik channel |
| Durasi B2 55–60 dtk | **Tidak lolos:** 88 dtk, mengikuti VO yang tidak diubah |
| INNAMAA di 45–55% durasi | **Tidak lolos:** ada di 23% (20,44), mengikuti VO |
| Safe zone dan komposisi | Titik subjek dihitung `compose_camera` di Blender dan dilihat di gambar uji |
"""
if salah: print("SALAH:", *salah, sep="\n- "); sys.exit(1)
(R/"storyboard.md").write_text(o, encoding="utf-8")
(R/"shot_plan.json").write_text(json.dumps(dict(fps=FPS, total_frames=D[-1]["f1"], vo="dark joke.mp3", shots=D), ensure_ascii=False, indent=1), encoding="utf-8")
print("LOLOS", L, "shot", D[-1]["f1"], "frame", dict(c)); [print(d["id"], n(d["frames"]/FPS), d["vo"]) for d in D]; [print(*r[:4], f"{r[4]:.2f} {r[5]:.2f}") for r in rev]
