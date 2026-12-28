"""UI diegetik live-uji-nyali (Python biasa + Pillow, BUKAN Blender): python scripts/make_ui.py -> assets/tex/ui/*.png

PNG transparan 1080x1920 (layar penuh) atau potongan, untuk dikomposit di CapCut / ditempel ke layar HP di Blender.
UI live GENERIK: tata letak, ikon, dan warna buatan sendiri; tanpa logo atau tampilan aplikasi asli.
Semua teks layar bahasa Indonesia (aturan 8); tanpa kata ajakan (aturan 20).
"""
import pathlib

from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path(__file__).resolve().parents[1] / "assets" / "tex" / "ui"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920
MERAH = (232, 48, 72, 255)
PUTIH = (255, 255, 255, 255)
GELAP = (0, 0, 0, 120)


def font(size, bold=True):
    for name in (("seguisb.ttf", "segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(rf"C:\Windows\Fonts\{name}", size)
        except OSError:
            continue
    return ImageFont.load_default()


def kanvas(w=W, h=H):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def avatar(d, xy, r, warna, huruf):
    x, y = xy
    d.ellipse((x - r, y - r, x + r, y + r), fill=warna, outline=PUTIH, width=4)
    f = font(int(r * 1.0))
    l, t, rr, b = d.textbbox((0, 0), huruf, font=f)
    d.text((x - (rr - l) / 2, y - (b - t) / 2 - t), huruf, font=f, fill=PUTIH)


def ikon_mata(d, x, y, s=26):
    d.ellipse((x - s, y - s * .6, x + s, y + s * .6), outline=PUTIH, width=4)
    d.ellipse((x - s * .32, y - s * .32, x + s * .32, y + s * .32), fill=PUTIH)


def ikon_hati(d, x, y, s, warna=MERAH):
    d.ellipse((x - s, y - s * .8, x, y + s * .2), fill=warna)
    d.ellipse((x, y - s * .8, x + s, y + s * .2), fill=warna)
    d.polygon([(x - s * .97, y - s * .15), (x + s * .97, y - s * .15), (x, y + s)], fill=warna)


def ikon_kado(d, x, y, s):
    d.rounded_rectangle((x - s, y - s * .5, x + s, y + s), radius=8, fill=(255, 196, 60, 255))
    d.rectangle((x - s * 1.1, y - s * .8, x + s * 1.1, y - s * .3), fill=(255, 150, 40, 255))
    d.rectangle((x - s * .18, y - s * .8, x + s * .18, y + s), fill=MERAH)


def ikon_karedok(d, x, y, s):
    d.pieslice((x - s, y - s, x + s, y + s), 0, 180, fill=(245, 245, 240, 255), outline=(200, 200, 200, 255), width=3)
    d.ellipse((x - s * .85, y - s * .35, x + s * .85, y + s * .2), fill=(110, 170, 70, 255))
    d.ellipse((x - s * .45, y - s * .3, x + s * .45, y + s * .05), fill=(150, 85, 35, 255))


def ikon_mawar_ganti_gift_mahal(d, x, y, s):
    d.polygon([(x, y - s), (x + s * .9, y - s * .2), (x + s * .55, y + s), (x - s * .55, y + s), (x - s * .9, y - s * .2)],
              fill=(120, 200, 255, 255), outline=PUTIH)
    d.polygon([(x, y - s * .55), (x + s * .45, y - s * .1), (x, y + s * .6), (x - s * .45, y - s * .1)], fill=(220, 245, 255, 255))


def simpan(im, nama):
    im.save(OUT / f"{nama}.png")
    print("UI:", nama)


# ------------------------------------------------------------------ layar live (kerangka tetap)
def live_dasar(nama_akun, inisial, warna, penonton, nama_file):
    im, d = kanvas()
    d.rounded_rectangle((36, 60, 560, 170), radius=55, fill=GELAP)
    avatar(d, (95, 115), 44, warna, inisial)
    d.text((155, 72), nama_akun, font=font(40), fill=PUTIH)
    d.rounded_rectangle((157, 124, 245, 160), radius=8, fill=MERAH)
    d.text((168, 124), "LIVE", font=font(28), fill=PUTIH)
    d.rounded_rectangle((760, 80, 960, 150), radius=35, fill=GELAP)
    ikon_mata(d, 810, 115)
    d.text((850, 90), penonton, font=font(38), fill=PUTIH)
    d.text((990, 80), "×", font=font(64, False), fill=PUTIH)
    d.rounded_rectangle((36, 1790, 760, 1880), radius=45, fill=GELAP)
    d.text((80, 1810), "Tulis sesuatu…", font=font(38, False), fill=(255, 255, 255, 170))
    ikon_kado(d, 860, 1835, 38)
    ikon_hati(d, 990, 1820, 42)
    simpan(im, nama_file)


# ------------------------------------------------------------------ komentar satu per satu (dianimasikan naik di CapCut)
def komentar(nama, isi, warna, inisial, nama_file, sorot=False):
    f1, f2 = font(34), font(42, False)
    im, d = kanvas(760, 190)
    d.rounded_rectangle((0, 0, 750, 180), radius=40, fill=(255, 230, 60, 200) if sorot else GELAP)
    avatar(d, (60, 90), 40, warna, inisial)
    d.text((120, 22), nama, font=f1, fill=(40, 30, 0, 255) if sorot else (255, 255, 255, 190))
    d.text((120, 72), isi, font=f2, fill=(20, 20, 20, 255) if sorot else PUTIH)
    simpan(im, nama_file)


def gift_banner(nama, barang, ikon, nama_file, warna=(255, 120, 160, 230)):
    im, d = kanvas(760, 150)
    d.rounded_rectangle((0, 0, 750, 140), radius=70, fill=warna)
    d.text((40, 18), nama, font=font(36), fill=PUTIH)
    d.text((40, 70), f"mengirim {barang}", font=font(36, False), fill=PUTIH)
    ikon(d, 660, 75, 52)
    simpan(im, nama_file)


def notif(judul, isi, nama_file, warna=(70, 70, 80)):
    im, d = kanvas(1000, 210)
    d.rounded_rectangle((0, 0, 1000, 200), radius=46, fill=(250, 250, 252, 240))
    avatar(d, (90, 100), 52, warna, "A")
    d.text((170, 40), judul, font=font(40), fill=(20, 20, 20, 255))
    d.text((170, 100), isi, font=font(36, False), fill=(60, 60, 60, 255))
    simpan(im, nama_file)


def voice_note(nama, durasi, nama_file):
    im, d = kanvas(900, 230)
    d.rounded_rectangle((0, 40, 880, 220), radius=50, fill=(220, 248, 200, 245))
    d.text((40, 0), nama, font=font(34), fill=PUTIH)
    d.polygon([(70, 95), (70, 165), (125, 130)], fill=(60, 120, 70, 255))
    for i in range(26):
        h = [18, 40, 62, 30, 70, 48, 24, 58, 36, 66][i % 10]
        d.rounded_rectangle((160 + i * 24, 130 - h / 2, 172 + i * 24, 130 + h / 2), radius=5, fill=(60, 120, 70, 255))
    d.text((800, 112), durasi, font=font(30, False), fill=(60, 90, 60, 255))
    simpan(im, nama_file)


def panggilan(nama, status, nama_file):
    im, d = kanvas()
    d.rectangle((0, 0, W, H), fill=(18, 22, 34, 235))
    avatar(d, (W // 2, 620), 170, (90, 140, 230, 255), nama[0])
    f = font(70)
    l, t, r, b = d.textbbox((0, 0), nama, font=f)
    d.text((W / 2 - (r - l) / 2, 840), nama, font=f, fill=PUTIH)
    f2 = font(44, False)
    l, t, r, b = d.textbbox((0, 0), status, font=f2)
    d.text((W / 2 - (r - l) / 2, 950), status, font=f2, fill=(255, 255, 255, 190))
    d.ellipse((W / 2 - 80, 1560, W / 2 + 80, 1720), fill=MERAH)
    d.rounded_rectangle((W / 2 - 45, 1625, W / 2 + 45, 1655), radius=12, fill=PUTIH)
    simpan(im, nama_file)


def video_call(nama_kotak, nama_file):
    """Bingkai video call 2x2 (isi kotak = render 3D tiap tokoh, ditaruh di bawah PNG ini)."""
    im, d = kanvas()
    kotak = [(20, 140, 530, 980), (550, 140, 1060, 980), (20, 1000, 530, 1840), (550, 1000, 1060, 1840)]
    for (x0, y0, x1, y1), nm in zip(kotak, nama_kotak):
        d.rounded_rectangle((x0, y0, x1, y1), radius=36, outline=PUTIH, width=6)
        d.rounded_rectangle((x0 + 20, y1 - 80, x0 + 40 + len(nm) * 22, y1 - 20), radius=20, fill=GELAP)
        d.text((x0 + 32, y1 - 76), nm, font=font(36), fill=PUTIH)
    d.rounded_rectangle((W / 2 - 150, 40, W / 2 + 150, 110), radius=35, fill=GELAP)
    d.text((W / 2 - 115, 48), "Video call • 4", font=font(38), fill=PUTIH)
    simpan(im, nama_file)


def gelembung_chat(isi, nama_file, kiri=True):
    f = font(46, False)
    l, t, r, b = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), isi, font=f)
    w = r - l + 80
    im, d = kanvas(w + 10, 130)
    d.rounded_rectangle((0, 0, w, 120), radius=44, fill=(255, 255, 255, 245) if kiri else (120, 200, 255, 245))
    d.text((40, 30), isi, font=f, fill=(20, 20, 20, 255))
    simpan(im, nama_file)


def label_fiksi():
    im, d = kanvas(360, 80)
    d.rounded_rectangle((0, 0, 350, 70), radius=14, fill=(0, 0, 0, 140))
    d.text((24, 12), "CERITA FIKSI", font=font(38), fill=(255, 255, 255, 230))
    simpan(im, "label_cerita_fiksi")


if __name__ == "__main__":
    ASEP = (240, 150, 60, 255)
    live_dasar("Asep Stum", "A", ASEP, "37", "live_asep_37")
    live_dasar("Asep Stum", "A", ASEP, "2,8 rb", "live_asep_ramai")
    live_dasar("Asep Stum", "A", ASEP, "666", "live_asep_666")          # S28: akun Asep live sendiri
    komentar("rara.fyp", "DI BELAKANG!!", (255, 120, 180, 255), "R", "kom_di_belakang")
    komentar("dimas_77", "di belakang kamu, Sep!", (90, 200, 160, 255), "D", "kom_di_belakang_sep")
    komentar("nengsalsa", "SEP NENGOK SEP 😭".replace(" 😭", "!!"), (180, 140, 255, 255), "N", "kom_nengok")
    komentar("666", "KELUAR, SEP!", (40, 40, 40, 255), "6", "kom_666_keluar")
    komentar("PakRT_asli", "Sep, aku di rumah.", (120, 120, 120, 255), "P", "kom_pakrt_asli", sorot=True)
    komentar("jule", "hantu mana hantu wkwk", (250, 220, 90, 255), "J", "kom_jule")
    gift_banner("Toko Material H. Kawe", "Karedok ×99", ikon_karedok, "gift_karedok")
    gift_banner("666", "Berlian Raksasa ×1", ikon_mawar_ganti_gift_mahal, "gift_666_termahal", warna=(90, 120, 255, 235))
    notif("Asep Stum sedang LIVE", "Rumah terbengkalai ujung gang", "notif_asep_live", warna=ASEP)
    voice_note("Pak Wowo", "0:08", "vn_pak_wowo")
    panggilan("Asep Stum", "Memanggil…", "telepon_memanggil_asep")
    panggilan("Asep Stum", "Panggilan ditolak", "telepon_ditolak_asep")
    video_call(["Jule", "Asep & Abel", "rara.fyp", "dimas_77"], "video_call_salat")
    for i, kata in enumerate(("supaya", "agar", "biar")):
        gelembung_chat(kata, f"chat_jule_{i + 1}_{kata}")
    gelembung_chat("Berani nggak live di rumah kosong?", "chat_jule_0_nantang")
    label_fiksi()
