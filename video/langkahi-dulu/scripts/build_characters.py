"""Tokoh langkahi-dulu (semua dewasa) -> assets/CHR_langkahidulu.blend"""
import importlib.util, sys, math
from pathlib import Path
sys.dont_write_bytecode = True
import bpy
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, r"D:\Anim\video\foto-bertiga\scripts")
from ld_lib import img_mat, mesh, ROOT
import fb_clay as C
def mod(n, p): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
G = mod("gt_chars", r"D:\Anim\video\gali-terus\scripts\build_characters.py"); B = G.B; R = B.R
sp = lambda col, *a, **k: {**G.sp(col, *a, **k), "col": "CHR_ld_"+col}
UB = (.72, .72, .70); KUL = (.80, .60, .47)
SP = {
 "KAMU": {**G.SP["BAPAK"], "col": "CHR_ld_kamu"},
 "KAMUN": sp("kamu_nikah", (.035, .035, .05), (.035, .035, .05), "quiff", "collar", scale=1.10, belly=1.12, long_sleeves=True, shoe=(.03, .03, .03)),
 "IBU": sp("ibu", (.42, .16, .46), (.3, .1, .3), "bun", "gamis", scale=1.04, hair=(.30, .29, .28), skin=KUL),
 "AYAH": sp("ayah", (.42, .62, .80), (.42, .62, .80), "neat", "collar", scale=1.05, hair=UB, skin=KUL, long_sleeves=True, belly=1.05),
 "MERTUAL": sp("mertua_mayat", (.90, .89, .85), (.10, .10, .12), "neat", "collar", scale=1.06, hair=UB, skin=(.62, .68, .64), long_sleeves=True, belly=1.12, shoe=(.03, .03, .03)),
 "MERTUAP": sp("mertua_ibu", (.045, .04, .055), (.05, .05, .06), "hijab", "gamis", hijab=(.10, .09, .13), long_sleeves=True, scale=1.02, skin=KUL),
 "PELAYAT": sp("pelayat", (.05, .05, .06), (.06, .06, .07), "peci", "collar", hair=G.HIT, long_sleeves=True, scale=1.06),
 "KANIBUL": sp("kanibul", (.90, .89, .86), (.10, .10, .12), "neat", "collar", scale=1.14, belly=1.22, long_sleeves=True, skin=(.84, .62, .50)),
 "TEMAN": sp("teman", (.20, .56, .32), (.20, .24, .34), "spiky", "pocket", scale=1.06, skin=(.74, .52, .38)),
 "KATERING": sp("katering", (.90, .42, .10), (.20, .20, .24), "cap", "stripe", cap=(.80, .30, .06), scale=1.05),
 "ARWAH": sp("arwah_istri", (.80, .36, .32), (.7, .3, .3), "bun", "gamis", scale=1.05, skin=(.74, .80, .84)),
}
def tempel(P, n, file, x1, z0, z1, off=.020, fx=None):
    """Kain/label yang mengikuti lengkung badan depan."""
    b = SP[P].get("belly", 1.); rx, ry, rz = .19*b, .14*b, .23; k = 16; vs, uv = [], []
    for j in range(k+1):
        for i in range(k+1):
            u, v = i/k, j/k; x, z = (u*2-1)*x1, z0+(z1-z0)*v; zz = max(z, .13)
            y = -ry*math.sqrt(max(.30, 1-(x/rx)**2-((zz-.18)/rz)**2))-off-(.02 if z < .13 else 0); vs.append((x, y, z)); uv.append((u, v))
    o = mesh(f"{P}_{n}", vs, [(j*(k+1)+i, j*(k+1)+i+1, (j+1)*(k+1)+i+1, (j+1)*(k+1)+i) for j in range(k) for i in range(k)], file, bpy.data.collections[SP[P]["col"]], G.on(f"{P}_Spine"), uvs=uv, local=True)
    o.modifiers.new("t", "SOLIDIFY").thickness = .008; return B.tag(o, P, fx=fx)
def main():
    C.clear_scene(); G.SP = SP
    for i, (P, s) in enumerate(SP.items()):
        r = B.build_character(P, s); hp = G.on(f"{P}_Head"); sn = G.on(f"{P}_Spine"); col = bpy.data.collections[s["col"]]
        G.senyum(P, bpy.data.materials["Clay_EyeBead"], bpy.data.materials["Clay_MouthDark"])
        S = lambda n, l, sc, m, par=hp, rot=(0, 0, 0), fx=None: B.tag(C.sphere(f"{P}_{n}", l, sc, m, par, col, 2, rot=rot), P, fx=fx)
        M = lambda n, c, ro=.6: bpy.data.materials.get(n) or C.make_clay_mat(n, c, ro)
        W = bpy.data.materials["Clay_TrimWhite"]
        if P in ("KAMU", "KAMUN", "MERTUAL"):
            for q in (1, -1): S(f"Kumis{q}", (.03*q, B.head_surface_y(.03, .158, .004), .158), (.038, .013, .013), bpy.data.materials[f"Clay_Hair_{P}"], rot=(0, R(14*q), 0))
        if P == "KAMU": tempel(P, "CelemekMenu", img_mat("CelemekMenu", "celemek_menu.png", rough=.9), .135, -.02, .33, fx="celemek")
        if P == "KAMUN":
            tempel(P, "Kemeja", W, .055, .10, .36, .006); D = M("Clay_Dasi", (.70, .04, .06))
            for q in (1, -1): S(f"Dasi{q}", (.035*q, -.150, .345), (.036, .014, .022), D, sn, (0, R(18*q), 0))
            S("DasiTengah", (0, -.158, .345), (.013, .013, .015), D, sn)
            for k in range(5): S(f"Bros{k}", (.115+.017*math.cos(k*1.257), -.140, .27+.017*math.sin(k*1.257)), (.013, .009, .013), W, sn)
            S("BrosTengah", (.115, -.150, .27), (.010, .008, .010), D, sn)
        if P == "IBU":
            for k in range(22): a, z = k*2.4, -.06-(k*.37 % 1)*.5; rr = .205+(-.10-z)/.4*.057; S(f"Motif{k}", (rr*.99*math.cos(a), rr*.79*math.sin(a), z), (.018,)*3, M("Clay_MotifKuning", (.92, .66, .16)), G.on(f"{P}_Pelvis"))
        if P == "AYAH":
            for q in (-.09, .09): B.tag(C.capsule(f"{P}_Garis{q}", (q, -.128, .20), (0, 0, 0), .006, .20, W, sn, col), P)
        if P == "MERTUAL":
            for q in (1, -1): S(f"Kapas{q}", (.012*q, -.232, .176), (.010, .010, .009), W)      # tanda jenazah, tanpa luka
        if P == "KANIBUL":
            tempel(P, "Celemek", img_mat("CelemekKanibul", "celemek_kanibul.png", rough=.9), .165, -.12, .27)
            MD = bpy.data.materials["Clay_MouthDark"]; bpy.data.objects.remove(G.on(f"{P}_Mouth_senyum"), do_unlink=True)
            B.tag(C.sphere(f"{P}_Mulut_senyum", (0, B.head_surface_y(0, .118, .002), .118), (.070, .016, .034), MD, hp, col, 2), P, "senyum")
            for k in range(5): x = (k-2)*.024; B.tag(C.cone(f"{P}_Gigi{k}", (x, B.head_surface_y(x, .13, -.012), .130-abs(k-2)*.0015), (R(180), 0, 0), .0125, .001, .030, W, hp, col, 12, 1), P, "senyum")
            for e in ("neutral", "marah"):
                for q in (1, -1): B.tag(C.cone(f"{P}_Taring_{e}{q}", (.022*q, B.head_surface_y(.022, .122, -.012), .120), (R(180), 0, 0), .0095, .001, .026, W, hp, col, 12, 1), P, e)
            T_ = C.cylinder(f"{P}_TopiBawah", (0, .0, .47), (R(-6), 0, 0), .165, .15, W, hp, col, bevel=.02); B.tag(T_, P)
            for k in range(7): a = k*math.tau/6; S(f"TopiAtas{k}", (.105*math.cos(a), .10*math.sin(a)+.01, .575) if k < 6 else (0, .01, .60), (.095, .095, .080), W)
            for q in (1, -1): S(f"Pipi{q}", (.125*q, B.head_surface_y(.125, .15, .006), .15), (.036, .012, .026), bpy.data.materials["Clay_Blush"])
        if P == "ARWAH":
            for k in range(26): a, z = k*2.4, -.06-(k*.37 % 1)*.5; rr = .205+(-.10-z)/.4*.057; S(f"Bunga{k}", (rr*.99*math.cos(a), rr*.79*math.sin(a), z), (.019,)*3, W, G.on(f"{P}_Pelvis"))
            H = bpy.data.materials["Clay_Hair_ARWAH"]
            for q in (1, -1):
                for k in range(3): B.tag(C.capsule(f"{P}_RambutUrai{q}{k}", (q*(.185-.02*k), .02+.07*k, .02), (0, 0, 0), .052, .42, H, hp, col), P)
            for sfx in ("L", "R"):
                for part in ("Leg", ): 
                    for o in G.on(f"{P}_{part}_{sfx}").children_recursive:
                        if o.type == "MESH": o.hide_render = o.hide_viewport = True              # melayang tanpa kaki
        r.location.x = (i-5)*.85
    bpy.context.preferences.filepaths.save_version = 0
    for im in bpy.data.images:
        if im.source == "FILE" and not im.packed_file: im.pack()
    C.save_blend(str(ROOT/"assets/CHR_langkahidulu.blend"))
main()
