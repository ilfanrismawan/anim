"""Tokoh tukang-ledeng -> assets/CHR_tukangledeng.blend. blender -b --factory-startup -P scripts/build_characters.py
maneh (pustaka seri; fx: topi, jambul, topi_tangan, sarung), ATASAN, PENGHUNI1-3 (fx handuk), POLISI1/2 (dari disket-btk, tanpa lencana),
PELAKU (tanpa fitur muka, bukan potret orang aslinya). API: BC.apply_pose / set_expression / set_fx, topi(), raih() = IK tangan."""
import math, pathlib, sys
import bpy
from mathutils import Vector, Quaternion
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C, build_characters_fb as BC  # noqa: E402,E401
R = math.radians; A = pathlib.Path(__file__).resolve().parents[2]
SQ = {"Pelvis_z": .30, "Leg_L": (R(-115), 0, R(12)), "Knee_L": (R(130), 0, 0), "Leg_R": (R(-115), 0, R(-12)), "Knee_R": (R(130), 0, 0)}
BC.POSES.update({
    "cangkir": {"Shoulder_R": (R(-22), 0, R(-6)), "Elbow_R": (R(-68), 0, 0), "Shoulder_L": (0, R(-6), 0)},
    "jongkok": dict(SQ, Spine=(R(20), 0, 0), Head=(R(8), 0, 0), Shoulder_L=(R(-50), 0, 0), Elbow_L=(R(-25), 0, 0), Shoulder_R=(R(-50), 0, 0), Elbow_R=(R(-25), 0, 0)),
    "bahu": {"Head": (0, R(9), 0), "Shoulder_L": (R(-18), R(-24), 0), "Elbow_L": (R(-88), 0, R(42)), "Shoulder_R": (R(-18), R(24), 0), "Elbow_R": (R(-88), 0, R(-42))},
    "antre": {"Spine": (R(3), 0, 0), "Shoulder_L": (R(-28), 0, R(-10)), "Elbow_L": (R(-82), 0, R(-62)), "Shoulder_R": (R(-28), 0, R(10)), "Elbow_R": (R(-82), 0, R(62))},
    "catat": {"Head": (R(8), 0, 0), "Shoulder_L": (R(-34), 0, 0), "Elbow_L": (R(-62), 0, R(-24)), "Shoulder_R": (R(-34), 0, 0), "Elbow_R": (R(-70), 0, R(26))},
    "topi_dada": {"Spine": (R(5), 0, 0), "Head": (R(18), 0, 0), "Shoulder_R": (R(-30), 0, R(8)), "Elbow_R": (R(-92), 0, R(58)), "Shoulder_L": (R(-6), 0, 0)}})
ph = lambda skin, shirt, pants, hair, shoe, **k: dict(skin=skin, shirt=shirt, pants=pants, hair=hair, shoe=shoe, **k)
SPEC = {   # tanpa warna hijau
    "ATASAN": ph((.72, .50, .38), (.50, .46, .38), (.05, .075, .13), (.30, .28, .27), (.06, .045, .04), col="CHR_Atasan", hair_style="cap", cap=(.13, .10, .085), detail="collar", scale=1.08, belly=1.22, long_sleeves=True),
    "PENGHUNI1": ph((.80, .60, .47), (.40, .15, .13), (.20, .19, .24), (.28, .13, .055), (.32, .20, .14), col="CHR_Penghuni1", hair_style="quiff", detail="stripe", long_sleeves=True),
    "PENGHUNI2": ph((.46, .29, .20), (.62, .40, .12), (.62, .40, .12), (.03, .025, .025), (.45, .20, .22), col="CHR_Penghuni2", hair_style="bun", detail="gamis", scale=.97, long_sleeves=True),
    "PENGHUNI3": ph((.83, .63, .52), (.24, .33, .50), (.24, .33, .50), (.55, .53, .50), (.22, .13, .09), col="CHR_Penghuni3", hair_style="neat", detail="collar", belly=1.1, long_sleeves=True),
    "PELAKU": ph((.017, .019, .024), (.026, .030, .038), (.014, .016, .020), (.010, .011, .014), (.010, .011, .014), col="CHR_Pelaku", hair_style="neat", detail="polos", scale=1.06, long_sleeves=True)}
O = lambda P, n: bpy.data.objects[f"{P}_{n}"]


def topi(on=True, tangan=False):
    """Topi maneh dipakai (on) / dilepas; tangan=True menaruh topi di tangan kanan (S23)."""
    BC.set_fx("MANEH", "topi", on); BC.set_fx("MANEH", "jambul", not on); BC.set_fx("MANEH", "topi_tangan", tangan and not on)


def raih(P, sisi, target, putar=0, frame=None):
    """IK dua ruas: tangan P sisi 'L'/'R' menyentuh target (koordinat dunia). putar = derajat arah siku. Mengembalikan sisa jarak (m)."""
    bpy.context.view_layer.update(); sh, el, sp = O(P, f"Shoulder_{sisi}"), O(P, f"Elbow_{sisi}"), O(P, "Spine"); t = sp.matrix_world.inverted() @ Vector(target) - sh.location; l1, l2 = .22, .225
    d = max(.06, min(t.length, (l1 + l2) * .995)); b = math.pi - math.acos(max(-1, min(1, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)))); h = Vector((el.location.x, 0, -l1)) + Quaternion((1, 0, 0), -b) @ Vector((0, 0, -l2))
    q = Quaternion(t.normalized(), R(putar)) @ h.rotation_difference(t); sh.rotation_euler, el.rotation_euler = q.to_euler(), (-b, 0, 0)
    if frame is not None: sh.keyframe_insert("rotation_euler", frame=frame); el.keyframe_insert("rotation_euler", frame=frame)
    return max(0, t.length - l1 - l2)


def ambil(f, *n):
    with bpy.data.libraries.load(str(A / f), link=False) as (a, b): b.collections = list(n)
    for c in b.collections: bpy.context.scene.collection.children.link(c)
    return b.collections


def bikin_topi(P, par, col, m, m2, fx):
    T = lambda o: BC.tag(o, P, fx=fx); hr = (.21 * 1.13, .19 * 1.15, .22 * 1.12)
    T(C.shell_from_ellipsoid(f"{P}_{fx}_Kubah", (0, .004, -.09), hr, lambda x, y, z: z > .012, .012, m, par, col)); T(C.torus(f"{P}_{fx}_Pita", (0, .004, .016), (0, 0, 0), .226, .009, m2, par, col)).scale = (1, .92, 1)
    b = T(C.cylinder(f"{P}_{fx}_Lidah", (0, -.235, .010), (R(-14), 0, 0), .135, .016, m2, par, col, .005)); b.scale = (1, .72, 1); T(C.sphere(f"{P}_{fx}_Kancing", (0, .004, .158), (.019, .019, .011), m2, par, col, 1))


def dandani_maneh(mc):
    P = "MANEH"; O(P, "Root").location = (0, 0, 0); jean = O(P, "Hips").data.materials[0]; T = lambda o, fx=None: BC.tag(o, P, fx=fx); s, hd = O(P, "Spine"), O(P, "Head")
    for f in ("headset", "eyebag1", "eyebag2", "eyebag3", "sweat"): BC.set_fx(P, f, False)
    bpy.data.objects.remove(O(P, "Pocket")); kn = C.make_clay_mat("TL_Kancing", (.62, .42, .14), .3, 0); sb = C.make_clay_mat("TL_SepatuBot", (.035, .030, .028), .45, 0); jt = C.make_clay_mat("TL_JeanTua", (.075, .12, .22), .8, 0)
    T(C.shell_from_ellipsoid(f"{P}_Kodok_Dada", (0, 0, .165), (.201, .151, .245), lambda x, y, z: y < -.03 and z < .30 and abs(x) < .135, .010, jean, s, mc)); T(C.shell_from_ellipsoid(f"{P}_Kodok_Pinggang", (0, 0, .165), (.201, .151, .245), lambda x, y, z: z < .085, .009, jean, s, mc)); T(C.rbox(f"{P}_Kodok_Saku", (0, -.163, .185), (.105, .012, .075), jt, mc, s, .005))
    for q in (-1, 1):
        L = [(q * .100, -.135, .285), (q * .105, -.108, .355), (q * .108, -.05, .398), (q * .100, .03, .400), (q * .08, .105, .345), (q * .05, .150, .24)]
        for i in range(5):
            a, b = Vector(L[i]), Vector(L[i + 1]); o = T(C.capsule(f"{P}_Kodok_Tali{q}{i}", (a + b) / 2, (b - a).to_track_quat("Z", "Y").to_euler(), .020, (b - a).length + .024, jean, s, mc)); o.scale.x = 1.0
        T(C.sphere(f"{P}_Kodok_Kancing{q}", (q * .100, -.156, .285), (.016, .008, .016), kn, s, mc, 1))
    for x in "LR":
        O(P, f"Shoe_{x}").data.materials[0] = sb; T(C.capsule(f"{P}_Bot_{x}", (0, 0, -.265), (0, 0, 0), .080, .115, sb, O(P, f"Knee_{x}"), mc)); g = C.make_clay_mat("TL_SarungKaret", (.66, .20, .035), .42, .04)
        e = O(P, f"Elbow_{x}"); T(C.sphere(f"{P}_Sarung_{x}", (0, 0, -.225), (.064, .058, .068), g, e, mc), "sarung"); T(C.sphere(f"{P}_SarungJempol_{x}", (0, -.047, -.205), (.027, .027, .035), g, e, mc, 1), "sarung"); T(C.capsule(f"{P}_SarungManset_{x}", (0, 0, -.150), (0, 0, 0), .060, .065, g, e, mc), "sarung")
    m, m2 = C.make_clay_mat("TL_Topi", (.075, .12, .22), .8, 0), C.make_clay_mat("TL_TopiTua", (.045, .07, .13), .8, 0); p = C.empty(f"{P}_Topi_Pivot", (0, 0, .315), hd, mc, .06); bikin_topi(P, p, mc, m, m2, "topi")
    for n in ("Quiff", "Quiff2"): O(P, n)["fx"] = "jambul"
    t = C.empty(f"{P}_TopiTangan_Pivot", (0, -.02, -.30), O(P, "Elbow_R"), mc, .05); t.rotation_euler = (R(90), 0, 0); bikin_topi(P, t, mc, m, m2, "topi_tangan"); topi(True)


def main():
    C.clear_scene(); C.world((.05, .055, .065)); dandani_maneh(ambil("Assets/characters/CHR_Seri.blend", "CHR_maneh")[0]); ambil("disket-btk/assets/CHR_disketbtk.blend", "CHR_Polisi1", "CHR_Polisi2"); cl = bpy.data.collections
    for i, P in enumerate(("POLISI1", "POLISI2")): bpy.data.objects.remove(O(P, "Lencana")); O(P, "Root").location = ((i + 1) * 3, 0, 0); BC.apply_pose(P, "idle")
    for i, (P, s) in enumerate(SPEC.items()): BC.build_character(P, s).location.x = (i + 3) * 3
    cream, st = C.make_clay_mat("TL_Handuk", (.74, .70, .62), .95, 0, .09), C.make_clay_mat("TL_HandukGaris", (.50, .14, .11), .95, 0)
    for P in ("PENGHUNI1", "PENGHUNI2", "PENGHUNI3"):   # handuk disampirkan di pundak kiri
        c, s, b = cl[SPEC[P]["col"]], O(P, "Spine"), SPEC[P].get("belly", 1); x = .135 * (1 + (b - 1) * .5); vs = []
        pt = [(-.185, .10), (-.178, .18), (-.165, .26), (-.140, .33), (-.095, .392), (-.03, .425), (.04, .422), (.10, .388), (.145, .32), (.165, .24), (.172, .16)]
        for y, z in pt: vs += [(x - .062, y * (1 + (b - 1) * .8), z), (x, y * (1 + (b - 1) * .8), z + .006), (x + .062, y * (1 + (b - 1) * .8), z - .004)]
        o = C.mesh(f"{P}_Handuk", vs, [f for i in range(10) for f in ((3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4))], cream, c, s, smooth=True); q = o.modifiers.new("S", "SOLIDIFY"); q.thickness = .024; q.offset = 0; C.add_subsurf(o, 2); BC.tag(o, P, fx="handuk")
        y0 = -.183 * (1 + (b - 1) * .8); BC.tag(C.rbox(f"{P}_HandukGaris", (x, y0 - .001, .135), (.128, .030, .020), st, c, s, .008), P, fx="handuk")
    hr = bpy.data.materials["Clay_Hair_ATASAN"]
    for g in (-1, 1): BC.tag(C.sphere(f"ATASAN_Kumis{g}", (.034 * g, BC.head_surface_y(.03, .158, .006), .156), (.040, .015, .016), hr, O("ATASAN", "Head"), cl["CHR_Atasan"], 1, (0, R(15 * g), 0)), "ATASAN")
    c = cl["CHR_Pelaku"]
    for o in list(c.objects):
        if "expr" in o or any(k in o.name for k in ("Eye", "Brow", "Mouth", "Blush", "Teeth", "Tongue", "Pupil", "Sweat")): bpy.data.objects.remove(o)
    kr = C.make_clay_mat("TL_KerahPelaku", (.020, .023, .030), .8, 0)
    for o in c.objects:
        if o.type == "MESH" and "Collar" in o.name: o.data.materials[0] = kr
    a = C.empty("ANCHOR_Cangkir", (0, .050, -.290), O("PELAKU", "Elbow_R"), c, .04); a.rotation_euler.x = R(90)
    for P in ("MANEH", "ATASAN", "PENGHUNI1", "PENGHUNI2", "PENGHUNI3"): BC.set_expression(P, "neutral"); BC.set_fx(P, "handuk", True)
    BC.set_fx("MANEH", "sarung", True)
    C.save_blend(C.ASSETS_DIR / "CHR_tukangledeng.blend"); print("@@ CHR", [k.name for k in bpy.context.scene.collection.children], len(bpy.data.objects))


if __name__ == "__main__": main()
