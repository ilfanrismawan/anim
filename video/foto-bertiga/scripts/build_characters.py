"""Build the clay/stylized cast for foto-bertiga -> assets/characters_library.blend (Blender 5.2+, Eevee, 60 fps).

Adapted from kuping-ngiung/scripts/build_characters.py (same clay shader, sphere/capsule body, glossy bead eyes),
extended with:
- a simple empty-pivot rig per character: Root > Pelvis > (Leg_L/R > Knee_L/R) + Spine > (Shoulder_L/R > Elbow_L/R, Head)
  -> pose by rotating the pivots (dorong-dorongan, kaget, ketawa, duduk)
- swappable face sets tagged with obj["expr"] in {neutral, kaget, ketawa, marah}; set_expression() toggles them
- per-character silhouettes: Maneh (mustard shirt + quiff), Jule (red striped shirt + spiky brown hair),
  Teman (green shirt + blue cap), Indung (maroon hijab + sage gamis)
Run:  blender -b --python scripts/build_characters.py
"""
import math
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fb_clay as C  # noqa: E402

R = math.radians

HEAD_C = (0.0, 0.0, 0.21)
HEAD_R = (0.21, 0.19, 0.22)

# ---------------------------------------------------------------- cast specs
SPECS = {
    "MANEH": dict(col="CHR_maneh", skin=(0.80, 0.56, 0.40), shirt=(0.88, 0.62, 0.14), pants=(0.13, 0.16, 0.26),
                  hair=(0.05, 0.045, 0.045), shoe=(0.92, 0.92, 0.90), hair_style="quiff", detail="pocket"),
    # Jule (rev. 9 Des): teen girl inspired by the owner's friend (consented); described look only, no photo textures
    "JULE": dict(col="CHR_jule", skin=(0.90, 0.70, 0.56), shirt=(0.93, 0.89, 0.79), pants=(0.52, 0.70, 0.88),
                 hair=(0.08, 0.06, 0.05), shoe=(0.95, 0.93, 0.90), hair_style="hijab", detail="skirt",
                 hijab=(0.88, 0.80, 0.64), long_sleeves=True, puffy=True, girl=True, cape_drop=0.16),
    "TEMAN": dict(col="CHR_teman", skin=(0.86, 0.64, 0.50), shirt=(0.20, 0.55, 0.36), pants=(0.10, 0.10, 0.12),
                  hair=(0.04, 0.035, 0.035), shoe=(0.85, 0.30, 0.18), hair_style="cap", detail="collar",
                  cap=(0.14, 0.30, 0.72)),
    "INDUNG": dict(col="CHR_indung", skin=(0.80, 0.58, 0.44), shirt=(0.42, 0.56, 0.44), pants=(0.36, 0.48, 0.38),
                   hair=(0.05, 0.04, 0.04), shoe=(0.25, 0.16, 0.12), hair_style="hijab", detail="gamis",
                   hijab=(0.30, 0.045, 0.08), scale=1.07, long_sleeves=True),
    # used by props_foto.blend (old B/W family photo); not saved in characters_library.blend
    "KAKEK": dict(col="CHR_kakek", skin=(0.74, 0.54, 0.42), shirt=(0.90, 0.88, 0.82), pants=(0.20, 0.18, 0.17),
                  hair=(0.78, 0.78, 0.76), shoe=(0.12, 0.10, 0.09), hair_style="peci", detail="collar",
                  scale=1.03, long_sleeves=True, belly=1.12),
    "FAM_BAPAK": dict(col="CHR_fam_bapak", skin=(0.76, 0.56, 0.42), shirt=(0.30, 0.30, 0.34), pants=(0.15, 0.15, 0.16),
                      hair=(0.05, 0.05, 0.05), shoe=(0.10, 0.10, 0.10), hair_style="neat", detail="collar",
                      scale=1.10, long_sleeves=True),
    "FAM_IBU": dict(col="CHR_fam_ibu", skin=(0.80, 0.60, 0.46), shirt=(0.55, 0.50, 0.46), pants=(0.45, 0.40, 0.36),
                    hair=(0.05, 0.05, 0.05), shoe=(0.12, 0.10, 0.10), hair_style="bun", detail="gamis",
                    scale=1.05, long_sleeves=True),
    "FAM_ANAK1": dict(col="CHR_fam_anak1", skin=(0.78, 0.58, 0.44), shirt=(0.85, 0.85, 0.82), pants=(0.2, 0.2, 0.22),
                      hair=(0.05, 0.05, 0.05), shoe=(0.10, 0.10, 0.10), hair_style="neat", detail="collar",
                      scale=0.86),
    "FAM_ANAK2": dict(col="CHR_fam_anak2", skin=(0.80, 0.60, 0.46), shirt=(0.60, 0.58, 0.55), pants=(0.4, 0.38, 0.36),
                      hair=(0.05, 0.05, 0.05), shoe=(0.10, 0.10, 0.10), hair_style="bun", detail="gamis",
                      scale=0.80),
}

LIBRARY_CAST = ["MANEH", "JULE", "TEMAN", "INDUNG"]


def head_surface_y(x, z, embed=0.0):
    """Front (-Y) surface of the head ellipsoid at (x, z) in Head-pivot space, plus `embed` toward +Y."""
    u = 1.0 - (x / HEAD_R[0]) ** 2 - ((z - HEAD_C[2]) / HEAD_R[2]) ** 2
    return -HEAD_R[1] * math.sqrt(max(0.0, u)) + embed


def tag(obj, prefix, expr=None, fx=None):
    obj["chr"] = prefix
    if expr is not None:
        obj["expr"] = expr
        hide = expr != "neutral"
        obj.hide_render = hide
        obj.hide_viewport = hide
    if fx is not None:
        obj["fx"] = fx
        obj.hide_render = True
        obj.hide_viewport = True
    return obj


# ---------------------------------------------------------------- face sets
def half_torus(name, loc, major, minor, mat, hp, col, keep_top=True, zscale=1.0):
    """Arc made from a torus facing -Y: keep_top -> upper arc (lid liner / frown), else lower arc (smile)."""
    import bmesh
    t = C.torus(name, loc, (R(90), 0, 0), major, minor, mat, hp, col, 32, 8)
    bm = bmesh.new()
    bm.from_mesh(t.data)
    kill = [v for v in bm.verts if (v.co.y < 0.003 if keep_top else v.co.y > -0.003)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(t.data)
    bm.free()
    t.scale = (1.0, 1.0, zscale)
    return t


def build_girl_face(P, hp, col, m):
    """Jule: almond eyes with liner + lash flicks, thin straight brows, small red-pink lips, soft smile.
    Extra expressions: jule_pout (monyong) and cemberut (protes)."""
    S = C.sphere

    def eyes(expr, z=0.228, lid=True, sq=1.0):
        for sd, sx, sg in (("L", 0.072, 1), ("R", -0.072, -1)):
            tag(S(f"{P}_Eye_{expr}_{sd}", (sx, head_surface_y(sx, z, 0.010), z), (0.028, 0.016, 0.020 * sq), m["eye"], hp, col, 1), P, expr)
            if lid:
                tag(half_torus(f"{P}_Liner_{expr}_{sd}", (sx, head_surface_y(sx, z + 0.004, 0.001), z + 0.004), 0.029, 0.0048,
                               m["eye"], hp, col, True, 0.62 * sq), P, expr)
            lash(expr, sx, sg, z + 0.012)

    def lash(expr, sx, sg, z):
        for k, (dx, ang, ln) in enumerate(((0.029, 40, 0.024), (0.020, 62, 0.018))):
            x = sx + dx * sg
            l = C.capsule(f"{P}_Lash_{expr}_{sd_name(sg)}{k}", (x, head_surface_y(x, z, 0.0), z), (0, R(90 - ang * sg), 0),
                          0.0035, ln, m["eye"], hp, col)
            tag(l, P, expr)

    def brows(expr, z=0.29, tilt=0.0):
        for sd, sx, sg in (("L", 0.072, 1), ("R", -0.072, -1)):
            b = C.capsule(f"{P}_Brow_{expr}_{sd}", (sx, head_surface_y(sx, z, 0.001), z), (0, R(90 + tilt * sg), 0),
                          0.0068, 0.05, m["brow"], hp, col)
            b.scale = (0.85, 0.5, 1.0)
            tag(b, P, expr)

    # neutral: senyum tipis manis
    eyes("neutral")
    brows("neutral")
    tag(half_torus(f"{P}_Mouth_Smile", (0, head_surface_y(0, 0.138, 0.004), 0.138), 0.019, 0.0058, m["lip"], hp, col, False, 0.8), P, "neutral")
    # jule_pout: bibir sedikit monyong
    eyes("jule_pout")
    brows("jule_pout", 0.296, -4)
    tag(S(f"{P}_Mouth_Pout", (0, head_surface_y(0, 0.125, -0.006), 0.125), (0.017, 0.016, 0.013), m["lip"], hp, col, 1), P, "jule_pout")
    tag(S(f"{P}_Mouth_PoutLine", (0, head_surface_y(0, 0.125, -0.021), 0.125), (0.010, 0.004, 0.0025), m["mouthdark"], hp, col, 1), P, "jule_pout")
    # cemberut: brows pulled down-in, frown arc, slightly narrowed eyes
    eyes("cemberut", 0.226, True, 0.8)
    brows("cemberut", 0.284, -14)
    tag(half_torus(f"{P}_Mouth_Frown", (0, head_surface_y(0, 0.118, 0.004), 0.118), 0.017, 0.0058, m["lip"], hp, col, True, 0.7), P, "cemberut")
    tag(S(f"{P}_Mouth_FrownPuff", (0, head_surface_y(0, 0.112, 0.004), 0.112), (0.012, 0.006, 0.006), m["lip"], hp, col, 1), P, "cemberut")
    # lashes for the shared kaget / marah sets, outer-corner flicks for ketawa
    for sd, sx, sg in (("L", 0.074, 1), ("R", -0.074, -1)):
        lash("kaget", sx + 0.008 * sg, sg, 0.262)
        lash("marah", sx, sg, 0.238)
        lash("ketawa", sx - 0.002 * sg, sg, 0.222)


def sd_name(sg):
    return "L" if sg > 0 else "R"


def build_face(P, hp, col, m, girl=False):
    S = C.sphere
    if girl:
        build_girl_face(P, hp, col, m)
    # --- neutral: glossy bead eyes, level brows, small mouth (kuping-ngiung look)
    for sd, sx in (() if girl else (("L", 0.072), ("R", -0.072))):
        tag(S(f"{P}_Eye_{sd}", (sx, head_surface_y(sx, 0.23, 0.010), 0.23), (0.025, 0.018, 0.028), m["eye"], hp, col, 1), P, "neutral")
        b = C.capsule(f"{P}_Brow_{sd}", (sx, head_surface_y(sx, 0.292, 0.002), 0.292), (0, R(90), 0), 0.0095, 0.05, m["brow"], hp, col)
        b.scale = (0.85, 0.5, 1.0)
        tag(b, P, "neutral")
    if not girl:
        tag(S(f"{P}_Mouth", (0, head_surface_y(0, 0.125, 0.008), 0.125), (0.034, 0.011, 0.013), m["mouth"], hp, col, 1), P, "neutral")

    # --- kaget / melotot: big white eyeballs + small pupils, raised brows, O-mouth
    for sd, sx, sg in (("L", 0.074, 1), ("R", -0.074, -1)):
        y0 = head_surface_y(sx, 0.232, 0.010)
        tag(S(f"{P}_EyeWhite_Kaget_{sd}", (sx, y0, 0.232), (0.040, 0.020, 0.046), m["eyewhite"], hp, col, 1), P, "kaget")
        tag(S(f"{P}_Pupil_Kaget_{sd}", (sx, y0 - 0.014, 0.232), (0.013, 0.008, 0.015), m["eye"], hp, col, 1), P, "kaget")
        b = C.capsule(f"{P}_Brow_Kaget_{sd}", (sx * 1.02, head_surface_y(sx, 0.302, 0.001), 0.302),
                      (0, R(90 + 12 * sg), 0), 0.0095, 0.05, m["brow"], hp, col)
        b.scale = (0.85, 0.5, 1.0)
        tag(b, P, "kaget")
    tag(S(f"{P}_Mouth_Kaget", (0, head_surface_y(0, 0.115, 0.010), 0.115), (0.024, 0.012, 0.032), m["mouthdark"], hp, col, 1), P, "kaget")

    # --- ketawa: closed happy-arc eyes (^ ^), open grin with teeth + tongue
    import bmesh
    for sd, sx in (("L", 0.072), ("R", -0.072)):
        t = C.torus(f"{P}_EyeArc_Ketawa_{sd}", (sx, head_surface_y(sx, 0.222, 0.006), 0.222), (R(90), 0, 0),
                    0.022, 0.0065, m["eye"], hp, col, 32, 10)
        bm = bmesh.new()
        bm.from_mesh(t.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.004], context="VERTS")
        bm.to_mesh(t.data)
        bm.free()
        tag(t, P, "ketawa")
        b = C.capsule(f"{P}_Brow_Ketawa_{sd}", (sx, head_surface_y(sx, 0.296, 0.001), 0.296), (0, R(90), 0), 0.0095, 0.05, m["brow"], hp, col)
        b.scale = (0.85, 0.5, 1.0)
        tag(b, P, "ketawa")
    tag(S(f"{P}_Mouth_Ketawa", (0, head_surface_y(0, 0.118, 0.012), 0.118), (0.055, 0.014, 0.034), m["mouthdark"], hp, col, 1), P, "ketawa")
    if P not in ("JULE", "JULEK", "ASEP"):  # keputusan pemilik 29 Des 2026: Jule & Asep tanpa gigi
        tag(S(f"{P}_Teeth_Ketawa", (0, head_surface_y(0, 0.138, 0.006), 0.138), (0.040, 0.008, 0.009), m["eyewhite"], hp, col, 1), P, "ketawa")
    tag(S(f"{P}_Tongue_Ketawa", (0, head_surface_y(0, 0.100, 0.008), 0.100), (0.026, 0.009, 0.012), m["tongue"], hp, col, 1), P, "ketawa")

    # --- marah / ngabangus: beads, brows angled down-in, wide shouting mouth
    for sd, sx, sg in (("L", 0.072, 1), ("R", -0.072, -1)):
        tag(S(f"{P}_Eye_Marah_{sd}", (sx, head_surface_y(sx, 0.228, 0.010), 0.228), (0.025, 0.018, 0.026), m["eye"], hp, col, 1), P, "marah")
        b = C.capsule(f"{P}_Brow_Marah_{sd}", (sx * 0.95, head_surface_y(sx, 0.280, 0.001), 0.280),
                      (0, R(90 - 22 * sg), 0), 0.0105, 0.055, m["brow"], hp, col)
        b.scale = (0.85, 0.5, 1.0)
        tag(b, P, "marah")
    tag(S(f"{P}_Mouth_Marah", (0, head_surface_y(0, 0.118, 0.010), 0.118), (0.042, 0.012, 0.022), m["mouthdark"], hp, col, 1), P, "marah")

    # cheek blush (always on) + sweat drop fx (hidden; obj["fx"] == "sweat")
    for sd, sx in (("L", 0.118), ("R", -0.118)):
        bs = (0.038, 0.008, 0.024) if girl else (0.030, 0.008, 0.018)
        tag(S(f"{P}_Blush_{sd}", (sx, head_surface_y(sx, 0.165, 0.006), 0.165), bs, m["blush"], hp, col, 1,
              rot=(0, 0, R(-30 if sx > 0 else 30))), P)
    tag(S(f"{P}_Sweat", (0.19, -0.10, 0.33), (0.022, 0.018, 0.034), m["sweat"], hp, col, 2), P, fx="sweat")


# ---------------------------------------------------------------- hair / headwear
def build_hair(P, spec, hp, col, m):
    style = spec["hair_style"]
    hr = (HEAD_R[0] * 1.045, HEAD_R[1] * 1.045, HEAD_R[2] * 1.045)

    def cut(front, back):
        return lambda x, y, z: z > front + (y + 0.21) / 0.42 * (back - front)

    if style in ("quiff", "spiky", "neat", "cap"):
        C.sphere  # noqa
        tag(C.shell_from_ellipsoid(f"{P}_Hair", HEAD_C, hr, cut(0.335, 0.07), 0.014, m["hair"], hp, col), P)
        for sd, sx in (("L", 0.192), ("R", -0.192)):
            tag(C.sphere(f"{P}_Sideburn_{sd}", (sx, -0.03, 0.27), (0.026, 0.040, 0.055), m["hair"], hp, col, 1), P)
    if style == "quiff":
        tag(C.sphere(f"{P}_Quiff", (0.035, -0.13, 0.405), (0.11, 0.075, 0.055), m["hair"], hp, col, 2, rot=(R(-25), 0, R(-12))), P)
        tag(C.sphere(f"{P}_Quiff2", (-0.06, -0.10, 0.42), (0.08, 0.07, 0.045), m["hair"], hp, col, 2, rot=(R(-20), 0, R(15))), P)
    elif style == "spiky":
        spikes = [(0.0, -0.12, 0.41, -40, 0), (0.09, -0.10, 0.40, -35, -25), (-0.09, -0.10, 0.40, -35, 25),
                  (0.05, 0.0, 0.445, -10, -18), (-0.05, 0.0, 0.445, -10, 18), (0.13, 0.03, 0.39, 10, -45),
                  (-0.13, 0.03, 0.39, 10, 45), (0.0, 0.10, 0.42, 35, 0)]
        for i, (x, y, z, rx, ry) in enumerate(spikes):
            tag(C.cone(f"{P}_Spike_{i}", (x, y, z), (R(rx), R(ry), 0), 0.055, 0.004, 0.13, m["hair"], hp, col, 16, 1), P)
    elif style == "neat":
        tag(C.sphere(f"{P}_Parting", (0.06, -0.10, 0.40), (0.12, 0.08, 0.04), m["hair"], hp, col, 2, rot=(R(-22), 0, R(-8))), P)
    elif style == "cap":
        cr = (HEAD_R[0] * 1.10, HEAD_R[1] * 1.10, HEAD_R[2] * 1.10)
        tag(C.shell_from_ellipsoid(f"{P}_Cap", HEAD_C, cr, lambda x, y, z: z > 0.305, 0.012, m["cap"], hp, col), P)
        brim = C.cylinder(f"{P}_CapBrim", (0, -0.215, 0.318), (R(-8), 0, 0), 0.12, 0.014, m["cap"], hp, col, bevel=0.005)
        brim.scale = (1.0, 0.75, 1.0)
        tag(brim, P)
        tag(C.sphere(f"{P}_CapButton", (0, 0.0, 0.454), (0.02, 0.02, 0.012), m["cap"], hp, col, 1), P)
    elif style == "bun":
        tag(C.shell_from_ellipsoid(f"{P}_Hair", HEAD_C, hr, cut(0.33, 0.05), 0.014, m["hair"], hp, col), P)
        tag(C.sphere(f"{P}_Bun", (0, 0.17, 0.34), (0.075, 0.07, 0.07), m["hair"], hp, col, 2), P)
    elif style == "peci":
        tag(C.shell_from_ellipsoid(f"{P}_Hair", HEAD_C, hr, lambda x, y, z: (z > 0.12 and y > -0.02) or z > 0.36,
                                   0.012, m["hair"], hp, col), P)
        peci = C.cylinder(f"{P}_Peci", (0, 0.012, 0.372), (R(-6), 0, 0), 1.0, 1.0, m["peci"], hp, col, bevel=0.0, verts=48)
        peci.scale = (0.226, 0.212, 0.13)
        tag(peci, P)
        for sd, sg in (("L", 1), ("R", -1)):
            mu = C.sphere(f"{P}_Moustache_{sd}", (0.03 * sg, head_surface_y(0.03, 0.155, 0.004), 0.155), (0.034, 0.012, 0.012),
                          m["hair"], hp, col, 1, rot=(0, R(14 * sg), 0))
            tag(mu, P)
    elif style == "hijab":
        # dome over the head with an oval face opening, under-chin wrap and a shoulder cape (khimar)
        hjr = (HEAD_R[0] * 1.08, HEAD_R[1] * 1.08, HEAD_R[2] * 1.08)

        def keep(x, y, z):
            return not (y < -0.02 and (x / 0.145) ** 2 + ((z - 0.205) / 0.170) ** 2 < 1.0)

        tag(C.shell_from_ellipsoid(f"{P}_HijabDome", (0, 0.005, 0.215), hjr, keep, 0.012, m["hijab"], hp, col), P)
        rim = C.torus(f"{P}_HijabRim", (0, -0.150, 0.205), (R(90), 0, 0), 0.145, 0.017, m["hijab"], hp, col, 64, 12)
        rim.scale = (1.0, 0.170 / 0.145, 1.0)
        tag(rim, P)
        tag(C.sphere(f"{P}_HijabWrap", (0, 0.02, -0.025), (0.165, 0.150, 0.105), m["hijab"], hp, col, 2), P)


# ---------------------------------------------------------------- body
def build_character(P, spec=None):
    spec = spec or SPECS[P]
    col = bpy.data.collections.new(spec["col"])
    bpy.context.scene.collection.children.link(col)
    longs = spec.get("long_sleeves", False)
    belly = spec.get("belly", 1.0)

    m = {
        "skin": C.make_clay_mat(f"Clay_Skin_{P}", spec["skin"], 0.64, 0.14),
        "earin": C.make_clay_mat(f"Clay_EarIn_{P}", tuple(c * 0.85 for c in spec["skin"]), 0.7, 0.1),
        "shirt": C.make_clay_mat(f"Clay_Shirt_{P}", spec["shirt"], 0.74, 0.02),
        "shirt2": C.make_clay_mat(f"Clay_Shirt2_{P}", tuple(min(1, c * 0.72) for c in spec["shirt"]), 0.76, 0.02),
        "trim": C.make_clay_mat("Clay_TrimWhite", (0.90, 0.88, 0.83), 0.7, 0.02),
        "pants": C.make_clay_mat(f"Clay_Pants_{P}", spec["pants"], 0.76, 0.0),
        "shoe": C.make_clay_mat(f"Clay_Shoe_{P}", spec["shoe"], 0.6, 0.0),
        "sole": C.make_clay_mat("Clay_Sole", (0.12, 0.11, 0.11), 0.7, 0.0),
        "hair": C.make_clay_mat(f"Clay_Hair_{P}", spec["hair"], 0.58, 0.0, 0.05),
        "brow": C.make_clay_mat(f"Clay_Brow_{P}", tuple(c * 0.8 for c in spec["hair"]) if P != "KAKEK" else (0.7, 0.7, 0.68), 0.6, 0.0),
        "eye": C.make_glossy_mat("Clay_EyeBead", (0.015, 0.015, 0.018), 0.04),
        "eyewhite": C.make_clay_mat("Clay_EyeWhite", (0.95, 0.95, 0.93), 0.35, 0.02, 0.005),
        "mouth": C.make_clay_mat("Clay_Mouth", (0.42, 0.13, 0.14), 0.52, 0.06),
        "mouthdark": C.make_clay_mat("Clay_MouthDark", (0.16, 0.035, 0.045), 0.6, 0.0, 0.01),
        "tongue": C.make_clay_mat("Clay_Tongue", (0.85, 0.36, 0.38), 0.55, 0.05),
        "blush": C.make_clay_mat("Clay_BlushStrong", (0.96, 0.42, 0.50), 0.7, 0.05, 0.01) if spec.get("girl")
        else C.make_clay_mat("Clay_Blush", (0.92, 0.48, 0.45), 0.7, 0.05, 0.01),
        "lip": C.make_clay_mat("Clay_LipTint", (0.86, 0.20, 0.30), 0.45, 0.06, 0.005),
        "sweat": C.make_glossy_mat("Clay_Sweat", (0.55, 0.8, 1.0), 0.03),
        "cap": C.make_clay_mat(f"Clay_Cap_{P}", spec.get("cap", (0.2, 0.3, 0.7)), 0.7, 0.0),
        "hijab": C.make_clay_mat(f"Clay_Hijab_{P}", spec.get("hijab", (0.4, 0.1, 0.12)), 0.76, 0.02, 0.05),
        "peci": C.make_clay_mat("Clay_Peci", (0.02, 0.02, 0.022), 0.85, 0.0, 0.04),
    }
    S = C.sphere

    root = C.empty(f"{P}_Root", (0, 0, 0), None, col, 0.3, "CIRCLE")
    sc = spec.get("scale", 1.0)
    root.scale = (sc, sc, sc)
    root["chr"] = P
    root["expressions"] = "neutral,kaget,ketawa,marah" + (",jule_pout,cemberut" if spec.get("girl") else "")

    pelvis = C.empty(f"{P}_Pelvis", (0, 0, 0.72), root, col, 0.12)
    spine = C.empty(f"{P}_Spine", (0, 0, 0.06), pelvis, col, 0.12)

    # hips / gamis skirt
    if spec["detail"] == "skirt":
        # long light-blue skirt (rok panjang) from the waist; loose top hangs over the waistband
        prof = [(0.150, 0.10), (0.178, 0.04), (0.200, -0.10), (0.228, -0.30), (0.255, -0.50), (0.265, -0.60), (0.255, -0.625)]
        tag(C.lathe(f"{P}_Skirt", prof, m["pants"], pelvis, col, 48, 0.80, 0.012, 2), P)
        tag(S(f"{P}_TopHem", (0, 0, 0.09), (0.205, 0.158, 0.075), m["shirt"], pelvis, col), P)
    elif spec["detail"] == "gamis":
        prof = [(0.150, 0.12), (0.180, 0.04), (0.205, -0.10), (0.235, -0.30), (0.262, -0.50), (0.272, -0.60), (0.262, -0.625)]
        tag(C.lathe(f"{P}_Gamis", prof, m["shirt"], pelvis, col, 48, 0.80, 0.012, 2), P)
    else:
        tag(S(f"{P}_Hips", (0, 0, 0.0), (0.17, 0.13, 0.14), m["pants"], pelvis, col), P)

    # legs with knee pivots (sitting = thigh -90 deg X, knee +90 deg X)
    for sd, sx in (("L", 0.085), ("R", -0.085)):
        leg = C.empty(f"{P}_Leg_{sd}", (sx, 0, -0.02), pelvis, col, 0.08)
        tag(C.capsule(f"{P}_Thigh_{sd}", (0, 0, -0.14), (0, 0, 0), 0.078, 0.30, m["pants"], leg, col), P)
        knee = C.empty(f"{P}_Knee_{sd}", (0, 0, -0.28), leg, col, 0.06)
        tag(S(f"{P}_KneeCap_{sd}", (0, 0, 0), (0.074, 0.074, 0.074), m["pants"], knee, col), P)
        tag(C.capsule(f"{P}_Shin_{sd}", (0, 0, -0.14), (0, 0, 0), 0.072, 0.28, m["pants"], knee, col), P)
        tag(S(f"{P}_Shoe_{sd}", (0, -0.04, -0.345), (0.080, 0.125, 0.066), m["shoe"], knee, col), P)
        tag(S(f"{P}_Sole_{sd}", (0, -0.04, -0.388), (0.078, 0.122, 0.022), m["sole"], knee, col, 1), P)

    # torso + clothing details (pushed to -Y so they do not sink into the torso)
    tag(S(f"{P}_Torso", (0, 0, 0.18), (0.19 * belly, 0.14 * belly, 0.23), m["shirt"], spine, col), P)
    tag(C.capsule(f"{P}_Collar", (0, -0.01, 0.39), (R(8), 0, 0), 0.11, 0.05, m["trim"] if spec["detail"] != "gamis" else m["shirt2"], spine, col), P)
    det = spec["detail"]
    if det == "pocket":
        tag(S(f"{P}_Pocket", (0.08, -0.126 * belly, 0.24), (0.045, 0.012, 0.05), m["shirt2"], spine, col, 1), P)
    elif det == "stripe":
        for i, z in enumerate((0.16, 0.24)):
            band = C.torus(f"{P}_Stripe_{i}", (0, 0, z), (0, 0, 0), 0.186, 0.017, m["trim"], spine, col, 48, 10)
            band.scale = (1.0, 0.138 / 0.186, 1.0)
            tag(band, P)
    elif det == "collar":
        for sd, sg in (("L", 1), ("R", -1)):
            fl = S(f"{P}_CollarFlap_{sd}", (0.045 * sg, -0.118, 0.355), (0.05, 0.012, 0.035), m["trim"], spine, col, 1,
                   rot=(R(-30), 0, R(-25 * sg)))
            tag(fl, P)
        for i, z in enumerate((0.30, 0.22, 0.14)):
            tag(S(f"{P}_Button_{i}", (0, -0.139 * belly * math.sqrt(max(0.0, 1 - ((z - 0.18) / 0.23) ** 2)) - 0.002, z),
                  (0.012, 0.006, 0.012), m["trim"], spine, col, 1), P)
    elif det == "gamis":
        tag(S(f"{P}_Brooch", (0, -0.15, 0.30), (0.018, 0.008, 0.018), m["trim"], spine, col, 1), P)

    # arms (shoulder > elbow pivots); long sleeves cover the forearm
    for sd, sx in (("L", 0.21), ("R", -0.21)):
        sh = C.empty(f"{P}_Shoulder_{sd}", (sx * belly, 0, 0.33), spine, col, 0.06)
        tag(S(f"{P}_ShoulderCap_{sd}", (0, 0, 0), (0.068, 0.068, 0.068), m["shirt"], sh, col), P)
        puffy = spec.get("puffy", False)
        if puffy:
            tag(S(f"{P}_UpperArm_{sd}", (sx * 0.06, 0, -0.11), (0.074, 0.072, 0.13), m["shirt"], sh, col), P)
        else:
            tag(C.capsule(f"{P}_UpperArm_{sd}", (sx * 0.06, 0, -0.11), (0, 0, 0), 0.060, 0.22, m["shirt"], sh, col), P)
        if not longs:
            tag(C.capsule(f"{P}_SleeveCuff_{sd}", (sx * 0.06, 0, -0.205), (0, 0, 0), 0.064, 0.026, m["shirt2"], sh, col), P)
        el = C.empty(f"{P}_Elbow_{sd}", (sx * 0.06, 0, -0.22), sh, col, 0.05)
        tag(S(f"{P}_ElbowCap_{sd}", (0, 0, 0), (0.058, 0.058, 0.058), m["shirt"] if longs else m["skin"], el, col), P)
        if spec.get("puffy"):
            tag(S(f"{P}_Forearm_{sd}", (0, 0, -0.095), (0.066, 0.064, 0.11), m["shirt"], el, col), P)
        else:
            tag(C.capsule(f"{P}_Forearm_{sd}", (0, 0, -0.10), (0, 0, 0), 0.052 if longs else 0.050, 0.20,
                          m["shirt"] if longs else m["skin"], el, col), P)
        if longs:
            tag(C.capsule(f"{P}_WristCuff_{sd}", (0, 0, -0.19), (0, 0, 0), 0.056, 0.03, m["shirt2"], el, col), P)
        tag(S(f"{P}_Hand_{sd}", (0, 0, -0.225), (0.058, 0.052, 0.062), m["skin"], el, col), P)
        tag(S(f"{P}_Thumb_{sd}", (0.0, -0.045, -0.205), (0.022, 0.022, 0.03), m["skin"], el, col, 1), P)
        if spec.get("girl") and sd == "R":
            fg = C.capsule(f"{P}_IndexFinger_R", (0.0, -0.022, -0.285), (0, 0, 0), 0.016, 0.085, m["skin"], el, col)
            tag(fg, P, fx="finger_up")

    # head
    hp = C.empty(f"{P}_Head", (0, 0, 0.44), spine, col, 0.1)
    tag(C.capsule(f"{P}_Neck", (0, 0, 0.0), (0, 0, 0), 0.065, 0.10, m["skin"], hp, col), P)
    tag(S(f"{P}_HeadMesh", HEAD_C, HEAD_R, m["skin"], hp, col), P)
    if spec.get("girl"):
        tag(S(f"{P}_Nose", (0, -0.190, 0.185), (0.026, 0.028, 0.023), m["skin"], hp, col), P)
    else:
        tag(S(f"{P}_Nose", (0, -0.195, 0.19), (0.036, 0.038, 0.032), m["skin"], hp, col), P)
    if spec["hair_style"] != "hijab":
        for sd, sx, sg in (("L", 0.205, 1), ("R", -0.205, -1)):
            tag(S(f"{P}_Ear_{sd}", (sx, 0.01, 0.20), (0.042, 0.055, 0.065), m["skin"], hp, col), P)
            tag(S(f"{P}_EarInner_{sd}", (sx + 0.014 * sg, 0.005, 0.20), (0.024, 0.034, 0.040), m["earin"], hp, col, 1), P)
    build_face(P, hp, col, m, spec.get("girl", False))
    build_hair(P, spec, hp, col, m)
    if spec["hair_style"] == "hijab":
        # khimar cape over the shoulders (on the spine so it stays put when the head turns)
        drop = spec.get("cape_drop", 0.09)

        def bib(x, y, z):  # front of the khimar hangs lower in a soft point
            if z < 0.36 and y < 0:
                z -= drop * (-y / 0.25) ** 2 * (0.36 - z) / 0.16
            return x, y, z
        prof = [(0.085, 0.47), (0.16, 0.445), (0.25, 0.405), (0.31, 0.35), (0.335, 0.28), (0.335, 0.20)]
        if spec.get("girl"):  # snugger wrap so raised arms read clearly
            prof = [(0.085, 0.47), (0.16, 0.445), (0.235, 0.405), (0.28, 0.35), (0.295, 0.28), (0.295, 0.225)]
        tag(C.lathe(f"{P}_HijabCape", prof, m["hijab"], spine, col, 48, 0.76, 0.014, 2, bib), P)
    return root


# ---------------------------------------------------------------- pose + expression API (import from shot builders)
POSES = {
    "idle": {},
    "photo_pose": {"Shoulder_L": (0, 0, R(0)), "Elbow_L": (R(-110), 0, R(-20)), "Shoulder_R": (R(-10), R(-8), 0)},
    "push_left": {"Spine": (R(6), R(16), 0), "Shoulder_L": (R(-70), 0, R(10)), "Elbow_L": (R(-20), 0, 0),
                  "Shoulder_R": (R(-75), 0, R(-15)), "Elbow_R": (R(-15), 0, 0), "Leg_L": (0, R(8), 0), "Leg_R": (0, R(4), 0)},
    "push_right": {"Spine": (R(6), R(-16), 0), "Shoulder_R": (R(-70), 0, R(-10)), "Elbow_R": (R(-20), 0, 0),
                   "Shoulder_L": (R(-75), 0, R(15)), "Elbow_L": (R(-15), 0, 0), "Leg_L": (0, R(-4), 0), "Leg_R": (0, R(-8), 0)},
    "shock": {"Spine": (R(-6), 0, 0), "Head": (R(-6), 0, 0), "Shoulder_L": (R(-20), 0, R(55)), "Elbow_L": (R(-70), 0, R(20)),
              "Shoulder_R": (R(-20), 0, R(-55)), "Elbow_R": (R(-70), 0, R(-20))},
    "laugh": {"Spine": (R(-10), 0, 0), "Head": (R(-12), 0, 0), "Shoulder_L": (R(-30), 0, R(15)), "Elbow_L": (R(-85), 0, R(-30)),
              "Shoulder_R": (R(-30), 0, R(-15)), "Elbow_R": (R(-85), 0, R(30))},
    "scold": {"Spine": (R(5), 0, 0), "Head": (R(4), 0, R(-5)), "Shoulder_L": (0, 0, R(35)), "Elbow_L": (R(-60), R(0), R(-75)),
              "Shoulder_R": (R(-80), 0, R(-5)), "Elbow_R": (R(-30), 0, 0)},
    "whisper": {"Spine": (R(8), R(-12), 0), "Head": (0, 0, R(-18)), "Shoulder_R": (R(-60), 0, R(-25)), "Elbow_R": (R(-100), 0, R(15))},
    "jule_finger_up": {"Head": (0, R(-7), R(-6)), "Spine": (0, R(3), 0),
                       "Shoulder_R": (R(-20), R(58), 0), "Elbow_R": (0, R(135), 0),
                       "Shoulder_L": (R(-10), 0, R(4)), "Elbow_L": (R(-30), 0, 0)},
    "jule_protest": {"Spine": (R(-8), 0, 0), "Head": (R(4), 0, R(6)),
                     "Shoulder_L": (R(-28), R(-22), 0), "Elbow_L": (R(-95), 0, R(-10)),
                     "Shoulder_R": (R(-28), R(22), 0), "Elbow_R": (R(-95), 0, R(10)),
                     "Leg_L": (R(-6), 0, R(4)), "Leg_R": (R(4), 0, R(-3))},
    "sit": {"Pelvis_z": 0.47, "Leg_L": (R(-90), 0, R(3)), "Knee_L": (R(90), 0, 0), "Leg_R": (R(-90), 0, R(-3)),
            "Knee_R": (R(90), 0, 0), "Shoulder_L": (R(-35), 0, R(5)), "Elbow_L": (R(-45), 0, 0),
            "Shoulder_R": (R(-35), 0, R(-5)), "Elbow_R": (R(-45), 0, 0)},
}
PIVOTS = ["Pelvis", "Spine", "Head", "Shoulder_L", "Shoulder_R", "Elbow_L", "Elbow_R", "Leg_L", "Leg_R", "Knee_L", "Knee_R"]


def apply_pose(P, pose_name, keyframe_frame=None):
    """Reset all pivots then apply POSES[pose_name]. Optionally keyframe rotation at keyframe_frame."""
    pose = POSES[pose_name]
    for pv in PIVOTS:
        ob = bpy.data.objects.get(f"{P}_{pv}")
        if ob is None:
            continue
        ob.rotation_euler = pose.get(pv, (0, 0, 0))
        if keyframe_frame is not None:
            ob.keyframe_insert("rotation_euler", frame=keyframe_frame)
    pel = bpy.data.objects.get(f"{P}_Pelvis")
    if pel is not None:
        pel.location.z = pose.get("Pelvis_z", 0.72)
        if keyframe_frame is not None:
            pel.keyframe_insert("location", frame=keyframe_frame)


def set_expression(P, expr, keyframe_frame=None):
    """Show only face objects whose obj['expr'] == expr (neutral|kaget|ketawa|marah)."""
    for ob in bpy.data.objects:
        if ob.get("chr") == P and "expr" in ob:
            hide = ob["expr"] != expr
            ob.hide_render = hide
            ob.hide_viewport = hide
            if keyframe_frame is not None:
                ob.keyframe_insert("hide_render", frame=keyframe_frame)
                ob.keyframe_insert("hide_viewport", frame=keyframe_frame)


PRESETS = {  # one-call combos: (pose, expression, fx list)
    "jule_finger_up": ("jule_finger_up", "jule_pout", ["finger_up"]),   # S02 "Eh, maneh nyaho teu?" + S24 protest
    "jule_pout": ("idle", "jule_pout", []),
    "jule_protest": ("jule_protest", "cemberut", []),
}


def apply_preset(P, name, keyframe_frame=None):
    pose, expr, fxs = PRESETS[name]
    apply_pose(P, pose, keyframe_frame)
    set_expression(P, expr, keyframe_frame)
    for fx in ("finger_up",):
        set_fx(P, fx, fx in fxs)


def set_fx(P, fx, on=True):
    for ob in bpy.data.objects:
        if ob.get("chr") == P and ob.get("fx") == fx:
            ob.hide_render = not on
            ob.hide_viewport = not on


def main():
    C.clear_scene()
    for i, P in enumerate(LIBRARY_CAST):
        root = build_character(P)
        root.location.x = (i - 1.5) * 0.75
    C.save_blend(C.ASSETS_DIR / "characters_library.blend")


if __name__ == "__main__":
    main()
