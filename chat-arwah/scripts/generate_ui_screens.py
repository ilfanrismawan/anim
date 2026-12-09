import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

# ==========================================
# KONFIGURASI OUTPUT & RASIO LAYAR
# ==========================================
OUT_DIR = os.path.abspath("./ui_screens")
os.makedirs(OUT_DIR, exist_ok=True)

# Rasio persis 0.066 : 0.140 (mesh Phone_Screen di Blender)
W, H = 780, 1654

# Ubah ke 90, 180, atau 270 jika tekstur terbalik/miring di UV mesh Blender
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
FONT_SUB = load_font(24, bold=False)
FONT_CHAT = load_font(32, bold=False)
FONT_CHAT_BOLD = load_font(34, bold=True)
FONT_BIG_TIME = load_font(150, bold=True)
FONT_DATE = load_font(32, bold=False)
FONT_BTN = load_font(34, bold=True)


def text_size(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_status_bar(draw, time_str="00:00", no_service=False):
    # Jam di kiri atas
    draw.text((48, 36), time_str, fill=(235, 240, 250), font=FONT_STATUS)

    # Dynamic Island / Notch
    draw.rounded_rectangle((285, 28, 495, 76), radius=24, fill=(4, 5, 8))

    # Kanan atas: Sinyal / No Service + Baterai
    if no_service:
        # Highlight merah redup agar jelas terbaca saat Rack Focus di Shot S06
        draw.rounded_rectangle((515, 30, 682, 72), radius=12, fill=(95, 18, 22))
        draw.text((532, 36), "No Service", fill=(255, 110, 110), font=FONT_STATUS)
    else:
        # Bar sinyal aktif
        for idx, bh in enumerate([10, 16, 22, 28]):
            x = 575 + idx * 12
            draw.rectangle((x, 66 - bh, x + 7, 66), fill=(230, 238, 250))
        draw.text((632, 36), "4G", fill=(230, 238, 250), font=FONT_STATUS)

    # Ikon baterai
    draw.rounded_rectangle((698, 40, 744, 64), radius=5, outline=(220, 225, 235), width=3)
    draw.rectangle((704, 46, 726, 58), fill=(220, 80, 80) if no_service else (110, 220, 140))
    draw.rectangle((746, 47, 751, 57), fill=(220, 225, 235))


def draw_chat_chrome(draw, contact="Bima (Almarhum)", status_text="Online", cold=False):
    header_bg = (14, 18, 28) if cold else (22, 26, 36)
    draw.rectangle((0, 96, W, 215), fill=header_bg)
    draw.line((0, 215, W, 215), fill=(40, 48, 65), width=2)

    # Avatar lingkaran inisial
    draw.ellipse((44, 118, 120, 194), fill=(48, 58, 78))
    draw.text((70, 134), "B", fill=(220, 230, 245), font=FONT_HEADER)

    # Nama & status
    draw.text((142, 120), contact, fill=(240, 244, 252), font=FONT_HEADER)
    st_color = (120, 225, 160) if status_text == "Online" else (255, 115, 115)
    draw.text((142, 164), status_text, fill=st_color, font=FONT_SUB)

    # Input bar bawah
    draw.rectangle((0, H - 135, W, H), fill=header_bg)
    draw.rounded_rectangle((36, H - 105, W - 125, H - 35), radius=32, fill=(32, 38, 52))
    draw.text((68, H - 86), "Tulis pesan...", fill=(120, 130, 150), font=FONT_SUB)
    draw.ellipse((W - 104, H - 104, W - 36, H - 36), fill=(45, 105, 215))


def draw_bubble(draw, y, text, outgoing=False, highlight=False):
    wrapped = textwrap.wrap(text, width=26)
    font = FONT_CHAT_BOLD if highlight else FONT_CHAT
    line_h = 44
    pad_x, pad_y = 28, 22

    max_w = max(text_size(draw, line, font)[0] for line in wrapped)
    box_w = min(max_w + pad_x * 2, 580)
    box_h = len(wrapped) * line_h + pad_y * 2

    if outgoing:
        x1 = W - 40 - box_w
        x2 = W - 40
        bg = (38, 92, 185)
        fg = (245, 248, 255)
    else:
        x1 = 40
        x2 = 40 + box_w
        bg = (45, 22, 30) if highlight else (30, 36, 50)
        fg = (255, 235, 235) if highlight else (232, 238, 248)

    outline = (210, 65, 75) if highlight else None
    draw.rounded_rectangle((x1, y, x2, y + box_h), radius=26, fill=bg, outline=outline, width=3 if outline else 0)

    cy = y + pad_y
    for line in wrapped:
        draw.text((x1 + pad_x, cy), line, fill=fg, font=font)
        cy += line_h

    return y + box_h + 26


def draw_typing_bubble(draw, y):
    x1, x2 = 40, 290
    box_h = 84
    draw.rounded_rectangle((x1, y, x2, y + box_h), radius=26, fill=(28, 38, 58), outline=(90, 165, 255), width=3)
    draw.text((x1 + 30, y + 22), "typing...", fill=(140, 200, 255), font=FONT_CHAT_BOLD)
    return y + box_h + 26


def save_screen(img, shot_id):
    if ROTATE_DEG:
        img = img.rotate(ROTATE_DEG, expand=True)
    path = os.path.join(OUT_DIR, f"{shot_id}.png")
    img.save(path, "PNG")
    print(f"[OK] Saved {path}")


# ==========================================
# GENERATOR PER SHOT (S01 - S10)
# ==========================================
def gen_S01():
    """Hook: Splash / pop-up aplikasi gelap 'AFTERLIFE CHAT' jam 00:00."""
    img = Image.new("RGB", (W, H), (8, 10, 16))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "00:00", no_service=False)

    # Ikon aplikasi bercahaya di tengah
    cx, cy = W // 2, 560
    d.ellipse((cx - 115, cy - 115, cx + 115, cy + 115), fill=(18, 26, 44), outline=(75, 130, 235), width=4)
    d.ellipse((cx - 75, cy - 75, cx + 75, cy + 75), fill=(30, 46, 78))
    d.text((cx - 32, cy - 28), "...", fill=(180, 215, 255), font=load_font(64, bold=True))

    title = "AFTERLIFE CHAT"
    tw, _ = text_size(d, title, load_font(48, bold=True))
    d.text(((W - tw) // 2, 740), title, fill=(235, 242, 255), font=load_font(48, bold=True))

    sub = "Hubungi mereka yang telah pergi"
    sw, _ = text_size(d, sub, FONT_SUB)
    d.text(((W - sw) // 2, 810), sub, fill=(140, 155, 185), font=FONT_SUB)

    # Pop-up tombol CONNECT
    d.rounded_rectangle((110, 980, W - 110, 1280), radius=34, fill=(16, 20, 32), outline=(55, 70, 105), width=2)
    msg = "Izinkan koneksi sesi malam?"
    mw, _ = text_size(d, msg, FONT_CHAT)
    d.text(((W - mw) // 2, 1035), msg, fill=(210, 220, 238), font=FONT_CHAT)

    d.rounded_rectangle((180, 1130, W - 180, 1225), radius=46, fill=(45, 105, 225))
    bw, _ = text_size(d, "CONNECT", FONT_BTN)
    d.text(((W - bw) // 2, 1157), "CONNECT", fill=(255, 255, 255), font=FONT_BTN)

    save_screen(img, "S01")


def gen_S02():
    """Setup: Chat hangat terasa persis seperti sahabat almarhum."""
    img = Image.new("RGB", (W, H), (14, 17, 24))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "00:03", no_service=False)
    draw_chat_chrome(d, "Bima", "Online", cold=False)

    y = 260
    y = draw_bubble(d, y, "Bim, gw kangen banget jir...", outgoing=True)
    y = draw_bubble(d, y, "Santai bro, gw masih di sini kok.", outgoing=False)
    y = draw_bubble(d, y, "Maneh masih suka begadang sambil nyetel lagu lama ya?", outgoing=False)
    y = draw_bubble(d, y, "Anjir kok maneh masih inget persis gaya ngomongnya...", outgoing=True)
    draw_bubble(d, y, "Inget dong. Kan gw tau semua kebiasaan maneh.", outgoing=False)

    save_screen(img, "S02")


def gen_S03():
    """Re-hook #1: Lampu kamar baru mati, suasana chat mendadak dingin."""
    img = Image.new("RGB", (W, H), (9, 12, 19))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "00:05", no_service=False)
    draw_chat_chrome(d, "Bima", "Online", cold=True)

    y = 260
    y = draw_bubble(d, y, "Anjir kok maneh masih inget persis gaya ngomongnya...", outgoing=True)
    y = draw_bubble(d, y, "Inget dong. Kan gw tau semua kebiasaan maneh.", outgoing=False)
    y = draw_bubble(d, y, "Bentaran ya gw matiin lampu dulu biar enak tidur.", outgoing=True)
    draw_typing_bubble(d, y + 20)

    save_screen(img, "S03")


def gen_S04():
    """Chat ngaco: 'Kok lampu kamar maneh dimatiin? Gelap banget di sini.'"""
    img = Image.new("RGB", (W, H), (8, 10, 16))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "00:05", no_service=False)
    draw_chat_chrome(d, "Bima", "Online", cold=True)

    y = 280
    y = draw_bubble(d, y, "Inget dong. Kan gw tau semua kebiasaan maneh.", outgoing=False)
    y = draw_bubble(d, y, "Kok lampu kamar maneh dimatiin? Gelap banget di sini.", outgoing=False, highlight=True)
    draw_bubble(d, y, "Hah? Lu tau dari mana lampu kamar gw mati??", outgoing=True)

    save_screen(img, "S04")


def gen_S05():
    """Control Center (gaya iOS Liquid Glass gelap): Wi-Fi & Cellular Data dimatikan."""
    img = Image.new("RGB", (W, H), (10, 13, 20))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "00:06", no_service=True)

    # Panel konektivitas (2x2 tombol besar)
    d.rounded_rectangle((46, 170, 380, 504), radius=42, fill=(28, 34, 48), outline=(65, 78, 105), width=2)

    tiles = [
        (128, 252, "AIR", (235, 145, 45)),   # Airplane ON (Oranye)
        (296, 252, "DATA", (55, 62, 78)),    # Cellular OFF
        (128, 420, "WI-FI", (55, 62, 78)),   # Wi-Fi OFF
        (296, 420, "BT", (55, 62, 78)),      # Bluetooth OFF
    ]
    for cx, cy, label, color in tiles:
        d.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=color)
        tw, th = text_size(d, label, FONT_SUB)
        d.text((cx - tw // 2, cy - th // 2), label, fill=(235, 240, 250), font=FONT_SUB)

    # Panel media kanan (kosong / paused)
    d.rounded_rectangle((406, 170, W - 46, 504), radius=42, fill=(24, 29, 42), outline=(60, 72, 95), width=2)
    d.text((462, 315), "Not Playing", fill=(130, 142, 165), font=FONT_HEADER)

    # Banner status bawah jelas terbaca
    d.rounded_rectangle((46, 560, W - 46, 710), radius=34, fill=(65, 18, 24), outline=(195, 60, 68), width=3)
    msg1 = "Wi-Fi & Data Seluler: MATI"
    msg2 = "Status Jaringan: No Service"
    w1, _ = text_size(d, msg1, FONT_HEADER)
    w2, _ = text_size(d, msg2, FONT_SUB)
    d.text(((W - w1) // 2, 592), msg1, fill=(255, 225, 225), font=FONT_HEADER)
    d.text(((W - w2) // 2, 646), msg2, fill=(255, 130, 130), font=FONT_SUB)

    # Slider brightness & volume dekoratif
    d.rounded_rectangle((410, 765, 540, 1140), radius=36, fill=(32, 38, 52))
    d.rounded_rectangle((410, 960, 540, 1140), radius=36, fill=(210, 220, 240))
    d.rounded_rectangle((580, 765, 710, 1140), radius=36, fill=(32, 38, 52))
    d.rounded_rectangle((580, 1020, 710, 1140), radius=36, fill=(140, 155, 180))

    save_screen(img, "S05")


def gen_S06():
    """Rack focus: Status No Service di atas, tapi di bawah tetap muncul 'typing...'."""
    img = Image.new("RGB", (W, H), (7, 9, 15))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "00:06", no_service=True)
    draw_chat_chrome(d, "Bima", "No Connection", cold=True)

    y = 280
    y = draw_bubble(d, y, "Kok lampu kamar maneh dimatiin? Gelap banget di sini.", outgoing=False)
    y = draw_bubble(d, y, "Hah? Lu tau dari mana lampu kamar gw mati??", outgoing=True)

    # Banner offline tipis di tengah
    d.rounded_rectangle((170, y + 30, W - 170, y + 86), radius=20, fill=(55, 18, 22))
    txt = "Tidak ada koneksi internet"
    tw, _ = text_size(d, txt, FONT_SUB)
    d.text(((W - tw) // 2, y + 43), txt, fill=(255, 135, 135), font=FONT_SUB)

    # Bubble typing... jelas di bawah layar (target rack focus)
    draw_typing_bubble(d, H - 280)

    save_screen(img, "S06")


def gen_S07_and_S08():
    """Pesan klimaks: 'Jangan nengok ke lemari.' dengan status tetap No Service."""
    for shot_id, bg_col in [("S07", (6, 8, 14)), ("S08", (4, 6, 11))]:
        img = Image.new("RGB", (W, H), bg_col)
        d = ImageDraw.Draw(img)
        draw_status_bar(d, "00:07", no_service=True)
        draw_chat_chrome(d, "Bima", "No Connection", cold=True)

        y = 300
        y = draw_bubble(d, y, "Kok lampu kamar maneh dimatiin? Gelap banget di sini.", outgoing=False)
        y = draw_bubble(d, y, "Hah? Lu tau dari mana lampu kamar gw mati??", outgoing=True)
        draw_bubble(d, y + 60, "Jangan nengok ke lemari.", outgoing=False, highlight=True)

        save_screen(img, shot_id)


def gen_S09():
    """Pagi hari: Pop-up konfirmasi Uninstall / Delete App di layar Home."""
    img = Image.new("RGB", (W, H), (26, 36, 54))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "07:15", no_service=False)

    # Grid ikon aplikasi latar belakang (redup)
    for row in range(4):
        for col in range(4):
            x = 70 + col * 172
            y = 190 + row * 190
            d.rounded_rectangle((x, y, x + 124, y + 124), radius=28, fill=(44, 56, 78))

    # Overlay gelap + Modal Uninstall
    d.rounded_rectangle((95, 580, W - 95, 1080), radius=38, fill=(22, 26, 36), outline=(85, 96, 120), width=2)
    t1 = 'Remove "Afterlife Chat"?'
    t2 = "Menghapus aplikasi ini juga akan"
    t3 = "menghapus seluruh datanya."
    for idx, (txt, font, col) in enumerate([
        (t1, FONT_HEADER, (245, 248, 255)),
        (t2, FONT_SUB, (175, 185, 205)),
        (t3, FONT_SUB, (175, 185, 205)),
    ]):
        tw, _ = text_size(d, txt, font)
        d.text(((W - tw) // 2, 645 + idx * 52), txt, fill=col, font=font)

    # Tombol Delete App (Merah)
    d.line((95, 860, W - 95, 860), fill=(55, 62, 80), width=2)
    btn_del = "Delete App"
    bw, _ = text_size(d, btn_del, FONT_BTN)
    d.text(((W - bw) // 2, 895), btn_del, fill=(255, 82, 82), font=FONT_BTN)

    # Tombol Cancel
    d.line((95, 970, W - 95, 970), fill=(55, 62, 80), width=2)
    btn_can = "Cancel"
    cw, _ = text_size(d, btn_can, FONT_BTN)
    d.text(((W - cw) // 2, 1002), btn_can, fill=(130, 175, 255), font=FONT_BTN)

    save_screen(img, "S09")


def gen_S10():
    """Ending: Lock Screen gelap jam 02:00 menyala sendiri dengan 1 notifikasi Part 2."""
    img = Image.new("RGB", (W, H), (5, 7, 13))
    d = ImageDraw.Draw(img)
    draw_status_bar(d, "02:00", no_service=True)

    date_str = "Minggu, 30 November"
    dw, _ = text_size(d, date_str, FONT_DATE)
    d.text(((W - dw) // 2, 200), date_str, fill=(175, 190, 215), font=FONT_DATE)

    time_str = "02:00"
    tw, _ = text_size(d, time_str, FONT_BIG_TIME)
    d.text(((W - tw) // 2, 245), time_str, fill=(240, 246, 255), font=FONT_BIG_TIME)

    # Kartu notifikasi tunggal (padahal app sudah di-uninstall)
    d.rounded_rectangle((44, 650, W - 44, 875), radius=34, fill=(22, 28, 44), outline=(75, 115, 190), width=2)
    d.rounded_rectangle((74, 690, 146, 762), radius=16, fill=(38, 52, 86))
    d.text((92, 704), "...", fill=(185, 215, 255), font=FONT_HEADER)

    d.text((168, 686), "AFTERLIFE CHAT", fill=(150, 175, 215), font=FONT_SUB)
    d.text((W - 185, 686), "sekarang", fill=(130, 145, 175), font=FONT_SUB)
    d.text((168, 728), "Bima", fill=(245, 248, 255), font=FONT_HEADER)
    d.text((168, 778), "Cek galeri maneh besok pagi.", fill=(215, 228, 248), font=FONT_CHAT)

    save_screen(img, "S10")


def main():
    gen_S01()
    gen_S02()
    gen_S03()
    gen_S04()
    gen_S05()
    gen_S06()
    gen_S07_and_S08()
    gen_S09()
    gen_S10()
    print(f"[DONE] 10 layar UI siap di: {OUT_DIR}")


if __name__ == "__main__":
    main()