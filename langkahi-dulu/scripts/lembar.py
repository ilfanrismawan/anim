"""Lembar cek: tiap shot 3 frame (awal, reveal, akhir), 4 shot per lembar -> qa/lembar_shot_N.png"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
Q = Path(__file__).resolve().parents[1]/"qa"; ids = [s for s in sys.argv[1:] if (Q/"shots"/f"{s}_2.png").exists()]; w, h = 170, 302; [p.unlink() for p in Q.glob("lembar_shot_*.png")]
for k in range(0, len(ids), 8):
    S = Image.new("RGB", (12*w+3*10, 2*h+6), "white")
    for i, s in enumerate(ids[k:k+8]):
        for j in range(3): S.paste(Image.open(Q/"shots"/f"{s}_{j}.png").convert("RGB").resize((w, h)), ((i % 4)*(3*w+10)+j*w, (i//4)*(h+6)))
        ImageDraw.Draw(S).text(((i % 4)*(3*w+10)+4, (i//4)*(h+6)+3), s, fill="yellow")
    S.save(Q/f"lembar_shot_{k//8+1}.png")
print("lembar", (len(ids)+7)//8)
