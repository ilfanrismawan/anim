"""Rumah terbengkalai + lorong panjang untuk live-uji-nyali -> assets/SET_rumah_terbengkalai.blend (Blender 5.2+, Eevee, 60 fps).

Run: blender -b --factory-startup --python scripts/build_set_rumah.py

Tata letak (meter, Z ke atas, kamera live di sisi -Y menghadap +Y):
  ruang tamu x[-2.5, 2.5] y[-2.2, 2.0], plafon z=2.8
  dinding belakang y=2.0 dengan bukaan lorong x[-0.75, 0.75]
  lorong y[2.0, 10.5], ujungnya jendela kecil berembun (sumber cahaya untuk siluet Kunti)
  pintu depan di dinding kiri (x=-2.5), jendela berpapan di dinding kanan (x=+2.5)
Anchor (ANCHOR_*) dipakai shot builder: posisi Asep, jarak Kunti (ujung/tengah/bahu), tempat masjid mini, kamera live.
Lampu di koleksi LGT_Rumah dengan properti "preset": malam (default) | senter (senter HP Asep, aktifkan per shot).
"""
import math
import pathlib
import random
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lu_clay as C  # noqa: E402

R = math.radians
C.APPLY_BOX_SCALE = True
random.seed(7)


def light(name, kind, loc, target, energy, color, col, size=1.0, spot=None, preset="malam"):
    from mathutils import Vector
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    if kind == "SPOT" and spot:
        ld.spot_size = R(spot)
        ld.spot_blend = 0.6
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob["preset"] = preset
    col.objects.link(ob)
    return ob


def build():
    C.clear_scene()
    col = bpy.data.collections.new("SET_RumahTerbengkalai")
    bpy.context.scene.collection.children.link(col)
    lgt = bpy.data.collections.new("LGT_Rumah")
    bpy.context.scene.collection.children.link(lgt)
    root = C.empty("RUMAH_Root", (0, 0, 0), None, col, size=0.3)

    m_wall = C.make_surface_mat("RT_Wall", (0.34, 0.36, 0.30), 0.92, "plaster")
    m_wall_dirty = C.make_surface_mat("RT_WallStain", (0.27, 0.29, 0.23), 0.95, "plaster")
    m_bata = C.make_surface_mat("RT_BataTerkelupas", (0.42, 0.22, 0.15), 0.95, "tile", color2=(0.30, 0.28, 0.24), scale=2.0)
    m_trim = C.make_surface_mat("RT_Trim", (0.26, 0.24, 0.20), 0.7, "wood")
    m_floor = C.make_surface_mat("RT_FloorTile", (0.42, 0.40, 0.34), 0.8, "tile", color2=(0.22, 0.21, 0.18))
    m_ceil = C.make_surface_mat("RT_Ceiling", (0.40, 0.40, 0.36), 0.95, "plaster")
    m_wood = C.make_surface_mat("RT_WoodOld", (0.24, 0.16, 0.10), 0.7, "wood")
    m_sheet = C.make_surface_mat("RT_KainPutih", (0.62, 0.61, 0.56), 0.95, "fabric")
    m_dust = C.make_clay_mat("RT_Debu", (0.30, 0.28, 0.24), roughness=0.95, sss_weight=0.0)
    m_black = C.make_clay_mat("RT_Black", (0.02, 0.02, 0.02), roughness=0.6, sss_weight=0.0)
    m_metal = C.make_clay_mat("RT_MetalKarat", (0.28, 0.20, 0.14), roughness=0.55, sss_weight=0.0)
    m_photo = C.make_clay_mat("RT_FotoJamur", (0.30, 0.34, 0.24), roughness=0.9, sss_weight=0.0)
    m_jamur = C.make_clay_mat("RT_Jamur", (0.10, 0.16, 0.10), roughness=1.0, sss_weight=0.0)
    m_glass = C.make_emit_mat("RT_JendelaUjung", (0.45, 0.60, 0.62), strength=1.6)
    m_moon = C.make_emit_mat("RT_CelahBulan", (0.40, 0.52, 0.75), strength=2.5)

    # ------------------------------------------------------------ ruang tamu
    C.box("SET_Floor", (0, 4.15, -0.02), (5.2, 12.9, 0.04), m_floor, col, root, bevel=0)
    C.box("SET_Ceiling", (0, -0.1, 2.82), (5.2, 4.4, 0.04), m_ceil, col, root, bevel=0)
    C.box("SET_Wall_Back_L", (-1.65, 2.06, 1.4), (1.8, 0.12, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Back_R", (1.65, 2.06, 1.4), (1.8, 0.12, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Back_Top", (0, 2.06, 2.45), (1.5, 0.12, 0.7), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Left_Back", (-2.56, 0.65, 1.4), (0.12, 2.9, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Left_Top", (-2.56, -1.35, 2.45), (0.12, 1.1, 0.7), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Left_Front", (-2.56, -2.05, 1.4), (0.12, 0.3, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Right_Front", (2.56, -1.2, 1.4), (0.12, 2.0, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Right_Back", (2.56, 1.45, 1.4), (0.12, 1.3, 2.8), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Right_Low", (2.56, 0.3, 0.5), (0.12, 1.0, 1.0), m_wall, col, root, bevel=0)
    C.box("SET_Wall_Right_High", (2.56, 0.3, 2.45), (0.12, 1.0, 0.7), m_wall, col, root, bevel=0)
    # papan kayu menutup jendela kanan, celah cahaya bulan di antaranya
    C.plane("SET_JendelaBulan", (2.66, 0.3, 1.45), (1.0, 0.9), m_moon, col, root, rot=(0, R(90), 0)).visible_shadow = False
    for i, (z, tilt) in enumerate(((1.12, 4), (1.42, -6), (1.74, 3))):
        C.box(f"SET_PapanJendela{i}", (2.5, 0.3, z), (0.04, 1.15, 0.2), m_wood, col, root, bevel=0.01, rot=(R(tilt), 0, 0))
    # pintu depan kiri (agak terbuka, dipakai S17 "pintu gelap" dan S26 Asep kabur)
    door = C.empty("PINTU_Depan_Pivot", (-2.5, -0.95, 0), root, col, size=0.1)
    door.rotation_euler = (0, 0, R(-35))
    C.box("PINTU_Depan", (0, -0.42, 1.0), (0.05, 0.84, 2.0), m_wood, col, door, bevel=0.01)
    C.sphere("PINTU_Gagang", (0.05, -0.76, 1.0), (0.03, 0.03, 0.03), m_metal, door, col, subsurf=1)
    C.plane("PINTU_Gelap", (-2.66, -1.37, 1.0), (0.86, 2.0), m_black, col, root, rot=(0, R(90), 0))
    # wainscoting + plint + list (anti-flat), sebagian lepas
    for side, x in (("L", -2.49), ("R", 2.49)):
        C.box(f"SET_Plint_{side}", (x, 0.0, 0.07), (0.03, 4.0, 0.14), m_trim, col, root, bevel=0.004)
    for side, x in (("BL", -1.65), ("BR", 1.65)):
        C.box(f"SET_Plint_{side}", (x, 1.985, 0.07), (1.8, 0.03, 0.14), m_trim, col, root, bevel=0.004)
        C.box(f"SET_Dado_{side}", (x, 1.985, 0.95), (1.8, 0.03, 0.05), m_trim, col, root, bevel=0.004)
        for k in range(2):
            C.box(f"SET_Wainscot_{side}{k}", (x - 0.45 + k * 0.9, 1.99, 0.52), (0.78, 0.02, 0.62), m_trim, col, root, bevel=0.006)
    C.box("SET_Dado_Lepas", (1.9, 1.7, 0.03), (0.9, 0.05, 0.04), m_trim, col, root, bevel=0.004, rot=(0, 0, R(18)))
    # plester mengelupas: bata terlihat + noda rembes
    for i, (loc, sc) in enumerate((((-1.4, 1.995, 1.9), (0.7, 0.01, 0.5)), ((1.1, 1.995, 1.55), (0.45, 0.01, 0.35)),
                                    ((-2.495, -0.2, 1.7), (0.01, 0.6, 0.45)))):
        C.box(f"SET_Kelupas{i}", loc, sc, m_bata, col, root, bevel=0.004)
    for i, (loc, sc) in enumerate((((0.9, 1.995, 2.5), (1.2, 0.012, 0.5)), ((-2.493, 1.2, 2.4), (0.012, 1.1, 0.6)),
                                    ((2.493, -1.5, 0.4), (0.012, 0.9, 0.7)))):
        C.box(f"SET_Rembes{i}", loc, sc, m_wall_dirty, col, root, bevel=0)

    # ------------------------------------------------------------ perabot tertutup kain + barang ditinggal
    C.box("SOFA_Badan", (-1.4, 1.45, 0.3), (1.9, 0.75, 0.55), m_sheet, col, root, bevel=0.12)
    C.box("SOFA_Sandaran", (-1.4, 1.8, 0.72), (1.9, 0.22, 0.6), m_sheet, col, root, bevel=0.1)
    C.box("SOFA_KainJuntai", (-1.4, 1.07, 0.2), (1.95, 0.04, 0.42), m_sheet, col, root, bevel=0.02, rot=(R(-6), 0, 0))
    C.box("MEJA_Tamu", (-1.2, 0.45, 0.22), (1.0, 0.55, 0.06), m_wood, col, root, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.box(f"MEJA_Kaki{sx}{sy}", (-1.2 + sx * 0.44, 0.45 + sy * 0.22, 0.1), (0.04, 0.04, 0.2), m_wood, col, root, bevel=0.004)
    C.cylinder("MEJA_Gelas", (-1.0, 0.4, 0.29), (0, 0, 0), 0.035, 0.09, m_dust, root, col)
    C.box("KURSI_Rebah", (1.6, 1.0, 0.18), (0.5, 0.5, 0.06), m_wood, col, root, bevel=0.01, rot=(R(80), 0, R(25)))
    C.box("TV_Tabung", (1.7, 1.65, 0.62), (0.62, 0.48, 0.5), m_black, col, root, bevel=0.03)
    C.box("TV_Meja", (1.7, 1.65, 0.18), (0.9, 0.5, 0.36), m_wood, col, root, bevel=0.01)
    # foto keluarga berjamur di dinding belakang (wajah tertutup jamur)
    C.box("FOTO_Bingkai", (1.25, 1.98, 1.75), (0.66, 0.03, 0.5), m_wood, col, root, bevel=0.01)
    C.box("FOTO_Isi", (1.25, 1.96, 1.75), (0.56, 0.01, 0.4), m_photo, col, root, bevel=0)
    for i in range(4):
        C.sphere(f"FOTO_JamurWajah{i}", (1.05 + i * 0.13, 1.955, 1.8 + 0.02 * (i % 2)), (0.05, 0.008, 0.05), m_jamur, root, col, subsurf=1)
    C.box("KALENDER_Lama", (-0.95, 1.99, 1.7), (0.3, 0.01, 0.42), m_sheet, col, root, bevel=0.002)
    # lampu gantung putus
    C.cylinder("LAMPU_Kabel", (0.3, -0.2, 2.55), (0, 0, 0), 0.004, 0.5, m_black, root, col)
    C.cone("LAMPU_Kap", (0.3, -0.2, 2.25), (R(14), 0, 0), 0.18, 0.05, 0.14, m_metal, root, col)
    # puing & debu di lantai
    for i in range(26):
        x, y = random.uniform(-2.3, 2.3), random.uniform(-1.9, 1.8)
        s = random.uniform(0.03, 0.09)
        C.box(f"PUING_{i:02d}", (x, y, s / 3), (s, s * random.uniform(0.6, 1.4), s / 1.5), (m_dust, m_bata)[i % 2], col, root,
              bevel=0.005, rot=(0, 0, R(random.uniform(0, 180))))
    for i in range(6):
        C.box(f"KERTAS_{i}", (random.uniform(-2, 2), random.uniform(-1.6, 1.6), 0.003), (0.21, 0.29, 0.002), m_sheet, col, root,
              bevel=0, rot=(0, 0, R(random.uniform(0, 180))))

    # ------------------------------------------------------------ lorong panjang (jarak Kunti)
    C.box("LORONG_Wall_L", (-0.81, 6.25, 1.4), (0.12, 8.5, 2.8), m_wall, col, root, bevel=0)
    C.box("LORONG_Wall_R", (0.81, 6.25, 1.4), (0.12, 8.5, 2.8), m_wall, col, root, bevel=0)
    C.box("LORONG_Ceiling", (0, 6.25, 2.62), (1.74, 8.5, 0.04), m_ceil, col, root, bevel=0)
    C.box("LORONG_Ujung", (0, 10.56, 1.4), (1.74, 0.12, 2.8), m_wall, col, root, bevel=0)
    C.plane("LORONG_JendelaUjung", (0, 10.49, 1.55), (0.5, 0.7), m_glass, col, root, rot=(R(90), 0, 0))
    for nm, loc, sc in (("T", (0, 10.47, 1.92), (0.62, 0.05, 0.06)), ("B", (0, 10.47, 1.18), (0.62, 0.05, 0.06)),
                        ("L", (-0.28, 10.47, 1.55), (0.06, 0.05, 0.78)), ("R", (0.28, 10.47, 1.55), (0.06, 0.05, 0.78)),
                        ("M", (0, 10.46, 1.55), (0.03, 0.04, 0.74))):
        C.box(f"LORONG_Kusen_{nm}", loc, sc, m_wood, col, root, bevel=0.005)
    for side, x in (("L", -0.735), ("R", 0.735)):
        C.box(f"LORONG_Plint_{side}", (x, 6.25, 0.07), (0.03, 8.4, 0.14), m_trim, col, root, bevel=0.004)
        C.box(f"LORONG_Dado_{side}", (x, 6.25, 0.95), (0.03, 8.4, 0.05), m_trim, col, root, bevel=0.004)
    # pintu-pintu kamar di sisi lorong (tertutup, satu terbuka gelap)
    for i, (x, y, rot, buka) in enumerate(((-0.74, 4.2, 90, False), (0.74, 6.0, -90, True), (-0.74, 8.1, 90, False))):
        C.box(f"LORONG_Kusen{i}", (x, y, 1.05), (0.06, 0.95, 2.1), m_trim, col, root, bevel=0.006)
        if buka:
            C.box(f"LORONG_PintuGelap{i}", (x + 0.02, y, 1.0), (0.02, 0.8, 1.98), m_black, col, root, bevel=0)
        else:
            C.box(f"LORONG_Pintu{i}", (x + (0.01 if x < 0 else -0.01), y, 1.0), (0.04, 0.82, 1.98), m_wood, col, root, bevel=0.01)
    C.cylinder("LORONG_LampuKabel", (0, 7.0, 2.42), (0, 0, 0), 0.004, 0.4, m_black, root, col)
    C.sphere("LORONG_BohlamMati", (0, 7.0, 2.2), (0.05, 0.05, 0.07), m_dust, root, col, subsurf=1)
    for i in range(12):
        C.box(f"LORONG_Puing{i:02d}", (random.uniform(-0.6, 0.6), random.uniform(2.3, 10.2), 0.02), (0.06, 0.05, 0.04),
              m_dust, col, root, bevel=0.005, rot=(0, 0, R(random.uniform(0, 180))))

    # ------------------------------------------------------------ anchor
    C.empty("ANCHOR_Asep", (0, 0.2, 0), root, col)                 # Asep berdiri, menghadap -Y (kamera live)
    C.empty("ANCHOR_CamLive", (0, -1.15, 1.45), root, col)         # posisi HP Asep (selfie) / kamera live
    C.empty("ANCHOR_Kunti_Ujung", (0, 9.9, 0), root, col)          # S01, S06
    C.empty("ANCHOR_Kunti_Tengah", (0, 5.6, 0), root, col)         # S10
    C.empty("ANCHOR_Kunti_Bahu", (0.32, 0.75, 0), root, col)       # S14
    C.empty("ANCHOR_Masjid", (1.2, 0.9, 0), root, col)             # S23, S28
    C.empty("ANCHOR_PintuDepan", (-2.5, -1.37, 0), root, col)      # S17, S26
    C.empty("ANCHOR_PakWowo", (-0.55, 0.85, 0), root, col)         # S16

    # ------------------------------------------------------------ lampu
    light("LGT_Bulan", "AREA", (3.2, 0.3, 1.5), (-1.0, 0.6, 0.5), 60, (0.55, 0.68, 1.0), lgt, size=0.9)
    light("LGT_IsiHijau", "AREA", (0, -2.6, 2.4), (0, 1.5, 0.8), 30, (0.45, 0.62, 0.55), lgt, size=3.0)
    light("LGT_UjungLorong", "AREA", (0, 10.3, 1.6), (0, 6.0, 0.9), 45, (0.55, 0.75, 0.75), lgt, size=0.8)
    light("LGT_LorongIsi", "AREA", (0, 6.5, 2.3), (0, 9.8, 0.9), 18, (0.55, 0.72, 0.75), lgt, size=1.2)
    light("LGT_LorongRim", "SPOT", (0, 9.8, 2.4), (0, 9.6, 0.5), 25, (0.6, 0.8, 0.8), lgt, spot=50)
    light("LGT_SenterHP", "SPOT", (0, -1.1, 1.45), (0, 4.0, 1.0), 300, (1.0, 0.95, 0.85), lgt, spot=40, preset="senter")
    light("LGT_RingLight", "AREA", (0, -0.9, 1.55), (0, 0.2, 1.5), 15, (1.0, 0.95, 0.9), lgt, size=0.35, preset="senter")
    for nm in ("LGT_SenterHP", "LGT_RingLight"):
        bpy.data.objects[nm].hide_render = True
        bpy.data.objects[nm].hide_viewport = True

    w = bpy.data.worlds.new("RT_World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.014, 0.016, 1)
    bpy.context.scene.world = w
    C.save_blend(C.ASSETS_DIR / "SET_rumah_terbengkalai.blend")


if __name__ == "__main__":
    build()
