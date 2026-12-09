#!/usr/bin/env python3
"""Buat caption ASS gaya build-up kata-demi-kata dari words.json.

words.json: [{"word": "kalau", "start": 0.12, "end": 0.40}, ...]
Pemakaian:
  python make_captions.py words.json out/captions.ass [--font "Plus Jakarta Sans"] [--size 112] [--y 1285]
       [--max-words 4] [--max-chars 22] [--gap 0.28]
  python make_captions.py words.json out/captions.ass --srt out/captions.srt   # + SRT untuk CapCut
Kata yang diakhiri koma/titik/tanda tanya menutup frasa. Tanda baca akhir dibuang kecuali "?".
"""
import argparse, json, re


def ts(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    cs = int(round((s - int(s)) * 100))
    s = int(s)
    if cs == 100:
        s, cs = s + 1, 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def clean(w):
    w = w.strip().lower()
    q = w.endswith("?")
    w = re.sub(r"[.,!;:…\"]+$", "", w).rstrip("?")
    return w + ("?" if q else "")


def phrases(words, max_words, max_chars, gap):
    out, cur = [], []
    for i, w in enumerate(words):
        raw = w["word"].strip()
        if not raw:
            continue
        item = {"t": clean(raw), "s": float(w["start"]), "e": float(w["end"])}
        if cur:
            text_len = len(" ".join(x["t"] for x in cur + [item]))
            if (item["s"] - cur[-1]["e"] > gap or len(cur) >= max_words or text_len > max_chars):
                out.append(cur); cur = []
        cur.append(item)
        if re.search(r"[.,!?;:]$", raw):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words"); ap.add_argument("out")
    ap.add_argument("--font", default="Plus Jakarta Sans")
    ap.add_argument("--bold", type=int, default=1)
    ap.add_argument("--size", type=int, default=112)
    ap.add_argument("--y", type=int, default=1285, help="baseline caption (px dari atas)")
    ap.add_argument("--max-words", type=int, default=4)
    ap.add_argument("--max-chars", type=int, default=22)
    ap.add_argument("--gap", type=float, default=0.28, help="jeda (dtk) yang memutus frasa")
    ap.add_argument("--hold", type=float, default=0.25, help="tahan frasa terakhir setelah kata akhir")
    ap.add_argument("--srt", default=None,
                    help="juga tulis SRT build-up (untuk impor ke CapCut: Teks > Impor subtitle)")
    a = ap.parse_args()

    words = json.load(open(a.words, encoding="utf-8"))
    if isinstance(words, dict):
        words = words.get("words", [])
    ph = phrases(words, a.max_words, a.max_chars, a.gap)

    margin_v = 1920 - a.y  # alignment 2 = bottom-center, MarginV dari bawah
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{a.font},{a.size},&H00FFFFFF,&H00FFFFFF,&HB4000000,&H8C000000,{-1 if a.bold else 0},0,0,0,100,100,0,0,1,0.8,2.5,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines, events = [], []
    for pi, p in enumerate(ph):
        nxt = ph[pi + 1][0]["s"] if pi + 1 < len(ph) else p[-1]["e"] + 1.0
        phrase_end = min(p[-1]["e"] + a.hold, nxt)
        for wi, w in enumerate(p):
            start = w["s"]
            end = p[wi + 1]["s"] if wi + 1 < len(p) else phrase_end
            if end <= start:
                end = start + 0.04
            text = " ".join(x["t"] for x in p[: wi + 1])
            events.append((start, end, text))
            lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,,0,0,0,,{{\\blur1.5}}{text}")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(lines) + "\n")
    print(f"{len(ph)} frasa, {len(lines)} event -> {a.out}")
    if a.srt:
        def st(t):
            ms = int(round(max(0.0, t) * 1000))
            return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
        with open(a.srt, "w", encoding="utf-8") as f:
            for i, (s0, e0, t) in enumerate(events, 1):
                f.write(f"{i}\n{st(s0)} --> {st(e0)}\n{t}\n\n")
        print(f"SRT -> {a.srt}")


if __name__ == "__main__":
    main()
