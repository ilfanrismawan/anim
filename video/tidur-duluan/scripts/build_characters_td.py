"""Cast for tidur-duluan -> assets/characters_tidur.blend (Blender 5.2+, Eevee, 60 fps, Clay/Stylized).

Built with the foto-bertiga character builder (same body, rig and face sets) plus:
- ABEL (Abel Gehu): teman tukang molor, kaus belang oranye, rambut rapi, sedikit gempal
- ASEP (Asep Stum): tuan rumah pemegang spidol, kaus biru, rambut jabrik, sedikit lebih tinggi
- MANEH (reused look) and JULE (only seen on the video-call screen)
Extra expression sets (obj["expr"]): "tidur" (closed eyes, snoring mouth), "kosong" (blank stare, Abel S14).
Marker doodles (obj["fx"], hidden by default, toggle with set_fx):
  coret_kumis (kumis lele), coret_kacamata (kacamata bulat), coret_alis (alis nyambung),
  coret_pipi (pusaran di pipi), coret_jenggot (titik-titik dagu)
Extra poses (POSES): hug_pillow, hold_marker, sit_floor, slump, satpam, whisper_l, run, lean_mirror.
Lying down: set_lying(P, True, z_top) rotates the root so the character lies face-up (head toward +Y).

Run: blender -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/build_characters_td.py
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import td_common as T  # noqa: E402

C, BC = T.C, T.BC
R = math.radians

SPECS = {
    "MANEH": BC.SPECS["MANEH"],
    "ABEL": dict(col="CHR_abel", skin=(0.78, 0.55, 0.40), shirt=(0.86, 0.40, 0.24), pants=(0.34, 0.32, 0.30),
                 hair=(0.05, 0.04, 0.04), shoe=(0.80, 0.78, 0.74), hair_style="neat", detail="stripe", belly=1.16, scale=0.96),
    "ASEP": dict(col="CHR_asep", skin=(0.70, 0.48, 0.34), shirt=(0.18, 0.30, 0.66), pants=(0.12, 0.12, 0.14),
                 hair=(0.03, 0.03, 0.03), shoe=(0.24, 0.24, 0.27), hair_style="spiky", detail="plain", scale=1.04),
    "JULE": BC.SPECS["JULE"],
}
CAST = ["MANEH", "ABEL", "ASEP", "JULE"]
BOYS = ["MANEH", "ABEL", "ASEP"]
DOODLES = {  # which marker doodles each character can show
    "MANEH": ["coret_kumis", "coret_kacamata", "coret_alis"],     # S22: kumis lele, kacamata bulat, alis nyambung
    "ABEL": ["coret_kumis", "coret_kacamata", "coret_alis", "coret_pipi"],
    "ASEP": ["coret_kumis", "coret_kacamata", "coret_alis", "coret_pipi", "coret_jenggot"],  # "penuh coretan"
}

BC.POSES.update({
    # S07: memeluk bantal, badan sedikit membungkuk
    "hug_pillow": {"Spine": (R(10), 0, 0), "Head": (R(-4), 0, 0), "Shoulder_L": (R(-60), 0, R(-25)), "Elbow_L": (R(-70), 0, R(-55)),
                   "Shoulder_R": (R(-60), 0, R(25)), "Elbow_R": (R(-70), 0, R(55))},
    # S01/S28: tangan kanan maju memegang spidol (spidol diparent ke {P}_Elbow_R di lokasi tangan)
    "hold_marker": {"Spine": (R(14), 0, 0), "Head": (R(8), 0, 0), "Shoulder_R": (R(-62), 0, R(-6)), "Elbow_R": (R(-38), 0, 0),
                    "Shoulder_L": (R(-10), 0, R(6)), "Elbow_L": (R(-20), 0, 0)},
    # S14/S27: duduk di kasur lantai, kaki lurus ke depan
    "sit_floor": {"Pelvis_z": 0.16, "Leg_L": (R(-88), 0, R(4)), "Leg_R": (R(-88), 0, R(-4)),
                  "Shoulder_L": (R(-12), 0, R(10)), "Elbow_L": (R(-20), 0, 0), "Shoulder_R": (R(-12), 0, R(-10)), "Elbow_R": (R(-20), 0, 0)},
    # S18: kepala terkulai (tertidur sambil duduk/berdiri)
    "slump": {"Spine": (R(16), 0, R(4)), "Head": (R(34), 0, R(12)), "Shoulder_L": (R(4), 0, R(2)), "Shoulder_R": (R(4), 0, R(-2))},
    # S10: berdiri tegap seperti satpam, spidol diputar di tangan kanan
    "satpam": {"Spine": (R(-4), 0, 0), "Head": (R(-6), 0, 0), "Shoulder_L": (R(8), 0, R(30)), "Elbow_L": (R(-95), 0, R(-70)),
               "Shoulder_R": (R(-35), 0, R(-12)), "Elbow_R": (R(-75), 0, 0)},
    # S16: berbisik ke kiri, tangan menutup mulut
    "whisper_l": {"Spine": (R(8), R(12), 0), "Head": (0, 0, R(18)), "Shoulder_L": (R(-60), 0, R(25)), "Elbow_L": (R(-100), 0, R(-15))},
    # S09: lari sambil memegangi perut
    "run": {"Spine": (R(16), 0, 0), "Leg_L": (R(-45), 0, 0), "Knee_L": (R(60), 0, 0), "Leg_R": (R(30), 0, 0), "Knee_R": (R(35), 0, 0),
            "Shoulder_L": (R(-40), 0, R(-20)), "Elbow_L": (R(-85), 0, R(-50)), "Shoulder_R": (R(-40), 0, R(20)), "Elbow_R": (R(-85), 0, R(50))},
    # S23: mencondongkan badan ke cermin, tangan kanan menyentuh kaca
    "lean_mirror": {"Spine": (R(10), 0, 0), "Head": (R(-4), 0, 0), "Shoulder_R": (R(-85), 0, R(-8)), "Elbow_R": (R(-10), 0, 0)},
})


def set_lying(P, on=True, z_top=0.12, keyframe_frame=None):
    """Lay the character face-up (head toward +Y, feet toward -Y). z_top = mattress top height.
    Root keeps its x/y; only rotation X and z change. Undo with on=False."""
    root = bpy.data.objects[f"{P}_Root"]
    root.rotation_euler.x = R(-90) if on else 0.0
    root.location.z = (z_top + 0.15) if on else 0.0
    if keyframe_frame is not None:
        root.keyframe_insert("rotation_euler", frame=keyframe_frame)
        root.keyframe_insert("location", frame=keyframe_frame)


def set_fx(P, fx, on=True, keyframe_frame=None):
    for ob in bpy.data.objects:
        if ob.get("chr") == P and ob.get("fx") == fx:
            ob.hide_render = not on
            ob.hide_viewport = not on
            if keyframe_frame is not None:
                ob.keyframe_insert("hide_render", frame=keyframe_frame)
                ob.keyframe_insert("hide_viewport", frame=keyframe_frame)


def set_doodles(P, names, keyframe_frame=None):
    """Show exactly the doodles in `names` (e.g. DOODLES['MANEH'] or [] for a clean face)."""
    for fx in DOODLES.get(P, []):
        set_fx(P, fx, fx in names, keyframe_frame)


# ---------------------------------------------------------------- face additions
def _smooth(pts, it=3):
    for _ in range(it):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        out.append(pts[-1])
        pts = out
    return pts


def ink(P, name, pts_xz, radius, mat, hp, col, fx, closed=False, embed=0.0012):
    """Marker stroke drawn on the face: polyline in head (x, z) projected onto the front of the head ellipsoid."""
    pts = list(pts_xz) + ([pts_xz[0]] if closed else [])
    pts = _smooth(pts)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts):
        p.co = (x, BC.head_surface_y(x, z, embed), z, 1.0)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(mat)
    ob.parent = hp
    col.objects.link(ob)
    return BC.tag(ob, P, fx=fx)


def circle_pts(cx, cz, r, n=14, sx=1.0):
    return [(cx + r * sx * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def build_extras(P, col):
    hp = bpy.data.objects[f"{P}_Head"]
    S = C.sphere
    m_eye = bpy.data.materials["Clay_EyeBead"]
    m_white = bpy.data.materials["Clay_EyeWhite"]
    m_dark = bpy.data.materials["Clay_MouthDark"]
    m_brow = bpy.data.materials[f"Clay_Brow_{P}"]
    m_ink = C.make_clay_mat("Clay_SpidolInk", (0.012, 0.012, 0.016), 0.32, 0.0, 0.004)

    # --- tidur: closed eyes (lower arcs), relaxed low brows, small open snoring mouth
    for sd, sx in (("L", 0.072), ("R", -0.072)):
        BC.tag(BC.half_torus(f"{P}_EyeClosed_{sd}", (sx, BC.head_surface_y(sx, 0.226, 0.004), 0.226), 0.024, 0.0055,
                             m_eye, hp, col, False, 0.55), P, "tidur")
        b = C.capsule(f"{P}_Brow_Tidur_{sd}", (sx, BC.head_surface_y(sx, 0.282, 0.002), 0.282), (0, R(90), 0), 0.0090, 0.05, m_brow, hp, col)
        b.scale = (0.85, 0.5, 1.0)
        BC.tag(b, P, "tidur")
    BC.tag(S(f"{P}_Mouth_Tidur", (0, BC.head_surface_y(0, 0.122, 0.009), 0.122), (0.017, 0.010, 0.016), m_dark, hp, col, 1), P, "tidur")

    # --- kosong: wide whites, tiny centred pupils, flat brows, flat mouth (Abel "Ieu… di mana?")
    for sd, sx in (("L", 0.074), ("R", -0.074)):
        y0 = BC.head_surface_y(sx, 0.230, 0.010)
        BC.tag(S(f"{P}_EyeWhite_Kosong_{sd}", (sx, y0, 0.230), (0.036, 0.018, 0.036), m_white, hp, col, 1), P, "kosong")
        BC.tag(S(f"{P}_Pupil_Kosong_{sd}", (sx, y0 - 0.0135, 0.230), (0.007, 0.006, 0.007), m_eye, hp, col, 1), P, "kosong")
        b = C.capsule(f"{P}_Brow_Kosong_{sd}", (sx, BC.head_surface_y(sx, 0.296, 0.002), 0.296), (0, R(90), 0), 0.0085, 0.05, m_brow, hp, col)
        b.scale = (0.85, 0.5, 1.0)
        BC.tag(b, P, "kosong")
    mo = C.capsule(f"{P}_Mouth_Kosong", (0, BC.head_surface_y(0, 0.125, 0.006), 0.125), (0, R(90), 0), 0.005, 0.04, m_dark, hp, col)
    BC.tag(mo, P, "kosong")

    # --- marker doodles
    names = DOODLES[P]
    if "coret_kumis" in names:  # kumis lele: from under the nose, out and drooping past the mouth corners
        for sg in (1, -1):
            pts = [(0.012 * sg, 0.158), (0.05 * sg, 0.160), (0.09 * sg, 0.148), (0.125 * sg, 0.118), (0.142 * sg, 0.080), (0.135 * sg, 0.050)]
            ink(P, f"{P}_Coret_Kumis_{'L' if sg > 0 else 'R'}", pts, 0.0042, m_ink, hp, col, "coret_kumis")
    if "coret_kacamata" in names:  # round glasses + bridge
        for sg in (1, -1):
            ink(P, f"{P}_Coret_Kaca_{'L' if sg > 0 else 'R'}", circle_pts(0.073 * sg, 0.229, 0.047), 0.0034, m_ink, hp, col,
                "coret_kacamata", closed=True)
        ink(P, f"{P}_Coret_KacaBridge", [(-0.027, 0.236), (0.0, 0.244), (0.027, 0.236)], 0.0034, m_ink, hp, col, "coret_kacamata")
    if "coret_alis" in names:  # one thick unibrow across both brows
        pts = [(-0.118, 0.286), (-0.07, 0.300), (-0.03, 0.296), (0.0, 0.290), (0.03, 0.296), (0.07, 0.300), (0.118, 0.286)]
        ink(P, f"{P}_Coret_Alis", pts, 0.0072, m_ink, hp, col, "coret_alis", embed=0.0)
    if "coret_pipi" in names:  # spiral on each cheek
        for sg in (1, -1):
            cx, cz = 0.120 * sg, 0.150
            sp = [(cx + 0.006 * t * math.cos(t * 1.35) * sg, cz + 0.006 * t * math.sin(t * 1.35)) for t in [i * 0.5 for i in range(1, 12)]]
            ink(P, f"{P}_Coret_Pipi_{'L' if sg > 0 else 'R'}", sp, 0.0028, m_ink, hp, col, "coret_pipi")
    if "coret_jenggot" in names:  # stubble dots on the chin
        for i, (x, z) in enumerate([(-0.04, 0.085), (0.0, 0.078), (0.04, 0.085), (-0.02, 0.060), (0.02, 0.060), (0.0, 0.045)]):
            BC.tag(S(f"{P}_Coret_Jenggot_{i}", (x, BC.head_surface_y(x, z, 0.004), z), (0.007, 0.004, 0.007), m_ink, hp, col, 1),
                   P, fx="coret_jenggot")


def main():
    C.clear_scene()
    BC.SPECS.update(SPECS)
    for i, P in enumerate(CAST):
        root = BC.build_character(P, SPECS[P])
        if P in BOYS:
            build_extras(P, bpy.data.collections[SPECS[P]["col"]])
            exprs = root["expressions"] + ",tidur,kosong"
            root["expressions"] = exprs
            root["doodles"] = ",".join(DOODLES[P])
        root.location.x = (i - 1.5) * 0.8
    C.save_blend(T.ASSETS_DIR / "characters_tidur.blend")


if __name__ == "__main__":
    main()
