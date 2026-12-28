"""Sumber tunggal naskah final (naskah final.txt + rekaman voice over.mp3). Menulis timing.json dengan waktu per kata.
python scripts/naskah_data.py"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
WPS, FPS = 2.6, 60
# (shot, asal, jeda sesudah, VO, subtitle). asal: U = teks pemilik channel apa adanya, P = payoff usulan
LINES = [
 ("S01", "U", .3, "Di desa ini, terdapat satu pantangan mutlak yang tidak boleh dilangar:", "Di desa ini, terdapat satu pantangan mutlak yang tidak boleh dilanggar:"),
 ("S01", "U", .4, "Jangan pernah ngetincakin suku ke kepala desa.", "Jangan pernah menginjakkan kaki ke kepala desa."),
 ("S02", "U", .5, "Konon, siapa pun yang melangar, maneh teu akan pernah diizinin pulang sebagai manusia, tapi sebagai batu ginyal.", "Konon, siapa pun yang melanggar, kamu nggak akan pernah diizinkan pulang sebagai manusia, tapi sebagai batu ginjal."),
 ("S03", "U", .6, "INNAMAA SYUDUDUU!!", "INNAMAA SYUDUDUU!!"),
 ("S04", "U", .3, "Tragedi ini menimpa Deyan Bonteng (Mahasiswa yang pernah KKN di Desa Anu).", "Tragedi ini menimpa Deyan Bonteng, mahasiswa yang pernah KKN di Desa Anu."),
 ("S05", "U", .2, "Akibat ngga kehaja ngenincakkin kakinyah ke kepala desa,", "Akibat nggak sengaja menginjakkan kakinya ke kepala desa,"),
 ("S06", "U", .5, "Deyan Bonteng merasakan hal yang teu wajar seperti susah, ripuh, miskin, kelaparan, homeless, busung lapar, panuan, penyakitan, penyakit orang miskin, gagal, meninggal besok, dimusuhi masyarakat, dibenci rezim, dijauhi babatemen, jomblo seumur hidup, melarat, asam lambung, diomongin tetangga.", "Deyan Bonteng merasakan hal yang nggak wajar seperti susah, repot, miskin, kelaparan, homeless, busung lapar, panuan, penyakitan, penyakit orang miskin, gagal, meninggal besok, dimusuhi masyarakat, dibenci rezim, dijauhi teman-teman, jomblo seumur hidup, melarat, asam lambung, diomongin tetangga."),
 ("S07", "U", .3, "Kabar tragis itu sampai ke telinga Jule, Asep Stum, dan Abel Gehu.", "Kabar tragis itu sampai ke telinga Jule, Asep Stum, dan Abel Gehu."),
 ("S08", "U", .4, "Nyaho-nyahonyah si Jule beserta babatemennyah Asep Stum, dan Abel Gehu, mereka nekat berangkat ke Desa Anu.", "Tahu-tahunya si Jule beserta teman-temannya Asep Stum dan Abel Gehu, mereka nekat berangkat ke Desa Anu."),
 ("S09", "U", .5, "Hunaka qitthatun shaghiratun tal'abu fil hadiqah!", "هُنَاكَ قِطَّةٌ صَغِيرَةٌ تَلْعَبُ فِي الْحَدِيقَةِ"),
 ("S10", "U", .3, "Setelah sesampai di desa Anu, kabut tebal langsung menyergap, suasana menjadi gelap total", "Sesampainya di Desa Anu, kabut tebal langsung menyergap, suasana menjadi gelap total."),
 ("S11", "U", .3, "saat Jule dan babatemennyah mau menghurungkin Flashlight HP, tiba-tiba semua baterai HP nya lowbat seperti ada makhluk yang menyerap energi dari perangkat elektronik.", "Saat Jule dan teman-temannya mau menyalakan flashlight HP, tiba-tiba semua baterai HP-nya lowbat, seperti ada makhluk yang menyerap energi dari perangkat elektronik."),
 ("S12", "U", .3, "Untungnya tadi di pagi hari Abel Gehu sarapan Power Bank terlebih dahulu.", "Untungnya tadi pagi Abel Gehu sarapan power bank terlebih dahulu."),
 ("S13", "U", .4, "Sehingga Jule, dan babatemennyah sekarang bisa ikut ngecas di puser Abel Gehu.", "Sehingga Jule dan teman-temannya sekarang bisa ikut ngecas di pusar Abel Gehu."),
 ("S14", "U", .4, "Flashlight HP bisa menyala, tapi... wajah perempuan pucat langsung menempel satu jengkal di depan muka mereka.", "Flashlight HP bisa menyala, tapi... wajah perempuan pucat langsung menempel satu jengkal di depan muka mereka."),
 ("S15", "U", .5, "Matanya putih polos, lalu tawa serak pecah bersama bau amis darah.", "Matanya putih polos, lalu tawa serak pecah bersama bau amis darah."),
 ("S16", "U", .5, "Sekedip mata, ia sudah menutup jalan keluar, punggungnya bolong hitam, penuh belatung.", "Sekedip mata, ia sudah menutup jalan keluar, punggungnya bolong hitam, penuh belatung."),
 ("S17", "U", .8, "Tangan dingin sekeras batu mencekik leher Abel dari belakang. \"Jangan pulang... beliin dulu nasi koneng.\"", "Tangan dingin sekeras batu mencekik leher Abel dari belakang. \"Jangan pulang... beliin dulu nasi kuning.\""),
 ("S18", "U", 0, "Ketilu anak bantangor itu seketika lari terbirit-birit.", "Ketiga anak bandel itu seketika lari terbirit-birit."),
 ("S19", "U", 0, "Tanpa memperdulikan sekitar, ternyata...", "Tanpa memedulikan sekitar, ternyata..."),
 ("S20", "U", 0, "kaki mereka tertinggal di desa Anu.", "kaki mereka tertinggal di Desa Anu."),
 ("S21", "U", 0, "Mereka pun balik lagi ke desa Anu,", "Mereka pun balik lagi ke Desa Anu,"),
 ("S22", "U", 0, "dan pulang kembali ke rumah mereka.", "dan pulang kembali ke rumah mereka."),
 ("S23", "U", 0, "Hanya saja...", "Hanya saja..."),
 ("S24", "U", 0, "kali ini terasa berat sekali,", "kali ini terasa berat sekali,"),
 ("S25", "U", 0, "karena yang dibawa mereka bukanlah kaki mereka, melainkan desa Anu-nya terbawa sampai rumah.", "karena yang dibawa mereka bukanlah kaki mereka, melainkan Desa Anu-nya terbawa sampai rumah."),
]


# indeks kata pertama tiap baris di whisper_words_raw.json (299 kata, rekaman 24 Des 2026)
AWAL = [0, 11, 18, 35, 37, 49, 58, 96, 106, 123, 130, 143, 168, 180, 193, 209, 220, 232, 247, 255, 259, 265, 272, 278, 280, 285, 299]


def timing():
    raw = json.loads((HERE.parent / "postproduction/vo_alignment/whisper_words_raw.json").read_text(encoding="utf8"))
    W, dur = raw["words"], raw["duration"]
    assert len(W) == AWAL[-1] and len(LINES) == len(AWAL) - 1
    lines, shots = [], {}
    for i, (s, src, _, v, sub) in enumerate(LINES):
        w = W[AWAL[i]:AWAL[i + 1]]
        end = W[AWAL[i + 1]]["start"] if i + 1 < len(LINES) else dur
        lines.append(dict(n=i + 1, shot=s, src=src, a=w[0]["start"], b=w[-1]["end"], end=end, w=[x["start"] for x in w], vo=v, sub=sub))
        shots.setdefault(s, [w[0]["start"], end])[1] = end
    return dict(source="whisper", fps=FPS, lines=lines, shots=shots)


if __name__ == "__main__":
    T = timing()
    (HERE / "timing.json").write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf8")
    tot = T["lines"][-1]["end"]
    for l in T["lines"]:
        print(f'{l["n"]:2} {l["shot"]} {l["src"]} {l["a"]:6.1f}-{l["b"]:6.1f} {l["a"]/tot*100:3.0f}%  {l["vo"][:60]}')
    print("total", tot)
