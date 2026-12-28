"""VO sementara (edge-tts) + waktu tiap kata -> public/jule_v2/vo/*.mp3 dan src/jule/words.json.
Jadwal mengikuti timestamp naskah; baris yang tidak muat menggeser baris setelahnya."""
import asyncio, json, pathlib, edge_tts
R = pathlib.Path(__file__).resolve().parents[2]
VO = R / "public/jule_v2/vo"; VO.mkdir(parents=True, exist_ok=True)
NAR, GAP, MAKS = "id-ID-ArdiNeural", .22, 34
L = [  # id, mulai di naskah, teks
 ("a", .12, "Jangan pernah maneh scroll tiktok sambil nyemilin ban stum."),
 ("b", 4, "Soalnyah, di kondisi tertentu, tubuh manusia bisa mengalami perubahan fungsi menjadi perangkat canggih iron man."),
 ("c", 11, "Seperti yang dialami oleh seorang lelaki bernama Jule."),
 ("d", 14, "Malam itu, Jule tertidur dengan jarinya menempel pada ban stum."),
 ("e", 19, "Awalnya, tidak terjadi sesuatu yang aneh. Namun, tepat tengah malam, pusar Jule mulai mengeluarkan cahaya berwarna pink kecoklatan."),
 ("f", 27, "Beberapa saat kemudian, terdengar suara pak wowo dari dalam perutnya:"),
 ("g", None, "Tolong, belikan saya speaker mesjid."),
 ("h", 34, "Anehnya, tubuh Jule terus menyerap energi kosmik hingga menyebabkan otak manusia berubah menjadi godzilla jilid dua di tujuh benua."),
 ("i", 40, "Keesokan paginya, Jule ditemukan terkapar dengan kondisi menyala abangku smongko, dengan kedua matanya berfungsi sebagai lampu sein motor."),
 ("j", 48, "Dikabarkan dari pihak Avatar the Legend of Aang, serta pemerintah setempat, mengalami kesulitan memutus hubungan dengan markondah. Aliran bawah tanah pada tubuh Jule mengalami ajeb-ajeb. Sebab, setelah diperiksa, Jule ternyata sudah memiliki sertifikat resmi orowodol dari pak wowo."),
 ("k", 58, "Sementara pihak keluarga menolak membawa Jule ke rumah duka, karena biaya perbaikan engselnya tidak ditanggung BPJS, melainkan oleh Indihome."),
 ("l", None, "Maka dari itu, segeralah beli tiang listrik sebelum hujan."),
]
async def ucap(i, teks, rate):
    w, buf = [], b""
    pitch = "-22Hz" if i == "g" else "-4Hz"
    async for c in edge_tts.Communicate(teks, NAR, rate=f"{rate:+d}%", pitch=pitch, boundary="WordBoundary").stream():
        if c["type"] == "audio": buf += c["data"]
        elif c["type"] == "WordBoundary": w.append([c["text"], c["offset"]/1e7, (c["offset"]+c["duration"])/1e7])
    (VO / f"{i}.mp3").write_bytes(buf)
    return w
async def main():
    out, t = [], 0
    for n, (i, s, teks) in enumerate(L):
        s = max(t, s if s is not None else t)
        nxt = L[n+1][1] if n+1 < len(L) else None
        rate = 0 if i in "gl" else 4
        if i == "f": nxt = 31.2
        w = await ucap(i, teks, rate); d = w[-1][2]-w[0][1]
        if nxt and s + d + GAP > nxt:
            rate = min(MAKS, int((1+rate/100)*d/(nxt-GAP-s)*100-100)+2)
            w = await ucap(i, teks, rate); d = w[-1][2]-w[0][1]
        off = w[0][1]
        ws = [[a, round(s+b-off,3), round(s+c-off,3)] for a,b,c in w]
        out.append(dict(id=i, start=round(s,3), end=ws[-1][2], trim=round(off,3), words=ws))
        t = ws[-1][2] + GAP
        print(i, L[n][1], "->", round(s,2), round(ws[-1][2],2), f"{rate:+d}%", len(ws))
    (R / "src/jule/words.json").write_text(json.dumps(out, indent=0), "utf8")
asyncio.run(main())
