"""Compose raw renders into stickers: white die-cut outline, soft shadow, bold text.

Usage: python sticker-langganan/scripts/compose_stickers.py
Outputs:
  export/dengan_teks/<id>.png      512x512 (sticker)
  export/tanpa_teks/<id>.png       512x512 (emote / sticker tanpa teks)
  export/kecil_200/<id>.png        200x200 versi tanpa teks (emote kecil)
  preview_sheet.png                lembar preview semua sticker
"""
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parents[2] / "Assets/sticker-langganan"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sticker_list import STICKERS  # noqa: E402

RAW = HERE / "raw"
OUT = HERE / "export"
FONT = r"C:\Windows\Fonts\seguibl.ttf"
W = 1024                      # working size, downscaled at the end
OUTLINE = 22                  # white die-cut border (px at 1024)
TEXT_FILL = (255, 214, 64)
TEXT_STROKE = (38, 22, 52)


def die_cut(rgba, border):
    """Paste rgba on a white rounded silhouette grown by `border` px, plus a soft drop shadow."""
    a = rgba.getchannel("A")
    grown = a.filter(ImageFilter.GaussianBlur(border * 0.55)).point(lambda v: 255 if v > 6 else 0)
    grown = grown.filter(ImageFilter.GaussianBlur(1.2))
    shadow = grown.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
    out = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", rgba.size, (20, 10, 30, 0))
    sh.putalpha(shadow)
    out.alpha_composite(sh, (0, 8))
    white = Image.new("RGBA", rgba.size, (255, 255, 255, 0))
    white.putalpha(grown)
    out.alpha_composite(white)
    out.alpha_composite(rgba)
    return out


def text_layer(text, max_w, max_h):
    lines = text.split("\n")
    size = 170
    while size > 40:
        f = ImageFont.truetype(FONT, size)
        stroke = max(6, size // 9)
        d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        bb = d.multiline_textbbox((0, 0), text, font=f, align="center", spacing=size * -0.05, stroke_width=stroke)
        if bb[2] - bb[0] <= max_w and bb[3] - bb[1] <= max_h:
            break
        size -= 4
    lay = Image.new("RGBA", (int(bb[2] - bb[0]) + 40, int(bb[3] - bb[1]) + 40), (0, 0, 0, 0))
    ImageDraw.Draw(lay).multiline_text((20 - bb[0], 20 - bb[1]), text, font=f, fill=TEXT_FILL, align="center",
                                       spacing=size * -0.05, stroke_width=stroke, stroke_fill=TEXT_STROKE)
    _ = lines
    return lay.rotate(4, resample=Image.BICUBIC, expand=True)


def fit(img, box_w, box_h):
    s = min(box_w / img.width, box_h / img.height)
    return img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)


def build(s, with_text):
    raw = Image.open(RAW / f"{s['id']}.png").convert("RGBA")
    raw = raw.crop(raw.getchannel("A").getbbox())
    canvas = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    m = OUTLINE + 18
    if with_text:
        ch = fit(raw, W - 2 * m, W * 0.80)
        canvas.alpha_composite(ch, ((W - ch.width) // 2, m))
        tx = text_layer(s["text"], W - 2 * m - 20, W * 0.34)
        canvas.alpha_composite(tx, ((W - tx.width) // 2, W - m - tx.height + 10))
    else:  # emote: head + shoulders only, so the face still reads at 112-200 px
        h = int(raw.height * 0.62)
        hb = raw.crop((0, 0, raw.width, int(raw.height * 0.28))).getchannel("A").getbbox()
        cx, half = (hb[0] + hb[2]) // 2, int(h * 0.56)
        top = raw.crop((max(0, cx - half), 0, min(raw.width, cx + half), h))
        top = top.crop(top.getchannel("A").getbbox())
        ch = fit(top, W - 2 * m, W - 2 * m)
        canvas.alpha_composite(ch, ((W - ch.width) // 2, W - m - ch.height))
    return die_cut(canvas, OUTLINE)


def checker(size, cell=32):
    bg = Image.new("RGBA", size, (236, 236, 240, 255))
    d = ImageDraw.Draw(bg)
    for y in range(0, size[1], cell):
        for x in range(0, size[0], cell):
            if (x // cell + y // cell) % 2:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(214, 214, 222, 255))
    return bg


def main():
    for sub in ("dengan_teks", "tanpa_teks", "kecil_200"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    thumbs = []
    for s in STICKERS:
        a = build(s, True).resize((512, 512), Image.LANCZOS)
        a.save(OUT / "dengan_teks" / f"{s['id']}.png", optimize=True)
        b = build(s, False)
        b.resize((512, 512), Image.LANCZOS).save(OUT / "tanpa_teks" / f"{s['id']}.png", optimize=True)
        b.resize((200, 200), Image.LANCZOS).save(OUT / "kecil_200" / f"{s['id']}.png", optimize=True)
        thumbs.append(a)
        print("ok", s["id"])
    cols, t = 6, 300
    rows = (len(thumbs) + cols - 1) // cols
    sheet = checker((cols * t, rows * t))
    for i, im in enumerate(thumbs):
        sheet.alpha_composite(im.resize((t, t), Image.LANCZOS), ((i % cols) * t, (i // cols) * t))
    sheet.convert("RGB").save(HERE / "preview_sheet.png")


if __name__ == "__main__":
    main()
