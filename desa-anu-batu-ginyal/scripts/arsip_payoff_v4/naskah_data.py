"""Sumber tunggal naskah v4: teks VO, subtitle, shot. Menulis timing.json (estimasi 2,6 kata/dtk + jeda).
Setelah VO direkam: isi LINES_S (detik awal, akhir per baris) dari Whisper di timing_vo.json, lalu bangun ulang scene.
python scripts/naskah_data.py        -> timing.json + ringkasan"""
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
 ("S18", "P", .3, "Kapaksa, Asep Stum meuli nasi koneng sabungkus. Karetnyah dua.", "Terpaksa, Asep Stum beli nasi kuning sebungkus. Karetnya dua."),
 ("S19", "P", .4, "Tapi tiap disuap, nasinyah kaluar deui dari punggungnyah. Pantesan teu wareg-wareg.", "Tapi tiap disuap, nasinya keluar lagi dari punggungnya. Pantesan nggak kenyang-kenyang."),
 ("S20", "P", .5, "Jadi Abel Gehu nutupin bolongnyah pake gehu. Pas.", "Jadi Abel Gehu menutup bolongnya pakai tahu isi. Pas."),
 ("S21", "P", .4, "Akhirnyah kenyang. Bilang nuhun, terus balik bobo ka jero taneuh. Maraneh boleh pulang.", "Akhirnya kenyang. Bilang terima kasih, terus balik tidur ke dalam tanah. Kalian boleh pulang."),
 ("S22", "P", .3, "Tapi tiap circle pasti aya hiji yang jalan bari maen HP.", "Tapi tiap circle pasti ada satu yang jalan sambil main HP."),
 ("S23", "P", .9, "Krek. Jule ngetincak kepalanyah.", "Krek. Jule menginjak kepalanya."),
 ("S24", "P", .9, "Geuning si teteh teh... kepala desanyah.", "Ternyata si teteh itu... kepala desanya."),
 ("S25", "P", .4, "Keisukannyah, penyakit Deyan Bonteng nambah hiji: batu ginyal. Jumlahnyah tilu. Yang satu bisa dipake ngecas HP.", "Besoknya, penyakit Deyan Bonteng nambah satu: batu ginjal. Jumlahnya tiga. Yang satu bisa dipakai ngecas HP."),
 ("S26", "P", .5, "Besok aing bahas naon lagih?", "Besok aku bahas apa lagi?"),
]


def timing():
    t, lines, shots = 0.0, [], {}
    vo = HERE / "timing_vo.json"
    real = json.loads(vo.read_text(encoding="utf8")) if vo.exists() else None
    for i, (s, src, gap, v, sub) in enumerate(LINES, 1):
        if real:
            a, b = real[str(i)]
        else:
            n = len(v.split())
            d = max(1.1, n / WPS) + (.25 if "..." in v else 0) + .08 * max(0, v.count(",") - 1)
            a, b = t, t + d
            t = b + gap
        lines.append(dict(n=i, shot=s, src=src, a=round(a, 2), b=round(b, 2), end=round(b + gap, 2), vo=v, sub=sub))
    for k, l in enumerate(lines):
        e = lines[k + 1]["a"] if k + 1 < len(lines) else l["end"]
        s = shots.setdefault(l["shot"], [l["a"], e])
        s[1] = e
    return dict(source="whisper" if real else "estimasi", fps=FPS, lines=lines, shots=shots)


if __name__ == "__main__":
    T = timing()
    (HERE / "timing.json").write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf8")
    tot = T["lines"][-1]["end"]
    for l in T["lines"]:
        print(f'{l["n"]:2} {l["shot"]} {l["src"]} {l["a"]:6.1f}-{l["b"]:6.1f} {l["a"]/tot*100:3.0f}%  {l["vo"][:60]}')
    print("total", tot, "| payoff mulai", next(l["a"] for l in T["lines"] if l["src"] == "P"))
