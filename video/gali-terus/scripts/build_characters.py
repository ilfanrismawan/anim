"""Tokoh gali-terus (semua dewasa kecuali ANAKG) -> assets/CHR_galiterus.blend. blender -b --factory-startup -P ini"""
import importlib.util, sys
from pathlib import Path
import bpy
sys.path.insert(0, r"D:\Anim\video\foto-bertiga\scripts")
sys.path.insert(0, str(Path(__file__).parent))
import fb_clay as C
_s = importlib.util.spec_from_file_location("fb_chars", r"D:\Anim\video\foto-bertiga\scripts\build_characters.py"); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
R = B.R
HIT = (.045, .04, .04)
def sp(col, shirt, pants, hair_style, detail, skin=(.78, .57, .43), hair=HIT, shoe=(.12, .10, .10), **k):
    return dict(col="CHR_gt_" + col, skin=skin, shirt=shirt, pants=pants, hair=hair, shoe=shoe, hair_style=hair_style, detail=detail, **k)
SP = {
 "BAPAK": sp("bapak", (.80, .52, .12), (.16, .20, .30), "quiff", "collar", scale=1.10, belly=1.12),
 "ANAKG": sp("anak", (.25, .58, .74), (.30, .26, .22), "spiky", "pocket", scale=.72, skin=(.84, .62, .47), shoe=(.85, .30, .18)),
 "ISTRI": sp("istri", (.86, .20, .15), (.7, .2, .16), "bun", "gamis", scale=1.05),
 "PACAR": sp("pacar", (.08, .42, .44), (.1, .4, .4), "bun", "gamis", scale=1.04, skin=(.86, .66, .52), hair=(.13, .06, .035)),
 "KAKEK": sp("kakek", (.88, .88, .84), (.20, .18, .17), "peci", "collar", hair=(.78, .78, .76), scale=1.03, long_sleeves=True, belly=1.1),
 "TAMU": sp("tamu", (.46, .26, .56), (.4, .2, .5), "hijab", "gamis", hijab=(.80, .62, .74), long_sleeves=True, scale=1.05),
 "LOAK": sp("tukang_loak", (.34, .44, .24), (.22, .20, .17), "cap", "stripe", cap=(.52, .12, .10), skin=(.64, .43, .30), scale=1.04, belly=1.1),
 "POLISI": sp("polisi", (.40, .30, .18), (.16, .12, .08), "cap", "collar", cap=(.13, .09, .06), scale=1.12),
 "PSIKO": sp("psikopat", (.035, .035, .045), (.05, .05, .06), "neat", "pocket", skin=(.80, .70, .64), long_sleeves=True, scale=1.12),
}
def on(n): return bpy.data.objects[n]
def senyum(P, m_eye, m_mouth):
    hp = on(f"{P}_Head"); col = bpy.data.collections[SP[P]["col"]]
    for sd, x in (("L", .072), ("R", -.072)):
        B.tag(C.sphere(f"{P}_Eye_senyum_{sd}", (x, B.head_surface_y(x, .23, .010), .23), (.025, .018, .028), m_eye, hp, col, 1), P, "senyum")
        b = C.capsule(f"{P}_Brow_senyum_{sd}", (x, B.head_surface_y(x, .292, .002), .292), (0, R(90), 0), .0095, .05, bpy.data.materials[f"Clay_Brow_{P}"], hp, col); b.scale = (.85, .5, 1)
        B.tag(b, P, "senyum")
    B.tag(B.half_torus(f"{P}_Mouth_senyum", (0, B.head_surface_y(0, .135, -.002), .135), .058 if P == "PSIKO" else .034, .008, m_mouth, hp, col, False, .75), P, "senyum")
    on(f"{P}_Root")["expressions"] = "neutral,kaget,ketawa,marah,senyum"
def main():
    C.clear_scene()
    for i, (P, s) in enumerate(SP.items()):
        r = B.build_character(P, s); hp = on(f"{P}_Head"); col = bpy.data.collections[s["col"]]
        senyum(P, bpy.data.materials["Clay_EyeBead"], bpy.data.materials["Clay_MouthDark"])
        S = lambda n, l, sc, m, par=hp, rot=(0, 0, 0): B.tag(C.sphere(f"{P}_{n}", l, sc, m, par, col, 1, rot=rot), P)
        if P in ("BAPAK", "LOAK"):
            for q in (1, -1): S(f"Kumis{q}", (.03*q, B.head_surface_y(.03, .158, .004), .158), (.038, .013, .013), bpy.data.materials[f"Clay_Hair_{P}"], rot=(0, R(14*q), 0))
        if P == "ISTRI":      # daster koral bermotif bunga putih: petunjuk yang muncul lagi di loak
            W = bpy.data.materials["Clay_TrimWhite"]; import math
            for k in range(26):
                a, z = k*2.4, -.06-(k*.37 % 1)*.5; rr = .205+(-.10-z)/.4*.057
                S(f"Bunga{k}", (rr*1.05*math.cos(a), rr*.86*math.sin(a), z), (.019, .019, .019), W, on(f"{P}_Pelvis"))
        if P == "PACAR":      # jepit bunga kuning + cincin: petunjuk yang muncul lagi di piring
            K = C.make_clay_mat("Clay_JepitKuning", (.95, .70, .05), .5); O_ = C.make_clay_mat("Clay_JepitTengah", (.85, .32, .05), .5); import math
            for k in range(5): S(f"Jepit{k}", (.155+.030*math.cos(k*1.257), -.145, .345+.030*math.sin(k*1.257)), (.021, .012, .021), K)
            S("JepitTengah", (.155, -.156, .345), (.015, .010, .015), O_)
            B.tag(C.torus("PACAR_Cincin", (0, -.045, -.212), (0, 0, 0), .0235, .0065, C.make_glossy_mat("Gold_Cincin", (.95, .62, .12), .2), on("PACAR_Elbow_L"), col), P)
        if P == "POLISI":
            G = C.make_glossy_mat("Gold_Lencana", (.95, .68, .18), .25)
            S("Lencana", (0, -.222, .365), (.032, .012, .032), G); S("LencanaDada", (.09, -.135, .26), (.026, .012, .030), G, on("POLISI_Spine"))
        if P == "PSIKO":
            bpy.data.objects.remove(on("PSIKO_Parting"), do_unlink=True)   # jambul menembus tudung
            H = bpy.data.materials["Clay_Shirt_PSIKO"]; hr = tuple(v*1.17 for v in B.HEAD_R)
            B.tag(C.shell_from_ellipsoid("PSIKO_Tudung", (0, .015, .215), hr, lambda x, y, z: not (y < -.02 and (x/.165)**2+((z-.20)/.185)**2 < 1), .016, H, hp, col), P)
            E_ = C.make_clay_mat("Clay_KantungMata", (.42, .30, .36), .7)
            for q in (1, -1): S(f"Kantung{q}", (.072*q, B.head_surface_y(.072, .196, .007), .196), (.028, .008, .009), E_)
        r.location.x = (i-4)*.85
    bpy.context.preferences.filepaths.save_version = 0
    C.save_blend(r"D:\Anim\video\gali-terus\assets\CHR_galiterus.blend")
if __name__ == "__main__": main()
