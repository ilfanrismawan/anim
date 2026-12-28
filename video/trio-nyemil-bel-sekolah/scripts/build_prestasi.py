"""Properti adu ayam dan arsip -> assets/props/PROP_Prestasi.blend
PROP_MejaPanco | PROP_PialaRaksasa | PROP_Medali | PROP_BuluAyam | PROP_MapData (MAP_Root: balik 0..3 = sampul, matematika, olahraga terbuka)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_rakit import *  # noqa
start()
EMAS, KAYU = clayb("PR_Emas", (244, 190, 58), .24, .08, metal=.85), clayb("PR_Kayu", (150, 92, 50), .6, .4, 24)
HITAM, MERAH, PUTIH = clayb("PR_Hitam", (28, 26, 30), .6), clayb("PR_Merah", (206, 34, 40), .6), clayb("PR_Kertas", (250, 248, 238), .85, .1)
TINTA = clay("PR_Tinta", (30, 34, 60), .8)

C = newcol("PROP_MejaPanco")
r = empty("MEJAPANCO_Root", (0, 0, 0), C)
cyl("Panco_Daun", (0, 0, .245), .215, .030, KAYU, C, (0, 0, 0), r, 64)
tor("Panco_Tepi", (0, 0, .245), .215, .013, MERAH, C, (0, 0, 0), r)
cyl("Panco_Tiang", (0, 0, .125), .030, .22, KAYU, C, (0, 0, 0), r)
cyl("Panco_Alas", (0, 0, .014), .125, .028, KAYU, C, (0, 0, 0), r, 48)

C = newcol("PROP_PialaRaksasa")
r = empty("PIALA_Root", (1.2, 0, 0), C)
piala("Piala", (1.2, 0, 0), 1.35, EMAS, HITAM, C, r)
box("Piala_Pelat", (1.2, -.118, .054), (.17, .008, .070), EMAS, C, r, .004)
teks("Piala_Teks", "JUARA 1\nADU AYAM", (1.2, -.1235, .054), .026, HITAM, C, r)

C = newcol("PROP_Medali")
r = empty("MEDALI_Root", (2.1, 0, 0), C)                        # root = tengkuk; pita turun ke dada
for s in (-1, 1):
    T.curve(f"Medali_Pita{s}", [(2.1 + s * x, y, z) for x, y, z in ((.0, .075, .0), (.075, .06, .0), (.095, -.03, -.03), (.055, -.135, -.12), (.004, -.165, -.215))], .009, MERAH, C, r)
cyl("Medali_Keping", (2.1, -.170, -.250), .042, .010, EMAS, C, (R(90), 0, 0), r, 48)
teks("Medali_Angka", "1", (2.1, -.176, -.250), .055, HITAM, C, r)

C = newcol("PROP_BuluAyam")
r = empty("BULU_Root", (2.7, 0, 0), C)
bulu("Bulu_Helai", (2.7, 0, .02), .16, .024, clayb("PR_BuluM", (206, 92, 36), .7, .5), C, r, (0, 0, 0), .35, .02)
T.curve("Bulu_Tangkai", [(2.7, 0, -.035), (2.7, 0, .02), (2.7, .012, .10), (2.7, .052, .165)], .0024, PUTIH, C, r)

# map data: rebah di meja, terbaca dari -Y, engsel di kiri
C = newcol("PROP_MapData")
r = empty("MAP_Root", (3.6, 0, 0), C)
prop(r, "balik", 0, "0 tertutup, 1 sampul terbuka, 2 halaman matematika lewat, 3 halaman olahraga lewat -> adu ayam", 0, 3)
MAP, W, H = clayb("PR_Map", (226, 178, 84), .75, .3), .34, .44
D = (0, 0, 0)
box("Map_Belakang", (3.6, 0, .004), (W + .02, H + .02, .006), MAP, C, r, .003)


def lembar(i, m, w, h, isi):
    z = .022 - .004 * i
    e = empty(f"Map_Engsel{i}", (3.6 - W / 2, 0, z), C, r)
    if i < 3:
        drv(e, "rotation_euler", r, f"-3.10*smoothstep({i},{i + .9},balik)", 1)
        drv(e, "location", r, f"{z}+{.008 * i - .012 + .004 * i:.4f}*smoothstep({i},{i + .9},balik)", 2)
    box(f"Map_Lembar{i}", (3.6, 0, z), (w, h, .002), m, C, e, 0)
    for j, (kata, x, y, uk, mt) in enumerate(isi):
        teks(f"Map_Teks{i}{j}", kata, (3.6 + x, y, z + .0015), uk, mt, C, e, D)


lembar(0, MAP, W + .02, H + .02, [("DATA SISWA\nBERPRESTASI", 0, .10, .044, HITAM), ("JULE  -  ASEP  -  ABEL", 0, -.06, .019, HITAM)])
lembar(1, PUTIH, W, H, [("MATEMATIKA", 0, .16, .036, TINTA), ("( kosong )", 0, -.01, .032, TINTA)])
lembar(2, PUTIH, W, H, [("OLAHRAGA", 0, .16, .036, TINTA), ("( kosong )", 0, -.01, .032, TINTA)])
lembar(3, PUTIH, W, H, [("ADU AYAM", 0, .16, .046, MERAH), ("2024   JUARA 1\n2025   JUARA 1\n2026   JUARA 1", 0, .02, .030, TINTA), ("juara umum se-kecamatan", 0, -.13, .018, TINTA)])
save("props/PROP_Prestasi.blend")
