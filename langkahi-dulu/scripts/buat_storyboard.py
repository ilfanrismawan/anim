"""Menulis storyboard.md dan shot_plan.json; waktu dikunci ke vo.mp3 (lihat waktu_vo.py)."""
import json
import re
import sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'scripts'))
from waktu_vo import DUR, kata, norm_kata
FPS = 60
# vo | set | ukuran | sudut | lensa | (x,y) subjek | aturan | gambar | ditahan/reveal | foreground | gerak | sfx
A = [
("Langkahi mayat Ibu", [
 ('Ibu ngelarang kamu nikah,','Rumah','MLS','low 0,6 m',28,'mata Ibu (0,64; 0,68)','sepertiga kanan; Kamu di kiri menghadap Ibu','Frame 1: Ibu sudah merentangkan tangan menghadang pintu. Kamu pakai jas pengantin, bawa buket.','Tidak ada petunjuk Ibu akan mati.','buket di kiri bawah','statis','pintu dibanting'),
 ('"Langkahin dulu mayat Ibu!"','Rumah','CU','eye level',75,'mata Ibu (0,62; 0,67)','sepertiga kanan, melihat ke kiri','Ibu menunjuk lantai di depan pintu sambil marah.','Petunjuk: lantai yang ditunjuk.','bahu Kamu blur','dolly-in pelan','gelas bergetar'),
 ('Ya udah, sekarang kamu tinggal','Rumah','MCU','eye level',50,'mata Kamu (0,36; 0,67)','sepertiga kiri, melirik ke kanan bawah','Kamu mengangkat bahu, merapikan dasi, lalu melirik ke bawah.','Lantai di luar frame.','tidak ada','statis','hening'),
 ('melangkah ke jenjang lebih serius.','Rumah','WS','low 0,25 m',28,'sepatu Kamu (0,50; 0,55)','tengah: deadpan','Ibu terbujur tertutup kain batik di ambang pintu. Kamu melangkahinya; pelaminan terang di balik pintu.','REVEAL "melangkah". Wajah Ibu tertutup kain.','ujung kain batik','statis','langkah, musik nikahan sayup'),
]),
("DP motor", [
 ('Kakek belum mati,','Teras','MCU','eye level duduk',65,'mata Kakek (0,64; 0,67)','sepertiga kanan','Kakek sehat, menyeruput teh, tersenyum ke Kamu.','Kakek kelihatan sangat segar.','uap teh','statis','seruput teh'),
 ('tapi warisannya udah kamu pake DP motor.','Teras','CU','high ringan',70,'kertas kredit (0,40; 0,64)','sepertiga kiri','Tangan Kamu menempelkan cap di kertas "DP MOTOR"; kolom sumber dana: "WARISAN KAKEK".','Motor belum terlihat.','jempol bertinta','geser pelan ke kolom sumber dana','cap: dug'),
 ('Begitu motornya dateng,','Halaman','MS','low 0,5 m',35,'lampu motor (0,36; 0,62)','sepertiga kiri, ruang jalan di kanan','Kamu menyalakan motor baru berpita merah, senyum lebar.','Arah motor belum diperlihatkan.','setang','getar mesin','mesin digas'),
 ('kakeknya kamu tabrak.','Teras','MLS','eye level, POV motor',24,'mata Kakek (0,50; 0,64)','tengah: menatap lensa','Kakek melambai menyambut. Lampu motor menyapu mukanya, senyumnya hilang, potong ke hitam tepat sebelum kena.','REVEAL "tabrak"; benturan hanya suara.','setang berpita','maju cepat 0,5 dtk','klakson, BRUK, sendal jatuh'),
]),
("Katering", [
 ('Kata dokter, umur Ayah tinggal seminggu lagi.','Kamar Ayah','MS','high 2,0 m',40,'mata Ayah (0,38; 0,66)','sepertiga kiri; dokter di kanan','Dokter bicara sambil menunduk. Ayah duduk pasrah di kasur.','Pintu kamar tertutup.','tiang infus blur','statis','jam dinding'),
 ('Kamu ngamuk,','Kamar Ayah','CU','low',65,'mata Kamu (0,62; 0,67)','sepertiga kanan, melihat ke kiri','Kamu marah besar sambil menunjuk kalender. Kelihatannya marah karena sedih.','Petunjuk: tanggal besok dilingkari.','tidak ada','crash zoom pendek','kertas dipukul'),
 ('soalnya katering tahlilannya udah kamu pesen','Kamar Ayah','MLS','eye level',35,'nasi kotak (0,62; 0,60)','sepertiga kanan, pintu jadi bingkai','Pintu terbuka: tukang katering berdiri di balik tumpukan nasi kotak setinggi dada.','REVEAL "katering".','kaki ranjang','statis','pintu terbuka'),
 ('buat besok.','Kamar Ayah','CU','eye level duduk',80,'mata Ayah (0,36; 0,67)','sepertiga kiri','Ayah membaca label kotak "TAHLILAN AYAH, BESOK", lalu menatap Kamu.','Label terbaca di (0,64; 0,56).','kotak nasi di kanan','statis','kresek plastik'),
]),
("Duda", [
 ('Istrimu minta cerai.','Rumah malam','MCU','eye level',50,'mata Istri (0,64; 0,67)','sepertiga kanan; Kamu di luar kiri','Istri menyodorkan surat cerai di meja makan.','','lampu gantung blur','statis','kertas digeser'),
 ('Kamu malu jadi duda cerai,','Rumah malam','CU','high ringan',75,'mata Kamu (0,36; 0,66)','sepertiga kiri, melihat ke kanan','Kamu membayangkan dua kartu status: "DUDA CERAI" dicoret.','Kartu kedua masih tertutup.','surat cerai','statis','pulpen mencoret'),
 ('jadi kamu pilih duda ditinggal mati.','Rumah malam','MLS','low 0,7 m',32,'Istri (0,64; 0,64)','dua titik sepertiga','Kamu mencentang "DITINGGAL MATI". Istri di seberang meja berhenti mengunyah, lampu berkedip.','REVEAL "mati". Tidak ada adegan pembunuhannya.','taplak meja','statis','centang, lampu berdengung'),
]),
("Dokter", [
 ('Dokter bilang, "Maaf, istri Bapak meninggal."','Koridor RS','MCU','sedikit low',65,'mata Dokter (0,64; 0,67)','OTS: bahu Kamu di kiri','Dokter melepas masker dan menunduk.','Amplop di saku dokter sengaja samar.','bahu Kamu','dolly-in pelan','bip panjang di jauh'),
 ('Kamu peluk dokternya,','Koridor RS','MS','eye level',45,'kepala Kamu (0,40; 0,67)','sepertiga kiri','Kamu memeluk dokter, bahu berguncang seperti menangis.','Wajah Kamu belum terlihat.','kursi tunggu','statis','isak palsu'),
 ('"Makasih, Dok. Sisanya saya transfer."','Koridor RS','CU','eye level, sisi lain bahu',85,'mata Kamu (0,62; 0,67)','sepertiga kanan','Wajah Kamu di pundak dokter: tersenyum, tangan memegang HP "TRANSFER BERHASIL: PELUNASAN".','REVEAL "transfer". Layar HP di (0,38; 0,50).','pundak dokter','statis','notifikasi: ting'),
]),
("Arwah istri", [
 ('Arwah istrimu datang tiap malem,','Kamar malam','WS','high, sudut plafon',24,'arwah (0,64; 0,64)','ruang negatif; Kamu kecil di kasur kiri','Arwah Istri melayang di kaki kasur, daster dan jepitnya sama. Kamu tidur telentang.','Wajah arwah tertutup rambut.','kipas plafon','turun pelan','angin, pintu berderit'),
 ('"Kenapa kamu bunuh aku?"','Kamar malam','CU','low',35,'mata arwah (0,50; 0,67)','tengah: konfrontasi','Arwah mendekat dan menatap lensa, sedih dan seram.','','selimut','dolly-in','bisikan bergema'),
 ('Kamu bunbun again.','Kamar malam','MLS','eye level kasur',40,'kepala Kamu (0,36; 0,62)','sepertiga kiri, arwah di kanan','Kamu duduk setengah merem, mengayun bantal ke arwah. Arwah buyar jadi asap.','REVEAL "again".','tepi kasur','statis','bantal: buk, asap'),
 ('Berisik.','Kamar malam','CU','overhead',60,'wajah Kamu (0,50; 0,62)','tengah: deadpan','Kamu sudah tidur lagi, memeluk bantal yang masih berasap.','','tidak ada','statis','ngorok'),
]),
("Mertua", [
 ('Di pemakaman mertua,','Makam siang','MLS','low 0,4 m',32,'payung hitam (0,62; 0,64)','sepertiga kanan','Pelayat berbaju hitam mengelilingi satu makam baru.','Lubang kedua di luar frame.','rumput','statis','angin'),
 ('kamu nangis paling kenceng.','Makam siang','ECU','eye level',85,'mata Kamu (0,40; 0,66)','sepertiga kiri','Air mata Kamu muncrat seperti air mancur.','Petunjuk: mata melirik ke samping.','saputangan','statis','tangis lebay'),
 ('Soalnya yang mati baru satu.','Makam siang','WS','high 3 m',30,'ibu mertua (0,64; 0,58)','dua makam kiri-kanan','Di samping makam ayah mertua ada lubang kosong bernisan "MERTUA (2)". Ibu mertua berdiri sehat di depannya.','REVEAL "satu".','ranting','naik tipis','burung gagak'),
]),
("Sekop", [
 ('Pas mau dikubur, mayatnya bangun,','Makam malam','MS','high, dari bibir lubang',35,'kepala mayat (0,38; 0,64)','sepertiga kiri','Mayat berbaju rapi mendadak duduk di dalam peti terbuka.','Sekop di luar frame.','bibir lubang','statis','peti berderit'),
 ('"Saya masih hidup!"','Makam malam','CU','eye level mayat',70,'mata mayat (0,36; 0,67)','sepertiga kiri, menengadah ke kanan','Mayat tersenyum lega dan melambaikan tangan.','Bayangan sekop naik di wajahnya.','tepi peti','statis','napas lega'),
 ('Kamu pukul pake sekop.','Makam malam','MLS','low, dari dalam lubang',24,'mata Kamu (0,62; 0,68)','sepertiga kanan; lensa lebar mengancam','Sekop mengayun ke lensa, layar hitam tepat saat kena.','REVEAL "sekop"; pukulan hanya suara.','tangan mayat','kamera tersentak','TENG!'),
 ('Enak aja, udah capek ngegali.','Makam malam','MCU','eye level',50,'mata Kamu (0,36; 0,67)','sepertiga kiri','Kamu bersandar di sekop yang penyok, mengelap keringat. Peti sudah tertutup.','','gundukan tanah','statis','napas ngos-ngosan'),
]),
("Mantan di kulkas", [
 ('Seorang kanibul itu paling susah lupa sama mantan.','Dapur kanibul','CU','eye level',70,'mata Kanibul (0,36; 0,67)','sepertiga kiri','Kanibul bertopi koki dan bergigi runcing memeluk bingkai foto mantan sambil galau. Poster "BAGIAN TERENAK" berbentuk badan orang di belakangnya.','Kulkas samar di belakang.','bingkai foto','statis','lagu galau dari radio'),
 ('Tiap buka kulkas,','Dapur kanibul','MS','eye level, dari belakang',40,'pintu kulkas (0,60; 0,62)','sepertiga kanan','Kanibul memegang gagang kulkas dan menarik napas.','Pintu masih tertutup; magnet hati di pintu.','bahu Kanibul','statis','gagang: klik'),
 ('ketemu lagi.','Dapur kanibul','MCU','dari dalam kulkas',28,'mata Kanibul (0,50; 0,67)','tengah: kulkas jadi bingkai','Kotak makan berlabel "PAHA ANGGUN", "LENGAN INDRI", "PIPI SISKA", "BETIS RATNA", dan jepit rambut di atasnya. Kanibul menatap terharu.','REVEAL "ketemu". Isi kotak buram.','kotak makan','statis','lampu kulkas'),
]),
("Restoran", [
 ('Restoran kanibul ulasannya bintang lima semua.','Restoran','MLS','eye level',35,'papan ulasan (0,62; 0,66)','sepertiga kanan','Dinding penuh kartu ulasan bintang lima. Kanibul jadi koki dan membungkuk bangga.','Panci besar tertutup di belakang.','piring kosong','geser lateral','denting piring'),
 ('Yang ngasih bintang satu','Restoran','ECU','high ringan',85,'kartu ulasan (0,40; 0,64)','sepertiga kiri','Kartu "bintang 1: pelayanannya lama" dipegang tangan Kanibul.','Petunjuk: foto pengulas berkacamata merah.','jari Kanibul','statis','musik berhenti'),
 ('udah dimasak.','Restoran','CU','high, atas panci',50,'kacamata merah (0,50; 0,62)','tengah: objek tunggal','Tutup panci terangkat; kacamata merah mengambang di kuah.','REVEAL "dimasak". Kacamata dan tulang kartun bersih, tanpa darah.','uap','statis','kuah: blup'),
]),
("Dikejar kanibul", [
 ('Kamu kabur dari kanibul.','Hutan','MLS','low 0,5 m',28,'mata Kamu (0,36; 0,66)','lead room ke kanan','Kamu lari ke arah kanan, celemek "MENU HARI INI" masih terikat di leher.','','semak blur','tracking mundur','kaki di daun'),
 ('Dia ngejar sambil marah, "Jangan lari!','Hutan','MCU','eye level',50,'mata Kanibul (0,36; 0,67)','lead room ke kanan','Kanibul mengejar sambil membawa garpu dan pisau makan raksasa, wajahnya panik.','Kelihatannya khawatir pada Kamu.','ranting lewat','tracking samping','napas, panci beradu'),
 ('Nanti dagingnya alot!"','Hutan','CU','low',65,'buku resep (0,62; 0,63)','sepertiga kanan','Kanibul menunjuk buku resep bergambar potongan badan orang: "JANGAN BIARKAN DAGING STRES".','REVEAL "alot".','sutil','statis','halaman dibalik'),
]),
("Pembunuh", [
 ('Pembunuh nyuruh milih,','Gang malam','MCU','low',35,'topeng Pembunuh (0,50; 0,67)','tengah: konfrontasi','Pembunuh bertopeng polos menunjuk ke lensa.','','tidak ada','dolly-in','tetes air'),
 ('kamu atau temanmu yang mati.','Gang malam','MS','eye level',40,'mata Teman (0,64; 0,67)','Kamu kiri, Teman kanan','Kamu dan Teman berpelukan ketakutan. Teman menggeleng, setia.','Tangan Kamu sudah di punggung Teman.','bahu Pembunuh','statis','gigi gemeletuk'),
 ('Dia belum selesai ngomong,','Gang malam','CU','eye level',75,'mata Pembunuh (0,62; 0,67)','sepertiga kanan','Pembunuh masih mengangkat jari, mulut topengnya terbuka di tengah kalimat.','','tidak ada','statis','ucapan terpotong'),
 ('temanmu udah kamu dorong.','Gang malam','FS','lurus 1,0 m',35,'Kamu (0,36; 0,60)','sepertiga kiri; Pembunuh dan Teman di kanan','Teman meluncur ke pelukan Pembunuh. Kamu masih dalam pose mendorong. Pembunuh ikut kaget.','REVEAL "dorong".','tong sampah','statis','dorong: wush'),
]),
("Penutup", [
 ('KEPROK ATUH!!!','Gang malam','MLS','eye level',28,'mata Kamu (0,50; 0,66)','tengah: deadpan ke lensa','Kamu tepuk tangan ke kamera. Arwah Istri, Kakek berbekas ban, mayat dari peti, dan Teman berdiri di belakang, ikut tepuk tangan dengan muka datar.','Bayaran: semua korban berkumpul.','tidak ada','crash zoom lalu diam','tepuk tangan satu-satu'),
]),
]
K=kata(); ucap=[norm_kata(w) for _,ss in A for q in ss for w in q[0].split()]
assert ucap==[norm_kata(k['kata']) for k in K],[(a,k['kata']) for a,k in zip(ucap,K) if a!=norm_kata(k['kata'])][:5]
wajib=[len(s)==12 for _,ss in A for s in ss]; assert all(wajib)
det=[];ring=[];plan=[];n=0;pos_k=0;uk={};lensa=set()
f2=lambda x:f'{x:.2f}'.replace('.',',')
mulai_adegan=[]
for ai,(judul,ss) in enumerate(A,1):
    det.append(f'### {ai}. {judul}\n'); mulai_adegan.append(n+1)
    for i,(v,st,u,sud,l,pos,atur,g,tahan,fg,gerak,sfx) in enumerate(ss):
        n+=1; nk=len(v.split()); kk=K[pos_k:pos_k+nk]; pos_k+=nk
        a=1 if n==1 else round(kk[0]['mulai']*FPS)+1
        b=round(DUR*FPS) if pos_k==len(K) else round(K[pos_k]['mulai']*FPS)
        assert b-a+1>=36,(n,v,b-a+1)
        m=re.search(r'REVEAL "([^"]+)"',tahan); rv=None
        if m:
            cari=[norm_kata(x) for x in m[1].split()]; ada=[norm_kata(x['kata']) for x in kk]
            c=next(c for c in range(nk) if ada[c:c+len(cari)]==cari); rv=round(kk[c]['mulai'],2)
            tahan=tahan.replace(m[0],f'{m[0]} di {rv:.2f} dtk (frame lokal {round(rv*FPS)-a+2})'.replace('.',',',1))
        plan.append(dict(id=f'S{n:02}',adegan=judul,mulai_frame=a,akhir_frame=b,awal_shot=round((a-1)/FPS,4),vo=v,set=st,ukuran=u,sudut=sud,lensa_mm=l,subjek=pos,aturan=atur,gambar=g,reveal=rv,foreground=fg,gerak=gerak,sfx=sfx))
        uk[u]=uk.get(u,0)+1; lensa.add(l)
        w=f'{f2((a-1)/FPS)}–{f2(b/FPS)}'
        ring.append(f'| S{n:02} | {w} | {a}–{b} | {st} | {u} {l}mm | {v} |')
        det.append(f'**S{n:02}** · {w} · {st}\n- **VO:** {v}\n- **Gambar:** {g}\n'+(f'- **Ditahan / reveal:** {tahan}\n' if tahan else '')+
          f'- **Kamera:** {u}, {sud}, {l}mm, {gerak}. Subjek: {pos}. Aturan: {atur}. Foreground: {fg}.\n- **SFX:** {sfx}\n')
        # QC komposisi: titik subjek di zona aman
        x,y=[float(k.replace(',','.')) for k in re.search(r'\((0,\d+); (0,\d+)\)',pos).groups()]
        assert .06<=x<=.86 and .34<=y<=.91,(n,pos)
        det[-1]+='- **QC Komposisi (rencana):** titik subjek di zona aman, di luar pita subtitle dan kolom tombol. Cek ulang di Blender dengan `--check` dan overlay.\n'
        assert u in('ECU','CU','MCU','MS','MLS','FS','WS')
tot=plan[-1]['akhir_frame']/FPS
assert all(q['mulai_frame']==p_['akhir_frame']+1 for p_,q in zip(plan,plan[1:]))
(R/'shot_plan.json').write_text(json.dumps(dict(fps=FPS,total_frame=plan[-1]['akhir_frame'],vo='vo.mp3',shot=plan),ensure_ascii=False,indent=1),encoding='utf-8')
p=lambda *k:round(100*sum(uk.get(x,0) for x in k)/n)
md=f'''# Storyboard: Langkahi Dulu

Jalur B2 Hiburan (dark comedy), fiksi · 9:16 · 1080×1920 · 60 fps · Eevee · clay/stylized · 26 Des 2026.

- **Dikunci ke rekaman** `vo.mp3` ({f2(DUR)} dtk = {plan[-1]['akhir_frame']} frame). Aset dan animasi 43 shot sudah dibuat (`scripts/shots.py` -> `scenes/`); render final belum. Posisi kamera akhir ada di `shots.py` dan bisa berbeda sedikit dari rencana di sini.
- **Joke kamar mayat dibuang** (keputusan pemilik channel, 26 Des 2026).
- **{n} shot, {f2(tot)} dtk**, rata-rata {f2(tot/n)} dtk; dekat {p('ECU','CU','MCU')}%, sedang {p('MS','MLS','FS')}%, lebar {p('WS')}%; lensa {sorted(lensa)}.
- File ini dihasilkan `scripts/buat_storyboard.py`. Ubah di skrip, bukan di sini. Teks VO dicek otomatis sama dengan ucapan di rekaman. Data frame per shot: `shot_plan.json`.
- Posisi subjek (x; y), y dari bawah. Arahkan dengan `compose_camera.aim_at_screen()`.
- Tanpa teks hook dan ajakan. Tidak ada beat INNAMAA atau kalimat Arab karena tidak ada di naskah final.
- Label kecil "CERITA FIKSI" di awal. Tanpa darah; benturan dan pukulan dipotong ke hitam, hanya suara.
- Serah terima: MP4 per shot dan subtitle; perakitan di CapCut.

## Aturan reveal
Gambar punchline baru muncul tepat di kata bertanda REVEAL. Shot sebelumnya tidak boleh memuat bendanya. Gambar harus bisa dimengerti sendiri dalam sekali lihat.

## Benang visual
- "Kamu" selalu orang yang sama, dengan muka datar yang sama.
- Istri: daster dan jepit rambut sama di adegan 4 dan 6 supaya arwahnya langsung dikenali.
- Mayat di adegan 8 adalah ayah mertua dari adegan 7, jadi pemakamannya menyambung.
- Kanibul sama di adegan 9–11 dan harus langsung kebaca kanibal: topi koki, gigi runcing, celemek bergambar orang + garpu + pisau. Tanpa atribut suku dan tanpa darah.
- S{n:02} mengumpulkan para korban.

## Kebutuhan aset
| Aset | File |
|---|---|
| Kamu, Kamu berjas nikah, Ibu, Ayah, mertua (2), pelayat, Kanibul, Teman, katering, arwah Istri | `assets/CHR_langkahidulu.blend` |
| Istri, Kakek, Pembunuh, rumah malam, hutan | `gali-terus/assets` (hanya dibaca, lewat `ld_api.tokoh_gt()` / `muat(GT/...)`) |
| Dokter, ruang RS | `jule-nyemil-batu-nisan`, lewat `rumah_sakit()` |
| Ambang pintu + pelaminan, teras, kamar, makam, dapur kanibul, restoran | `assets/SET_*.blend` |
| Gang malam | `Assets/merinding`, lewat `ld_api.gang()` (ditambah lampu) |
| Motor, katering, peti + sekop + jenazah, kertas + HP, barang kecil | `assets/PROP_*.blend` |

Bangun ulang: `bash scripts/bangun.sh set:teras prop:motor chr:tokoh`. Lembar cek: `bash scripts/cek.sh teras` -> `qa/lembar_aset_*.png`. Pose, reveal, dan pemasangan properti: `scripts/ld_api.py`.

## Subtitle
Bahasa Indonesia penuh. "Kamu bunbun again." ditulis "Kamu bunuh lagi.", "KEPROK ATUH!!!" ditulis "TEPUK TANGAN DONG!!!". File: `postproduction/capcut_handoff/`.

## Ringkasan
| Shot | Detik | Frame | Set | Ukuran | VO |
|---|---|---|---|---|---|
'''+'\n'.join(ring)+'\n\n## Detail shot\n\n'+'\n'.join(det)
(R/'storyboard.md').write_text(md,encoding='utf-8')
print('terpendek',min((q['akhir_frame']-q['mulai_frame']+1)/60 for q in plan));print(n,'shot',round(tot,1),'dtk',uk,sorted(lensa))
