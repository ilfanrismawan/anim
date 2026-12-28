"""Diegetic phone UI textures for begadang-subuh (run with normal Python + Pillow, NOT Blender).

python scripts/make_ui.py  ->  assets/tex/ui_*.png
- Landscape game screens: 1654x780 (screen plane 0.140 x 0.066 m, rotated 90 deg in Blender)
- Portrait screens:       780x1654 (screen plane 0.066 x 0.140 m)
Generic fantasy game UI built from shapes (no real game UI / logos / characters).
All on-screen text in Bahasa Indonesia (channel rule 8, 9 Des 2026).
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = pathlib.Path(r"D:\Anim\video\begadang-subuh\assets\tex")
OUT.mkdir(parents=True, exist_ok=True)
LAND = (1654, 780)
PORT = (780, 1654)


def font(size, bold=True):
    for name in (("seguisb.ttf", "segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(rf"C:\Windows\Fonts\{name}", size)
        except OSError:
            continue
    return ImageFont.load_default()


def rrect(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def centered(d, xy, text, f, fill):
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    d.text((xy[0] - (r - l) / 2, xy[1] - (b - t) / 2 - t), text, font=f, fill=fill)


# ------------------------------------------------------------------ game (landscape)
def game_base(dim=1.0):
    w, h = LAND
    im = Image.new("RGB", LAND, (20, 28, 40))
    d = ImageDraw.Draw(im)
    # arena floor: diagonal tiles in two team colours
    for i in range(-10, 30):
        for j in range(-4, 12):
            x = i * 110 + j * 55
            y = j * 80
            c = (34, 52, 62) if (i + j) % 2 else (40, 60, 70)
            d.polygon([(x, y), (x + 110, y), (x + 165, y + 80), (x + 55, y + 80)], fill=c)
    # lane / river
    d.line([(0, h * 0.75), (w, h * 0.25)], fill=(40, 90, 120), width=60)
    # towers
    for (x, y, c) in ((260, 560, (70, 150, 230)), (1400, 210, (230, 80, 80))):
        d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=c)
        d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(240, 240, 240))
    # two blob heroes + hp bars
    for (x, y, c) in ((760, 430, (90, 190, 255)), (930, 340, (255, 110, 100))):
        d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=c)
        d.ellipse((x - 14, y - 16, x - 2, y - 2), fill=(255, 255, 255))
        d.ellipse((x + 6, y - 16, x + 18, y - 2), fill=(255, 255, 255))
        rrect(d, (x - 50, y - 70, x + 50, y - 56), 6, (30, 30, 30))
        rrect(d, (x - 48, y - 68, x + 20, y - 58), 5, (110, 230, 120))
    # HUD: joystick + skill buttons
    d.ellipse((90, 480, 330, 720), outline=(220, 230, 240), width=6)
    d.ellipse((165, 555, 255, 645), fill=(220, 230, 240))
    for (x, y, r) in ((1460, 600, 85), (1300, 650, 55), (1340, 500, 55), (1480, 440, 55)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(60, 70, 90), outline=(240, 200, 90), width=6)
    # top bar: score + timer + rank badge
    rrect(d, (620, 18, 1034, 86), 20, (10, 14, 22))
    centered(d, (827, 52), "12  -  14   |   18:42", font(40), (240, 240, 240))
    rrect(d, (40, 22, 300, 86), 18, (120, 70, 200))
    centered(d, (170, 54), "RANK: EMAS", font(34), (255, 240, 200))
    if dim < 1.0:
        im = Image.eval(im, lambda v: int(v * dim))
    return im


def voice_bubble(im, name, text, y=150, colour=(255, 214, 90)):
    d = ImageDraw.Draw(im)
    f = font(46)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    w = r - l + 190
    x0 = 1654 - w - 40
    rrect(d, (x0, y, x0 + w, y + 120), 40, (15, 18, 26), outline=colour, width=5)
    # mic icon + speaking ring
    cx, cy = x0 + 70, y + 60
    d.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), outline=colour, width=6)
    rrect(d, (cx - 12, cy - 26, cx + 12, cy + 12), 12, colour)
    d.arc((cx - 22, cy - 10, cx + 22, cy + 26), 0, 180, fill=colour, width=5)
    d.text((x0 + 130, y + 10), name, font=font(30), fill=colour)
    d.text((x0 + 130, y + 44), text, font=f, fill=(250, 250, 250))
    return im


def gas_button(im, pressed=False):
    d = ImageDraw.Draw(im)
    c = (80, 220, 120) if not pressed else (40, 150, 80)
    rrect(d, (720, 620, 940, 730), 34, c, outline=(255, 255, 255), width=5)
    centered(d, (830, 675), "GAS", font(56), (255, 255, 255))
    return im


def kalah(im):
    ov = Image.new("RGBA", im.size, (60, 0, 0, 150))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    centered(d, (827, 360), "KALAH", font(220), (255, 90, 90))
    centered(d, (827, 500), "Rank turun -1 bintang", font(46, bold=False), (255, 220, 220))
    return im


# ------------------------------------------------------------------ portrait screens
def port_base(top=(18, 20, 34), bottom=(40, 30, 70)):
    im = Image.new("RGB", PORT)
    d = ImageDraw.Draw(im)
    for y in range(PORT[1]):
        t = y / PORT[1]
        d.line([(0, y), (PORT[0], y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    # status bar
    d.text((40, 24), "", font=font(30), fill=(230, 230, 230))
    rrect(d, (640, 30, 720, 58), 8, None, outline=(230, 230, 230), width=3)
    rrect(d, (646, 36, 690, 52), 4, (230, 230, 230))
    return im


def lockscreen(time_txt, date_txt):
    im = port_base()
    d = ImageDraw.Draw(im)
    centered(d, (390, 300), time_txt, font(200), (245, 245, 250))
    centered(d, (390, 440), date_txt, font(44, bold=False), (210, 210, 225))
    return im


def notif(im, app, title, body, y=620):
    d = ImageDraw.Draw(im)
    rrect(d, (40, y, 740, y + 230), 40, (235, 236, 242))
    d.ellipse((70, y + 30, 150, y + 110), fill=(60, 200, 120))
    centered(d, (110, y + 70), "J", font(50), (255, 255, 255))
    d.text((175, y + 30), app, font=font(30, bold=False), fill=(90, 90, 100))
    d.text((175, y + 70), title, font=font(46), fill=(20, 20, 28))
    d.text((70, y + 140), body, font=font(46, bold=False), fill=(30, 30, 40))
    return im


def alarm():
    im = lockscreen("05:00", "Selasa, 15 Desember")
    d = ImageDraw.Draw(im)
    rrect(d, (90, 700, 690, 900), 50, (255, 160, 60))
    centered(d, (390, 760), "ALARM", font(70), (40, 20, 0))
    centered(d, (390, 840), "Bangun, sekolah!", font(46, bold=False), (40, 20, 0))
    for i, (x, lab) in enumerate(((220, "Tunda"), (560, "Stop"))):
        d.ellipse((x - 100, 1320, x + 100, 1520), fill=(70, 70, 90) if i == 0 else (230, 70, 70))
        centered(d, (x, 1420), lab, font(44), (255, 255, 255))
    return im


def chat_mabar():
    im = port_base(top=(236, 229, 221), bottom=(236, 229, 221))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 780, 190), fill=(30, 120, 90))
    d.ellipse((40, 80, 130, 170), fill=(250, 230, 200))
    centered(d, (85, 125), "J", font(50), (30, 120, 90))
    d.text((160, 92), "Jule", font=font(50), fill=(255, 255, 255))
    d.text((160, 146), "online", font=font(28, bold=False), fill=(210, 240, 225))
    # old messages
    rrect(d, (40, 260, 560, 370), 30, (255, 255, 255))
    d.text((70, 285), "Ngantuk parah...", font=font(42, bold=False), fill=(30, 30, 30))
    rrect(d, (330, 410, 740, 520), 30, (210, 250, 200))
    d.text((360, 435), "Sama, wkwk", font=font(42, bold=False), fill=(30, 30, 30))
    # new message (hero)
    rrect(d, (40, 580, 720, 790), 34, (255, 255, 255), outline=(30, 160, 110), width=6)
    d.text((75, 610), "Mabar lagi yuk,", font=font(54), fill=(20, 20, 20))
    d.text((75, 690), "tanggung rank.", font=font(54), fill=(20, 20, 20))
    d.text((560, 750), "16.05", font=font(26, bold=False), fill=(120, 120, 120))
    rrect(d, (30, 1520, 750, 1620), 50, (255, 255, 255))
    d.text((80, 1548), "Ketik pesan", font=font(38, bold=False), fill=(150, 150, 150))
    return im


def satu_lagi_lock():
    im = lockscreen("02:47", "Rabu, 16 Desember")
    return notif(im, "Chat  ·  sekarang", "Jule", "sekali lagi?")


def satu_lagi_morning():
    im = lockscreen("06:10", "Kamis, 17 Desember")
    return notif(im, "Chat  ·  sekarang", "Jule", "sekali lagi?")


def save(im, name):
    p = OUT / name
    if im.size[0] > im.size[1]:
        im = im.transpose(Image.ROTATE_270)      # PHONE_Screen UVs are portrait: landscape UI is stored turned
    im.save(p)
    print("wrote", p, im.size)


def main():
    save(game_base(), "ui_game.png")
    save(gas_button(voice_bubble(game_base(), "Jule  (voice)", "Satu lagi dong. Tanggung.")), "ui_game_vc.png")
    save(gas_button(voice_bubble(game_base(), "Jule  (voice)", "Satu lagi dong. Tanggung."), pressed=True), "ui_game_gas.png")
    save(voice_bubble(kalah(game_base()), "Jule  (voice)", "WOI! Kamu ketiduran?! Kita kalah!", colour=(255, 120, 90)), "ui_kalah.png")
    save(alarm(), "ui_alarm.png")
    save(chat_mabar(), "ui_chat_mabar.png")
    save(satu_lagi_lock(), "ui_notif_satu_lagi.png")
    save(satu_lagi_morning(), "ui_notif_pagi.png")
    save(Image.new("RGB", PORT, (0, 0, 0)), "ui_off.png")


if __name__ == "__main__":
    main()
