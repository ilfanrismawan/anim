"""Props live-uji-nyali -> assets/PROP_liveujinyali.blend (Blender 5.2+, Eevee, 60 fps, Clay/Stylized).

Run: blender -b --factory-startup --python scripts/build_props.py

Setiap prop punya root empty PROP_<Nama> (origin di dasar), dijajarkan di grid untuk QA; shot builder memindah root-nya.
  PROP_ConeTol, PROP_AspalTol      S07  Kunti "ngabangun jalan tol"
  PROP_Wayang_Jekjeknong           S14  wayang golek FIKTIF (desain sendiri)
  PROP_HP_Asep, PROP_RingLight     S05–S13 (HP cemberut = stiker muka di casing)
  PROP_Risoles_Matcha, PROP_Motor_Mini  S12 gelembung pikiran (motor generik, tanpa merek)
  PROP_Buku_Iuran, PROP_Kalkulator S16 Pak Wowo
  PROP_Batu_Kepala                 S22 kepala Asep jadi batu
  PROP_Bata, PROP_Masjid_Mini      S23/S28 (masjid disusun bata oleh Kunti; tanpa tulisan/kaligrafi)
  PROP_Sajadah                     S30
  PROP_Karedok                     S09 (versi 3D gift)
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lu_clay as C  # noqa: E402

R = math.radians


def build():
    C.clear_scene()
    col = bpy.data.collections.new("PROP_LiveUjiNyali")
    bpy.context.scene.collection.children.link(col)
    M = C.make_clay_mat
    orange = M("PR_Oranye", (0.95, 0.38, 0.06), 0.55, 0.0)
    white = M("PR_Putih", (0.92, 0.92, 0.88), 0.6, 0.0)
    aspal = C.make_surface_mat("PR_Aspal", (0.10, 0.10, 0.11), 0.9, "plaster")
    yellow = M("PR_Kuning", (0.95, 0.80, 0.15), 0.6, 0.0)
    kayu = C.make_surface_mat("PR_KayuWayang", (0.55, 0.33, 0.16), 0.6, "wood")
    kulit = M("PR_KulitWayang", (0.85, 0.62, 0.40), 0.55, 0.1)
    merah = M("PR_Merah", (0.70, 0.10, 0.10), 0.6, 0.0)
    emas = M("PR_Emas", (0.88, 0.55, 0.08), 0.3, 0.0)
    hijau_kain = C.make_surface_mat("PR_KainHijau", (0.10, 0.38, 0.22), 0.9, "fabric")
    hitam = M("PR_Hitam", (0.03, 0.03, 0.035), 0.4, 0.0)
    pink = M("PR_CasingPink", (0.95, 0.55, 0.65), 0.5, 0.0)
    layar = C.make_emit_mat("PR_LayarHP", (0.5, 0.7, 1.0), 1.5)
    goreng = M("PR_Gorengan", (0.70, 0.45, 0.18), 0.7, 0.05)
    matcha = M("PR_Matcha", (0.45, 0.62, 0.25), 0.6, 0.05)
    biru = M("PR_BiruMotor", (0.15, 0.30, 0.75), 0.4, 0.0)
    abu = M("PR_Abu", (0.45, 0.46, 0.48), 0.5, 0.0)
    batu = C.make_surface_mat("PR_Batu", (0.42, 0.40, 0.37), 0.95, "plaster")
    bata = C.make_surface_mat("PR_Bata", (0.62, 0.30, 0.18), 0.9, "plaster")
    dinding = M("PR_DindingMasjid", (0.92, 0.90, 0.84), 0.7, 0.0)
    kubah = M("PR_Kubah", (0.20, 0.55, 0.45), 0.45, 0.0)
    sajadah = C.make_surface_mat("PR_Sajadah", (0.45, 0.08, 0.10), 0.9, "fabric")
    kertas = M("PR_Kertas", (0.88, 0.85, 0.72), 0.8, 0.0)
    sayur = M("PR_Sayur", (0.35, 0.65, 0.25), 0.6, 0.05)
    bumbu = M("PR_BumbuKacang", (0.55, 0.30, 0.12), 0.7, 0.05)

    def root(name, x, y):
        return C.empty(f"PROP_{name}", (x * 1.6, y * 1.9, 0), None, col, size=0.1)

    # cone + potongan aspal tol
    r = root("ConeTol", -1.2, 0)
    C.box("Cone_Alas", (0, 0, 0.015), (0.3, 0.3, 0.03), orange, col, r, bevel=0.01)
    C.cone("Cone_Badan", (0, 0, 0.26), (0, 0, 0), 0.12, 0.025, 0.46, orange, r, col)
    C.cylinder("Cone_Strip", (0, 0, 0.30), (0, 0, 0), 0.085, 0.07, white, r, col)
    r = root("AspalTol", -1.2, 0.8)
    C.box("Aspal_Lempeng", (0, 0, 0.04), (0.9, 0.6, 0.08), aspal, col, r, bevel=0.02)
    for k in range(2):
        C.box(f"Aspal_Marka{k}", (0, -0.15 + k * 0.3, 0.082), (0.04, 0.18, 0.004), yellow if k else white, col, r, bevel=0)

    # wayang golek fiktif "Jekjeknong": kepala bulat, hidung panjang, mahkota sederhana, badan kain, tongkat
    # wayang golek FIKTIF "Jekjeknong": boneka kayu bertongkat (gagang di bawah kain), bukan wayang kulit
    r = root("Wayang_Jekjeknong", -0.4, 0)
    beureum = M("PR_WajahWayang", (0.72, 0.16, 0.10), 0.45, 0.0)
    batik = C.make_surface_mat("PR_Batik", (0.42, 0.24, 0.10), 0.85, "stripe", color2=(0.78, 0.60, 0.25), scale=3.0)
    rompi = M("PR_RompiWayang", (0.08, 0.08, 0.10), 0.5, 0.0)
    putih_mata = M("PR_MataWayang", (0.95, 0.93, 0.86), 0.4, 0.0)
    C.cylinder("Wayang_Gagang", (0, 0, 0.16), (0, 0, 0), 0.013, 0.32, kayu, r, col)          # pegangan dalang
    C.lathe("Wayang_Kain", [(0.115, 0.17), (0.105, 0.25), (0.085, 0.34), (0.062, 0.42), (0.055, 0.445)], batik, r, col,
            thickness=0.006, subsurf=1)                                                      # kain samping panjang
    C.torus("Wayang_Sabuk", (0, 0, 0.44), (0, 0, 0), 0.058, 0.009, merah, r, col)
    C.sphere("Wayang_Badan", (0, 0, 0.5), (0.062, 0.045, 0.07), rompi, r, col)
    C.torus("Wayang_Kalung", (0, -0.006, 0.548), (R(12), 0, 0), 0.045, 0.008, emas, r, col)
    C.sphere("Wayang_Badong", (0, 0.04, 0.53), (0.07, 0.012, 0.06), emas, r, col, subsurf=1)  # hiasan punggung
    C.cylinder("Wayang_Leher", (0, 0, 0.575), (0, 0, 0), 0.014, 0.04, beureum, r, col)
    C.sphere("Wayang_Kepala", (0, 0, 0.625), (0.042, 0.048, 0.055), beureum, r, col)
    C.cone("Wayang_Hidung", (0, -0.085, 0.628), (R(-95), 0, 0), 0.017, 0.005, 0.09, beureum, r, col, subsurf=1)
    for sx in (-1, 1):
        C.sphere(f"Wayang_PutihMata{sx}", (sx * 0.02, -0.042, 0.64), (0.013, 0.006, 0.008), putih_mata, r, col, subsurf=1)
        C.sphere(f"Wayang_Pupil{sx}", (sx * 0.02, -0.047, 0.64), (0.006, 0.004, 0.006), hitam, r, col, subsurf=1)
        C.capsule(f"Wayang_Alis{sx}", (sx * 0.022, -0.04, 0.656), (0, R(90), R(sx * 12)), 0.003, 0.022, hitam, r, col)
        C.capsule(f"Wayang_Kumis{sx}", (sx * 0.02, -0.046, 0.605), (0, R(90), R(sx * -20)), 0.004, 0.03, hitam, r, col)
        C.sphere(f"Wayang_Sumping{sx}", (sx * 0.05, 0.0, 0.64), (0.006, 0.02, 0.03), emas, r, col, subsurf=1)
        # lengan bersendi + tuding (tongkat tangan)
        C.sphere(f"Wayang_Bahu{sx}", (sx * 0.068, 0, 0.535), (0.02, 0.02, 0.02), rompi, r, col)
        C.capsule(f"Wayang_LenganAtas{sx}", (sx * 0.085, -0.01, 0.48), (R(10), R(sx * -15), 0), 0.011, 0.11, beureum, r, col)
        C.torus(f"Wayang_GelangAtas{sx}", (sx * 0.08, -0.004, 0.5), (0, R(sx * -15), 0), 0.013, 0.004, emas, r, col)
        C.capsule(f"Wayang_LenganBawah{sx}", (sx * 0.097, -0.055, 0.41), (R(106), 0, 0), 0.009, 0.1, beureum, r, col)
        C.torus(f"Wayang_Gelang{sx}", (sx * 0.1, -0.095, 0.4), (R(106), 0, 0), 0.011, 0.004, emas, r, col)
        C.sphere(f"Wayang_Tangan{sx}", (sx * 0.1, -0.115, 0.395), (0.012, 0.02, 0.01), beureum, r, col, subsurf=1)
        C.cylinder(f"Wayang_Tuding{sx}", (sx * 0.1, -0.12, 0.2), (0, 0, 0), 0.0035, 0.39, kayu, r, col, bevel=0)
    C.sphere("Wayang_Gelung", (0, 0.045, 0.6), (0.03, 0.025, 0.03), hitam, r, col)              # rambut digelung
    C.cylinder("Wayang_Makuta0", (0, 0, 0.675), (0, 0, 0), 0.044, 0.025, emas, r, col)
    C.torus("Wayang_MakutaLis", (0, 0, 0.665), (0, 0, 0), 0.045, 0.006, merah, r, col)
    C.cone("Wayang_Makuta1", (0, 0, 0.71), (0, 0, 0), 0.036, 0.022, 0.045, emas, r, col)
    C.cone("Wayang_MakutaPucuk", (0, 0, 0.755), (0, 0, 0), 0.018, 0.0, 0.05, emas, r, col)
    C.sphere("Wayang_GarudaMungkur", (0, 0.05, 0.69), (0.06, 0.008, 0.05), emas, r, col, subsurf=1)  # ornamen belakang
    for k in range(5):
        a_ = R(-60 + k * 30)
        C.cone(f"Wayang_Jamang{k}", (0.046 * math.sin(a_), -0.046 * math.cos(a_), 0.695), (0, 0, 0), 0.008, 0.0, 0.03, emas, r, col)

    r = root("HP_Asep", 0.3, 0)
    hp = C.empty("HP_Badan_Pivot", (0, 0, 0.09), r, col, size=0.03)
    C.box("HP_Badan", (0, 0, 0), (0.075, 0.01, 0.16), pink, col, hp, bevel=0.008)
    C.plane("HP_Layar", (0, -0.0055, 0), (0.066, 0.14), layar, col, hp, rot=(R(90), 0, 0))
    C.sphere("HP_StikerMuka", (0, 0.0065, 0.0), (0.028, 0.003, 0.028), yellow, hp, col, subsurf=1)
    for sx in (-1, 1):
        C.box(f"HP_StikerAlis{sx}", (sx * 0.01, 0.0098, 0.01), (0.012, 0.002, 0.003), hitam, col, hp, bevel=0, rot=(0, R(sx * 20), 0))
    C.torus("HP_StikerMulut", (0, 0.0098, -0.012), (R(90), 0, 0), 0.008, 0.0016, hitam, hp, col)
    r = root("RingLight", 0.3, 0.8)
    C.cylinder("RL_Tiang", (0, 0, 0.6), (0, 0, 0), 0.012, 1.2, hitam, r, col)
    for k in range(3):
        a = R(k * 120)
        leg = C.empty(f"RL_KakiPivot{k}", (0, 0, 0.32), r, col, size=0.02)
        leg.rotation_euler = (0, R(-28), a)
        C.capsule(f"RL_Kaki{k}", (0, 0, -0.17), (0, 0, 0), 0.01, 0.36, hitam, leg, col)
    C.torus("RL_Cincin", (0, 0, 1.4), (R(90), 0, 0), 0.16, 0.018, C.make_emit_mat("PR_RingLED", (1.0, 0.95, 0.9), 6.0), r, col)

    # risoles matcha + motor mini generik
    r = root("Risoles_Matcha", 1.0, 0)
    C.capsule("Risoles_Kulit", (0, 0, 0.04), (0, R(90), 0), 0.04, 0.16, goreng, r, col, subsurf=2)
    C.sphere("Risoles_IsiMatcha", (0.09, 0, 0.04), (0.012, 0.03, 0.03), matcha, r, col, subsurf=1)
    r = root("Motor_Mini", 1.0, 0.8)
    for k, x in enumerate((-0.22, 0.22)):
        C.torus(f"Motor_Roda{k}", (x, 0, 0.11), (R(90), 0, 0), 0.09, 0.03, hitam, r, col)
    C.box("Motor_Dek", (0, 0, 0.2), (0.34, 0.12, 0.06), biru, col, r, bevel=0.03)
    C.box("Motor_Jok", (0.1, 0, 0.32), (0.26, 0.13, 0.08), hitam, col, r, bevel=0.035)
    C.box("Motor_Depan", (-0.2, 0, 0.36), (0.08, 0.14, 0.34), biru, col, r, bevel=0.03, rot=(0, R(-15), 0))
    C.cylinder("Motor_Setang", (-0.25, 0, 0.56), (R(90), 0, 0), 0.012, 0.3, abu, r, col)

    # Pak Wowo: buku iuran + kalkulator
    r = root("Buku_Iuran", 1.7, 0)
    C.box("Buku_Sampul", (0, 0, 0.012), (0.16, 0.22, 0.024), merah, col, r, bevel=0.004)
    C.box("Buku_Halaman", (0.004, 0, 0.012), (0.152, 0.212, 0.02), kertas, col, r, bevel=0.002)
    C.text_obj("Buku_Judul", "IURAN\nSAMPAH", (0, 0, 0.0255), (0, 0, 0), 0.028, kertas, col, r, extrude=0.001)
    r = root("Kalkulator", 1.7, 0.8)
    C.box("Kalk_Badan", (0, 0, 0.012), (0.09, 0.15, 0.024), hitam, col, r, bevel=0.006)
    C.box("Kalk_Layar", (0, 0.045, 0.025), (0.07, 0.035, 0.002), C.make_emit_mat("PR_LCD", (0.6, 0.8, 0.5), 1.0), col, r, bevel=0)
    for i in range(4):
        for j in range(3):
            C.box(f"Kalk_Tombol{i}{j}", (-0.025 + j * 0.025, 0.01 - i * 0.022, 0.025), (0.018, 0.016, 0.004), abu, col, r, bevel=0.002)

    # batu kepala Asep
    r = root("Batu_Kepala", 2.4, 0)
    C.sphere("Batu", (0, 0, 0.13), (0.14, 0.12, 0.13), batu, r, col, subsurf=1, segs=10, rings=7)

    # bata + masjid mini bertoa (tanpa tulisan/kaligrafi)
    r = root("Bata", 2.4, 0.8)
    C.box("Bata_1", (0, 0, 0.03), (0.2, 0.1, 0.06), bata, col, r, bevel=0.006)
    r = root("Masjid_Mini", -0.4, 1.6)
    C.box("Masjid_Badan", (0, 0, 0.3), (0.8, 0.8, 0.6), dinding, col, r, bevel=0.02)
    for i in range(5):
        for j in range(8):
            C.box(f"Masjid_BataGaris{i}{j}", (-0.36 + j * 0.1 + (0.05 if i % 2 else 0), -0.402, 0.07 + i * 0.12),
                  (0.004, 0.004, 0.1), bata, col, r, bevel=0)
    C.box("Masjid_Pintu", (0, -0.405, 0.18), (0.2, 0.01, 0.34), hitam, col, r, bevel=0)
    C.sphere("Masjid_Kubah", (0, 0, 0.62), (0.32, 0.32, 0.3), kubah, r, col, subsurf=2)
    C.cone("Masjid_Pucuk", (0, 0, 0.98), (0, 0, 0), 0.02, 0.0, 0.14, emas, r, col)
    C.cylinder("Menara", (0.5, 0.3, 0.55), (0, 0, 0), 0.07, 1.1, dinding, r, col)
    C.cone("Menara_Atap", (0.5, 0.3, 1.17), (0, 0, 0), 0.09, 0.0, 0.16, kubah, r, col)
    for k, a in enumerate((-30, 30)):
        C.cone(f"Toa{k}", (0.5 + math.sin(R(a)) * 0.08, 0.3 - math.cos(R(a)) * 0.08, 0.95), (R(90), 0, R(a)), 0.06, 0.02, 0.13, abu, r, col)

    # sajadah + karedok
    r = root("Sajadah", 0.6, 1.6)
    C.box("Sajadah_Tepi", (0, 0, 0.003), (0.65, 1.15, 0.006), emas, col, r, bevel=0.002)
    C.box("Sajadah_Kain", (0, 0, 0.006), (0.57, 1.07, 0.006), sajadah, col, r, bevel=0.002)
    C.box("Sajadah_Mihrab", (0, 0.36, 0.0095), (0.3, 0.22, 0.002), kubah, col, r, bevel=0)
    r = root("Karedok", 1.5, 1.6)
    C.lathe("Karedok_Mangkuk", [(0.0, 0.0), (0.07, 0.0), (0.12, 0.05), (0.13, 0.08)], white, r, col, thickness=0.006, subsurf=1)
    C.sphere("Karedok_Sayur", (0, 0, 0.06), (0.11, 0.11, 0.035), sayur, r, col, subsurf=1)
    C.sphere("Karedok_Bumbu", (0.02, 0, 0.085), (0.07, 0.07, 0.02), bumbu, r, col, subsurf=1)

    w = bpy.data.worlds.new("PR_World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.37, 0.40, 1)
    bpy.context.scene.world = w
    sun = bpy.data.objects.new("PR_Sun", bpy.data.lights.new("PR_Sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (R(50), R(10), R(30))
    col.objects.link(sun)
    C.save_blend(C.ASSETS_DIR / "PROP_liveujinyali.blend")


if __name__ == "__main__":
    build()
