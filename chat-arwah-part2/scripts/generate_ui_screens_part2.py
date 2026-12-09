import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

# ==========================================
# KONFIGURASI OUTPUT & RASIO LAYAR
# ==========================================
OUT_DIR = os.path.abspath("./ui_screens")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 780, 1654
ROTATE_DEG = 0


# ==========================================
# HELPER FONT & WARNA
# ==========================================
def load_font(size, bold=False):
    candidates = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT_STATUS = load_font(26, bold=True)
FONT_HEADER = load_font(34, bold=True)
FONT_TITLE = load_font(42, bold=True)
FONT_SUB = load_font(24, bold=False)
FONT_SMALL = load_font(20, bold=True)
FONT_CHAT = load_font(30, bold=False)
FONT_BIG_TIME = load_font(148, bold=True)


def text_size(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_status_bar(draw, time_str="07:18", no_service=False):
    draw.text((48, 36), time_str, fill=(235, 240, 250), font=FONT_STATUS)
    draw.rounded_rectangle((285, 28, 495, 76), radius=24, fill=(4, 5, 8))

    if no_service:
        draw.rounded_rectangle((515, 30, 682, 72), radius=12, fill=(95, 18, 22))
        draw.text((532, 36), "No Service", fill=(255, 110, 110), font=FONT_STATUS)
    else:
        for idx, bh in enumerate([10, 16, 22, 28]):
            x = 575 + idx * 12
            draw.rectangle((x, 66 - bh, x + 7, 66), fill=(230, 238, 250))
        draw.text((632, 36), "5G", fill=(230, 238, 250), font=FONT_STATUS)

    draw.rounded_rectangle((698, 40, 744, 64), radius=5, outline=(220, 225, 235), width=3)
    draw.rectangle((704, 46, 736, 58), fill=(110, 220, 140))
    draw.rectangle((746, 47, 751, 57), fill=(220, 225, 235))


def draw_thumbnail_scene(draw, x, y, w, h, variant=0, selected=False):
    """Gambar thumbnail foto malam gelap di dalam grid galeri."""
    draw.rectangle((x, y, x + w, y + h), fill=(10, 14, 24))
    if variant % 3 == 0:
        # Sudut atas lemari melihat kasur gelap
        draw.polygon([(x + 25, y + h), (x + w - 15, y + h), (x + w - 45, y + 70), (x + 55, y + 85)], fill=(22, 32, 52))
        draw.ellipse((x + 85, y + 95, x + 155, y + 145), fill=(35, 48, 72))
    elif variant % 3 == 1:
        # Siluet tidur di kasur dengan cahaya biru
        draw.rectangle((x + 15, y + 90, x + w - 15, y + h - 10), fill=(18, 26, 42))
        draw.ellipse((x + 60, y + 65, x + 135, y + 130), fill=(28, 38, 58))
    else:
        # Celah pintu kamar menganga dari lorong
        draw.rectangle((x + 10, y + 15, x + w - 10, y + h - 10), fill=(24, 20, 18))
        draw.rectangle((x + 95, y + 20, x + 138, y + h - 15), fill=(8, 12, 22))

    # Timestamp kecil di pojok thumbnail
    mins = 5 + variant
    draw.text((x + 12, y + h - 32), f"02:{mins:02d}", fill=(165, 190, 230), font=FONT_SMALL)

    if selected:
        draw.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), outline=(90, 175, 255), width=5)


def save_screen(img, name):
    if ROTATE_DEG:
        img = img.rotate(ROTATE_DEG, expand=True)
    path = os.path.join(OUT_DIR, f"{name}.png")
    img.save(path, "PNG")
    print(f"[OK] Saved {path}")


# ==========================================
# GENERATOR PER SHOT PART 2
# ==========================================
def gen_gallery_grid(shot_name, highlight_idx=None):
    img = Image.new("RGB", (W, H), (8, 10, 15))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "07:18")

    # Header Aplikasi Photos / Galeri
    d.text((42, 115), "< Albums", fill=(85, 160, 255), font=FONT_CHAT)
    d.text((42, 168), "Recents (27 Baru)", fill=(242, 246, 255), font=FONT_TITLE)
    d.text((42, 224), "Hari Ini • 02:05 - 02:14", fill=(235, 105, 105), font=FONT_SUB)

    # Grid 3x4 thumbnail
    pad = 12
    cols = 3
    cell_w = (W - pad * (cols + 1)) // cols
    cell_h = 285
    start_y = 278

    for idx in range(12):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = start_y + r * (cell_h + pad)
        draw_thumbnail_scene(d, x, y, cell_w, cell_h, variant=idx, selected=(idx == highlight_idx))

    # Tab bar bawah
    d.rectangle((0, H - 115, W, H), fill=(14, 17, 25))
    for i, tab in enumerate(["Library", "For You", "Albums", "Search"]):
        tx = 65 + i * 185
        col = (85, 160, 255) if i == 0 else (130, 140, 160)
        d.text((tx, H - 78), tab, fill=col, font=FONT_SUB)

    save_screen(img, shot_name)


def gen_S02_night():
    """Flashback malam: Lock screen 02:00 dengan notifikasi cek galeri."""
    img = Image.new("RGB", (W, H), (5, 7, 13))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "02:00", no_service=True)

    tw, _ = text_size(d, "02:00", FONT_BIG_TIME)
    d.text(((W - tw) // 2, 230), "02:00", fill=(240, 246, 255), font=FONT_BIG_TIME)

    d.rounded_rectangle((44, 620, W - 44, 855), radius=34, fill=(22, 28, 44), outline=(85, 130, 210), width=2)
    d.text((84, 660), "AFTERLIFE CHAT • sekarang", fill=(150, 175, 215), font=FONT_SUB)
    d.text((84, 705), "Bima", fill=(245, 248, 255), font=FONT_HEADER)
    d.text((84, 756), "Cek galeri maneh besok pagi.", fill=(220, 232, 252), font=FONT_CHAT)

    save_screen(img, "S02_night")


def gen_S03_and_S04():
    """Foto pertama di galeri: 02:05 AM diambil dari sudut tinggi lemari melihat kasur."""
    for name in ("S03", "S04"):
        img = Image.new("RGB", (W, H), (6, 8, 13))
        d = ImageDraw.Draw(img)
        draw_status_bar(d, "07:19")

        # Top viewer bar
        d.text((40, 118), "< Back", fill=(85, 160, 255), font=FONT_CHAT)
        t_hdr = "Hari Ini  02:05 AM"
        hw, _ = text_size(d, t_hdr, FONT_HEADER)
        d.text(((W - hw) // 2, 115), t_hdr, fill=(240, 245, 255), font=FONT_HEADER)

        # Frame foto utama (sudut tinggi melihat kasur gelap + siluet tidur)
        vx1, vy1, vx2, vy2 = 28, 200, W - 28, 1340
        d.rectangle((vx1, vy1, vx2, vy2), fill=(11, 15, 25), outline=(45, 55, 75), width=2)
        # Perspektif kasur dari atas lemari
        d.polygon([(110, vy2 - 40), (W - 70, vy2 - 40), (W - 140, 420), (190, 460)], fill=(20, 30, 48))
        # Bantal & sosok tidur membelakangi
        d.rounded_rectangle((230, 485, 540, 610), radius=35, fill=(36, 46, 68))
        d.ellipse((280, 560, 495, 860), fill=(16, 22, 34))
        # Garis cahaya bulan dari jendela
        d.polygon([(vx1 + 10, 680), (260, 740), (220, 960), (vx1 + 10, 910)], fill=(28, 44, 72))

        # Timestamp kamera merah di pojok bawah foto
        d.text((55, vy2 - 55), "IMG_0205.JPG  •  02:05:14", fill=(255, 110, 110), font=FONT_SUB)

        # Filmstrip bawah
        for i in range(6):
            fx = 36 + i * 120
            draw_thumbnail_scene(d, fx, 1385, 108, 130, variant=i, selected=(i == 0))

        save_screen(img, name)


def gen_S05():
    """Swipe cepat menuju foto paling akhir (thumbnail terakhir tersorot)."""
    gen_gallery_grid("S05", highlight_idx=11)


def gen_S06_and_S07():
    """Foto terakhir: celah pintu kamar sedikit terbuka dari arah luar lorong (02:14 AM)."""
    for name in ("S06", "S07"):
        img = Image.new("RGB", (W, H), (5, 7, 12))
        d = ImageDraw.Draw(img)
        draw_status_bar(d, "07:20")

        d.text((40, 118), "< Back", fill=(85, 160, 255), font=FONT_CHAT)
        t_hdr = "Hari Ini  02:14 AM  (27/27)"
        hw, _ = text_size(d, t_hdr, FONT_HEADER)
        d.text(((W - hw) // 2, 115), t_hdr, fill=(255, 120, 120), font=FONT_HEADER)

        # Frame foto utama: pintu kamar menganga dari lorong luar
        vx1, vy1, vx2, vy2 = 28, 200, W - 28, 1340
        d.rectangle((vx1, vy1, vx2, vy2), fill=(18, 15, 13), outline=(140, 45, 50), width=3)
        # Daun pintu kiri tertutup sebagian
        d.polygon([(vx1, vy1), (425, vy1 + 40), (425, vy2 - 40), (vx1, vy2)], fill=(32, 22, 16))
        # Celah gelap kamar di sebelah kanan daun pintu + siluet kasur di dalam
        d.rectangle((425, vy1 + 25, 575, vy2 - 25), fill=(7, 10, 18))
        d.polygon([(435, 920), (570, 900), (570, 1180), (435, 1210)], fill=(18, 28, 46))
        # Kusen pintu kanan
        d.rectangle((575, vy1, vx2, vy2), fill=(26, 20, 16))

        d.text((55, vy2 - 55), "IMG_0214.JPG  •  02:14:49", fill=(255, 110, 110), font=FONT_SUB)

        for i in range(6):
            fx = 36 + i * 120
            draw_thumbnail_scene(d, fx, 1385, 108, 130, variant=i + 6, selected=(i == 5))

        save_screen(img, name)


def gen_S08():
    """Panel Info / Metadata EXIF + Peta Mini Pin Lokasi Pemakaman."""
    img = Image.new("RGB", (W, H), (10, 12, 18))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "07:21")

    # Preview foto kecil di atas + Sheet Info EXIF di bawah
    d.rectangle((190, 110, W - 190, 420), fill=(14, 18, 28), outline=(55, 65, 85), width=2)
    d.text((255, 245), "IMG_0214.JPG", fill=(180, 195, 220), font=FONT_HEADER)

    # Kartu Metadata EXIF
    d.rounded_rectangle((32, 455, W - 32, H - 55), radius=36, fill=(20, 24, 34), outline=(65, 76, 98), width=2)
    d.text((68, 495), "Info & Lokasi Foto", fill=(242, 246, 255), font=FONT_TITLE)
    d.text((68, 558), "Minggu • 02:14:49 WIB", fill=(170, 182, 205), font=FONT_CHAT)
    d.text((68, 604), "Kamera Depan/Belakang • 26mm f/1.6", fill=(135, 148, 172), font=FONT_SUB)

    # Peta Mini Gelap dengan Pin Lokasi Pemakaman
    mx1, my1, mx2, my2 = 64, 675, W - 64, 1230
    d.rounded_rectangle((mx1, my1, mx2, my2), radius=26, fill=(15, 22, 30), outline=(50, 68, 86), width=2)
    # Jalan & blok peta
    d.line((mx1 + 20, my1 + 180, mx2 - 20, my1 + 320), fill=(48, 60, 74), width=14)
    d.line((mx1 + 240, my1 + 20, mx1 + 170, my2 - 20), fill=(48, 60, 74), width=12)
    # Area hijau gelap pemakaman
    d.rounded_rectangle((mx1 + 260, my1 + 70, mx2 - 45, my1 + 275), radius=18, fill=(18, 42, 32))
    d.text((mx1 + 285, my1 + 92), "AREA PEMAKAMAN", fill=(115, 195, 145), font=FONT_SMALL)

    # Pin Lokasi Merah Menyala di Tengah Pemakaman
    px, py = mx1 + 410, my1 + 195
    d.ellipse((px - 36, py - 36, px + 36, py + 36), fill=(140, 28, 34))
    d.ellipse((px - 18, py - 18, px + 18, py + 18), fill=(255, 75, 75))

    # Banner Alamat GPS
    d.rounded_rectangle((64, 1265, W - 64, 1465), radius=24, fill=(58, 18, 22), outline=(215, 65, 72), width=3)
    d.text((96, 1295), "LOKASI GPS TERDETEKSI:", fill=(255, 145, 145), font=FONT_SUB)
    d.text((96, 1340), "TPU Blok Selatan (Makam Bima)", fill=(255, 240, 240), font=FONT_HEADER)
    d.text((96, 1395), "-6.89142, 107.61065 • 4.2 km", fill=(215, 175, 175), font=FONT_SUB)

    save_screen(img, "S08")


def gen_S09():
    """Layar mati / hitam pekat."""
    img = Image.new("RGB", (W, H), (2, 3, 5))
    save_screen(img, "S09")


def gen_S10():
    """Settings -> Privacy & Security -> Camera & Photos (Izin Dimatikan)."""
    img = Image.new("RGB", (W, H), (12, 14, 20))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "13:40")

    d.text((40, 118), "< Privacy & Security", fill=(85, 160, 255), font=FONT_CHAT)
    d.text((42, 178), "Camera & Photos Access", fill=(242, 246, 255), font=FONT_TITLE)

    sub = "Aplikasi yang meminta izin akses kamera dan galeri foto:"
    for idx, line in enumerate(textwrap.wrap(sub, width=38)):
        d.text((42, 245 + idx * 36), line, fill=(145, 158, 180), font=FONT_SUB)

    apps = [
        ("Unknown_Service.apk", "Akses Ditolak", False, True),
        ("Instagram", "Hanya Foto Dipilih", True, False),
        ("WhatsApp", "Hanya Foto Dipilih", True, False),
        ("CapCut", "Saat Digunakan", True, False),
    ]

    y = 360
    for app_name, desc, is_on, danger in apps:
        bg = (46, 18, 22) if danger else (24, 28, 38)
        outline = (195, 60, 68) if danger else (48, 56, 72)
        d.rounded_rectangle((40, y, W - 40, y + 145), radius=26, fill=bg, outline=outline, width=2)
        d.text((74, y + 28), app_name, fill=(255, 220, 220) if danger else (238, 242, 250), font=FONT_HEADER)
        d.text((74, y + 82), desc, fill=(255, 120, 120) if danger else (140, 152, 175), font=FONT_SUB)

        # Toggle switch iOS
        tx1, ty1, tx2, ty2 = W - 165, y + 46, W - 72, y + 98
        t_col = (52, 199, 89) if is_on else (68, 74, 88)
        d.rounded_rectangle((tx1, ty1, tx2, ty2), radius=26, fill=t_col)
        knob_x = tx2 - 46 if is_on else tx1 + 6
        d.ellipse((knob_x, ty1 + 6, knob_x + 40, ty2 - 6), fill=(245, 248, 255))
        y += 172

    save_screen(img, "S10")


def main():
    gen_gallery_grid("S01", highlight_idx=0)
    gen_S02_night()
    gen_gallery_grid("S02", highlight_idx=0)
    gen_S03_and_S04()
    gen_S05()
    gen_S06_and_S07()
    gen_S08()
    gen_S09()
    gen_S10()
    print(f"[DONE] 11 layar UI Part 2 siap di: {OUT_DIR}")


if __name__ == "__main__":
    main()