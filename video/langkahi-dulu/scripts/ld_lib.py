"""Pustaka aset langkahi-dulu: memakai gt_lib (gali-terus, hanya dibaca) dengan folder keluaran proyek ini."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, r"D:\Anim\video\gali-terus\scripts")
from gt_lib import *  # noqa
import lib_nisan
ROOT = Path(r"D:\Anim\video\langkahi-dulu")
lib_nisan.ROOT, lib_nisan.TEX = ROOT, ROOT / "assets" / "textures"
KY = lambda: bpy.data.materials.get("KayuCokelat") or stone("KayuCokelat", (128, 82, 50), (92, 56, 34), .6, .25, 5)
besi = lambda: clay("Besi", (110, 114, 122), .35, metal=.8)
def plafon(P, r, C, W, D, H, c=(236, 228, 212)):
    """Plafon sampai ke atas kamera, supaya frame vertikal tidak memperlihatkan ruang kosong. Tidak menahan cahaya."""
    o = box(f"{P}_Plafon", (0, -1.0, H+.04), (W+.3, D+2.4, .08), clay(f"{P}_PlafonM", c, .85), C, r, 0); o.visible_shadow = False
    for q in (-1, 1): e = box(f"{P}_SisiDepan{q}", (q*(W/2+.05), -D/2-1.0, H/2), (.1, 2.0, H), bpy.data.objects[f"{P}_KiriAtas"].data.materials[0], C, r, 0); e.visible_shadow = False
    mesh(f"{P}_LantaiDepan", [(-W/2-.1, -D/2-2.2, -.002), (W/2+.1, -D/2-2.2, -.002), (W/2+.1, -D/2+.3, -.002), (-W/2-.1, -D/2+.3, -.002)], [(0, 1, 2, 3)], bpy.data.objects[f"{P}_Lantai"].data.materials[0], C, r, smooth=False)
def dinding_pintu(P, r, C, W, D, H, xp, lebar=1.0, tinggi=2.15, pintu=(150, 98, 62)):
    """Ganti dinding belakang set_lib.ruang dengan dinding berlubang + pintu berengsel (kontrol 'pintu')."""
    A, B, L = (bpy.data.objects[f"{P}_Belakang{n}"].data.materials[0] for n in ("Atas", "Bawah", "Lis"))
    for n in ("Atas", "Bawah", "Lis", "Plint"): bpy.data.objects.remove(bpy.data.objects[f"{P}_Belakang{n}"], do_unlink=True)
    y = D/2+.05; a, b = xp-lebar/2, xp+lebar/2
    for q, (x0, x1) in enumerate(((-W/2-.1, a), (b, W/2+.1))):
        cx, w = (x0+x1)/2, x1-x0
        box(f"{P}_BlkAtas{q}", (cx, y, 1.1+(H-1.1)/2), (w, .1, H-1.1), A, C, r, 0); box(f"{P}_BlkBawah{q}", (cx, y, .55), (w, .1, 1.1), B, C, r, 0)
        box(f"{P}_BlkLis{q}", (cx, y, 1.1), (w, .13, .06), L, C, r, .01); box(f"{P}_BlkPlint{q}", (cx, y, .06), (w, .14, .12), L, C, r, .01)
    box(f"{P}_BlkAmbang", (xp, y, tinggi+(H-tinggi)/2), (lebar, .1, H-tinggi), A, C, r, 0)
    K = clay(f"{P}_KusenPintu", (240, 232, 214), .5)
    for x in (a, b): box(f"{P}_Kusen{x:.1f}", (x, y, tinggi/2), (.08, .16, tinggi), K, C, r, .01)
    box(f"{P}_KusenAtas", (xp, y, tinggi), (lebar+.08, .16, .08), K, C, r, .01)
    p = sub(f"{P}_PintuPivot", C, (a+.03, y, 0), r); M = clay(f"{P}_Daun", pintu, .55)
    box(f"{P}_DaunPintu", (xp, y, tinggi/2), (lebar-.08, .05, tinggi-.06), M, C, p)
    for z in (.62, 1.55): box(f"{P}_PanelPintu{z}", (xp, y-.03, z), (lebar*.6, .02, .72), clay(f"{P}_Panel", tuple(int(c*.82) for c in pintu), .6), C, p)
    sph(f"{P}_KenopPintu", (b-.13, y-.06, 1.02), (.035, .035, .035), clay("Kuningan", (214, 168, 74), .3, metal=.8), C, p)
    gerak(p, r, "rotation_euler", 2, "1.75*pintu")          # membuka ke luar (menjauhi kamera)
def sekop(P, C, par, penyok=False):
    M = clay("Baja", (120, 128, 138), .35, metal=.7)
    cyl(f"{P}_Gagang", (0, 0, .72), .020, .95, KY(), C, par=par); cyl(f"{P}_Pegangan", (0, 0, 1.2), .022, .16, clay("Merah", (176, 44, 36), .5), C, (0, R(90), 0), par)
    n = 12; vs = [((i/n-.5)*.23*(1 if j > 3 else .35+.16*j)+(max(0, (6-j)/6)*.05 if penyok else 0), -.02*(1-((i/n-.5)*2)**2)+(max(0, (6-j)/6)**1.5*.17 if penyok else 0), -.02+j*.032) for j in range(11) for i in range(n+1)]
    o = mesh(f"{P}_Daun", vs, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(10) for i in range(n)], M, C, par, local=True); o.modifiers.new("t", "SOLIDIFY").thickness = .012
    cyl(f"{P}_Leher", (0, 0, .29), .028, .10, M, C, par=par)
