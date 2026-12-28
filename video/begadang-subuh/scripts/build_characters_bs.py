"""Cast for begadang-subuh -> assets/characters_begadang.blend (Blender 5.2+, Eevee, 60 fps).

Run: blender -b --python scripts/build_characters_bs.py

Re-uses the foto-bertiga character builder (same clay look, rig pivots, face sets, pose/expression API):
  import build_characters as BC  ->  BC.apply_pose / BC.set_expression / BC.set_fx work on these objects too.
Changes for this episode:
- MANEH: + over-ear gaming headset on the head (fx "headset", ON by default) and eye bags in 3 levels
         (fx "eyebag1" / "eyebag2" / "eyebag3", hidden; shot builder turns on one level per act).
- JULE (versi blonde, permintaan pemilik channel 9 Des 2026): same face/outfit as foto-bertiga Jule, but NO hijab:
         long straight blonde hair worn loose (cap + side-swept bangs + long back panel + two front strands over the
         shoulders), plus her own headset (fx "headset").
Prefixes stay MANEH_ / JULE_ so foto-bertiga POSES / PRESETS keep working.
"""
import copy
import math
import pathlib
import sys

import bpy

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, r"D:\Anim\video\foto-bertiga\scripts")
import bs_clay as BS  # noqa: E402  (begadang paths)
import build_characters as BC  # noqa: E402
import fb_clay as C  # noqa: E402  (same helpers BC uses)

R = math.radians
HC, HR = BC.HEAD_C, BC.HEAD_R
BLONDE = (0.62, 0.30, 0.085)   # honey / ginger blonde (owner reference photo)


def headset(P, col, hp, wide=0.0):
    """wide: push band/cups outward so they sit over thick hair instead of clipping into it."""
    m_b = C.make_clay_mat("HS_Black_chr", (0.05, 0.05, 0.06), 0.5, 0.0)
    m_glow = C.make_emit_mat("HS_Glow_chr", (0.6, 0.2, 1.0), strength=5.0)
    band = C.torus(f"{P}_HS_Band", (0, 0.01, HC[2] - 0.01), (R(90), 0, 0), 0.25 + wide, 0.016, m_b, hp, col)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(band.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.0], context="VERTS")  # ring in XZ; local +Y = world up
    bm.to_mesh(band.data)
    bm.free()
    BC.tag(band, P, fx="headset")
    for sd, sx in (("L", 1), ("R", -1)):
        cup = C.cylinder(f"{P}_HS_Cup_{sd}", (sx * (0.235 + wide), 0.01, HC[2] - 0.01), (0, R(90), 0), 0.075, 0.05, m_b, hp, col, bevel=0.012)
        BC.tag(cup, P, fx="headset")
        g = C.torus(f"{P}_HS_Glow_{sd}", (sx * (0.262 + wide), 0.01, HC[2] - 0.01), (0, R(90), 0), 0.05, 0.006, m_glow, hp, col)
        BC.tag(g, P, fx="headset")
    # mic boom from the left cup to the mouth; with thick hair (wide>0) it starts further forward so it stays in front of
    # the face-framing locks instead of passing through them
    from mathutils import Vector
    p0 = Vector((0.25 + wide, -0.03 - wide * 0.9, HC[2] - 0.03))
    p1 = Vector((0.09, -0.235 - wide * 0.3, 0.12))
    d = p1 - p0
    mic = C.capsule(f"{P}_HS_Mic", tuple((p0 + p1) / 2), d.to_track_quat("Z", "Y").to_euler(), 0.008, d.length, m_b, hp, col, subsurf=0)
    BC.tag(mic, P, fx="headset")
    for ob in bpy.data.objects:
        if ob.get("chr") == P and ob.get("fx") == "headset":
            ob.hide_render = ob.hide_viewport = False


def eyebags(P, col, hp, girl=False):
    z = 0.228 if girl else 0.23
    for lvl, (colr, sc) in enumerate((((0.55, 0.40, 0.48), 0.8), ((0.42, 0.28, 0.40), 1.0), ((0.30, 0.18, 0.32), 1.2)), 1):
        m = C.make_clay_mat(f"Clay_EyeBag{lvl}_{P}", colr, 0.75, 0.05, 0.01)
        for sd, sx in (("L", 0.072), ("R", -0.072)):
            zz = z - 0.038 - 0.004 * lvl
            ob = C.sphere(f"{P}_EyeBag{lvl}_{sd}", (sx, BC.head_surface_y(sx, zz, 0.006), zz),
                          (0.032 * sc, 0.008, 0.011 * sc), m, hp, col, 1)
            BC.tag(ob, P, fx=f"eyebag{lvl}")


def lock(P, name, pts, mat, col, hp, width=0.03):
    """One smooth hair lock: bevelled curve through pts [(x, y, z, radius_scale), ...] in Head-pivot space."""
    cu = bpy.data.curves.new(f"{P}_{name}", "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 10
    cu.bevel_mode = "ROUND"
    cu.bevel_depth = width
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, (x, y, z, r) in zip(sp.points, pts):
        p.co = (x, y, z, 1.0)
        p.radius = r
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    ob = bpy.data.objects.new(f"{P}_{name}", cu)
    cu.materials.append(mat)
    ob.parent = hp
    col.objects.link(ob)
    return BC.tag(ob, P)


def blonde_hair(P, col, hp):
    """Jule blonde (9 Des 2026, ref. owner photos -> hairstyle only): honey/ginger blonde, wispy see-through bangs to
    the brows, curtain pieces at the cheeks, long layered hair with face-framing front locks flipping outward."""
    m = C.make_clay_mat(f"Clay_Hair_{P}", BLONDE, 0.5, 0.0, 0.05)
    m_dark = C.make_clay_mat(f"Clay_HairShade_{P}", tuple(c * 0.78 for c in BLONDE), 0.55, 0.0, 0.05)
    hr = (HR[0] * 1.05, HR[1] * 1.05, HR[2] * 1.05)
    # cap over the skull (hairline high at the front so the fringe sits on the forehead)
    BC.tag(C.shell_from_ellipsoid(f"{P}_Hair", HC, hr, lambda x, y, z: z > 0.36 + (y + 0.21) / 0.42 * (-0.34), 0.014, m, hp, col), P)
    # inner masses fill the gaps between locks (back of the head down to the shoulder blades, and behind the cheeks)
    BC.tag(C.sphere(f"{P}_HairMassBack", (0, 0.12, 0.02), (0.25, 0.13, 0.40), m_dark, hp, col, 2), P)
    BC.tag(C.sphere(f"{P}_HairMassLow", (0, 0.12, -0.30), (0.27, 0.10, 0.12), m_dark, hp, col, 2), P)
    for sd, sx in (("L", 1), ("R", -1)):
        BC.tag(C.sphere(f"{P}_HairMassSide_{sd}", (sx * 0.2, 0.02, 0.12), (0.06, 0.14, 0.3), m_dark, hp, col, 2), P)
    # see-through fringe: overlapping locks, pointed tips at the brows (z ~0.30; eyes at 0.228 stay clear)
    for k, x in enumerate((-0.1, -0.06, -0.02, 0.02, 0.06, 0.1)):
        sweep = 0.015 * (1 if x > 0 else -1)
        endz = 0.30 + 0.025 * abs(x) / 0.1 + (0.012 if k % 2 else 0.0)
        lock(P, f"Fringe{k}", [(x * 0.5, -0.04, 0.455, 1.0), (x * 0.95, -0.165, 0.415, 1.0), (x * 1.05 + sweep, -0.206, 0.355, 0.75),
                               (x * 1.1 + sweep * 1.6, -0.212, endz, 0.12)], m, col, hp, width=0.032)
    # curtain pieces: curve out to the cheekbones, pointed ends
    for sd, sx in (("L", 1), ("R", -1)):
        lock(P, f"Curtain_{sd}", [(sx * 0.11, -0.10, 0.445, 1.0), (sx * 0.16, -0.19, 0.36, 1.0), (sx * 0.195, -0.17, 0.26, 0.8),
                                  (sx * 0.20, -0.14, 0.15, 0.15)], m, col, hp, width=0.036)
        # face-framing front locks: hug the cheek, fall in front of the shoulder, ends flip outward (2 light locks)
        for n, (dx, dy, ln) in enumerate(((0.0, 0.01, 1.0), (0.03, 0.05, 0.9))):
            lock(P, f"Front_{sd}{n}", [(sx * (0.15 + dx), -0.11 + dy, 0.42, 1.0), (sx * (0.205 + dx), -0.10 + dy, 0.24, 1.0),
                                        (sx * (0.21 + dx), -0.10 + dy, 0.04, 1.0), (sx * (0.235 + dx), -0.15 + dy, -0.16 * ln, 0.95),
                                        (sx * (0.26 + dx), -0.14 + dy, -0.32 * ln, 0.75), (sx * (0.32 + dx), -0.10 + dy, -0.40 * ln, 0.15)],
                 m if n == 0 else m_dark, col, hp, width=0.042)
    # back layers: packed so neighbours overlap, alternating lengths, tips flip out
    xs = [(-0.22 + 0.055 * k) for k in range(9)]
    for k, x in enumerate(xs):
        ln = 1.0 if k % 2 == 0 else 0.9
        lock(P, f"Back{k}", [(x * 0.35, 0.03, 0.455, 1.0), (x * 0.95, 0.18, 0.36, 1.0), (x * 1.1, 0.23, 0.15, 1.0),
                             (x * 1.18, 0.23, -0.08 * ln, 1.0), (x * 1.28, 0.22, -0.30 * ln, 0.85),
                             (x * 1.5 + (0.035 if x >= 0 else -0.035), 0.18, -0.42 * ln, 0.15)],
             m if k % 2 == 0 else m_dark, col, hp, width=0.07)
    # tiny hairclip accent (purple, matches the room LED palette)
    BC.tag(C.sphere(f"{P}_HairClip", (0.17, -0.11, 0.37), (0.03, 0.012, 0.012), C.make_clay_mat("Clay_Clip", (0.55, 0.25, 0.9), 0.4, 0.0),
                    hp, col, 1, rot=(0, 0, R(-35))), P)


def main():
    C.clear_scene()
    # MANEH: unchanged look + headset + eye bags
    root_m = BC.build_character("MANEH")
    hp = bpy.data.objects["MANEH_Head"]
    headset("MANEH", bpy.data.collections["CHR_maneh"], hp)
    eyebags("MANEH", bpy.data.collections["CHR_maneh"], hp)
    root_m.location.x = -0.45
    # JULE blonde: copy her spec, drop hijab/cape -> loose blonde hair
    spec = copy.deepcopy(BC.SPECS["JULE"])
    spec["hair_style"] = "long_blonde"   # unknown to BC.build_hair -> no hair/hijab built there; ears are built
    spec["hair"] = BLONDE
    spec.pop("hijab", None)
    spec.pop("cape_drop", None)
    spec["shirt"] = (0.55, 0.42, 0.85)   # lilac hoodie: contrasts with blonde hair and reads at night
    root_j = BC.build_character("JULE", spec)
    hpj = bpy.data.objects["JULE_Head"]
    blonde_hair("JULE", bpy.data.collections["CHR_jule"], hpj)
    headset("JULE", bpy.data.collections["CHR_jule"], hpj, wide=0.07)
    eyebags("JULE", bpy.data.collections["CHR_jule"], hpj, girl=True)
    root_j.location.x = 0.45
    BS.save_blend(BS.ASSETS_DIR / "characters_begadang.blend")


if __name__ == "__main__":
    main()
