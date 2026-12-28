"""Tokoh disket-btk -> assets/CHR_disketbtk.blend. Run: blender -b --factory-startup --python scripts/build_characters.py
CHR_maneh (dari library seri + jaket polisi, fx "jaket"; headset disembunyikan), CHR_Pegawai, CHR_Polisi1/2, CHR_Pelaku (siluet tanpa wajah).
Rig dan API pose sama dengan foto-bertiga/scripts/build_characters.py: BC.apply_pose / set_expression / set_fx."""
import math, pathlib, sys
import bpy
H = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parents[1] / "foto-bertiga/scripts")]
import db_clay as C  # noqa: E402
import build_characters_fb as BC  # noqa: E402
R = math.radians
BC.POSES["borgol"] = {"Spine": (R(9), 0, 0), "Head": (R(16), 0, 0), "Shoulder_L": (R(28), R(8), 0), "Elbow_L": (R(18), R(58), 0), "Shoulder_R": (R(28), R(-8), 0), "Elbow_R": (R(18), R(-58), 0)}
SPEC = {
    "PEGAWAI": dict(col="CHR_Pegawai", skin=(.78, .57, .43), shirt=(.62, .60, .54), pants=(.12, .13, .16), hair=(.10, .06, .035), shoe=(.10, .09, .09), hair_style="neat", detail="collar"),
    "POLISI1": dict(col="CHR_Polisi1", skin=(.70, .50, .37), shirt=(.055, .085, .15), pants=(.04, .05, .08), hair=(.05, .04, .04), shoe=(.03, .03, .03), hair_style="cap", detail="collar", cap=(.04, .06, .11), scale=1.05, long_sleeves=True),
    "POLISI2": dict(col="CHR_Polisi2", skin=(.84, .63, .50), shirt=(.055, .085, .15), pants=(.04, .05, .08), hair=(.16, .09, .05), shoe=(.03, .03, .03), hair_style="cap", detail="collar", cap=(.04, .06, .11), scale=1.0, long_sleeves=True, belly=1.08),
    "PELAKU": dict(col="CHR_Pelaku", skin=(.02,) * 3, shirt=(.02,) * 3, pants=(.02,) * 3, hair=(.02,) * 3, shoe=(.02,) * 3, hair_style="neat", detail="collar", scale=1.06, long_sleeves=True, belly=1.08)}


def jaket(P, col, warna):
    o = lambda n: bpy.data.objects[f"{P}_{n}"]
    m, t, k = C.make_clay_mat("DB_JaketPolisi", warna, .75, 0), C.make_clay_mat("DB_JaketTua", tuple(c * .6 for c in warna), .8, 0), C.make_clay_mat("DB_Kuningan", (.62, .42, .14), .3, 0)
    T = lambda ob: BC.tag(ob, P, fx="jaket")
    T(C.shell_from_ellipsoid(f"{P}_Jaket_Badan", (0, 0, .165), (.212, .160, .255), lambda x, y, z: -.055 < z < .385, .012, m, o("Spine"), col))
    for i in range(22):  # ritsleting mengikuti lengkung dada
        z = -.03 + i * .0165; y = -(.160 * math.sqrt(max(0, 1 - ((z - .165) / .255) ** 2)) + .0125)
        T(C.sphere(f"{P}_Jaket_Rit{i}", (0, y, z), (.0055, .004, .0075), k, o("Spine"), col, 0, segs=8, rings=6))
    T(C.capsule(f"{P}_Jaket_Kelim", (0, 0, -.045), (0, 0, 0), .170, .04, t, o("Spine"), col)).scale = (1.0, .78, 1)
    for s, g in (("L", 1), ("R", -1)):
        T(C.sphere(f"{P}_Jaket_Kerah{s}", (.075 * g, -.100, .355), (.050, .016, .052), t, o("Spine"), col, 1, (R(-28), 0, R(-32 * g))))
        T(C.sphere(f"{P}_Jaket_Bahu{s}", (0, 0, 0), (.080,) * 3, m, o(f"Shoulder_{s}"), col))
        T(C.capsule(f"{P}_Jaket_LenganAtas{s}", (.0126 * g, 0, -.11), (0, 0, 0), .070, .24, m, o(f"Shoulder_{s}"), col))
        T(C.sphere(f"{P}_Jaket_Siku{s}", (0, 0, 0), (.069,) * 3, m, o(f"Elbow_{s}"), col))
        T(C.capsule(f"{P}_Jaket_LenganBawah{s}", (0, 0, -.092), (0, 0, 0), .062, .18, m, o(f"Elbow_{s}"), col))
        T(C.capsule(f"{P}_Jaket_Manset{s}", (0, 0, -.175), (0, 0, 0), .065, .032, t, o(f"Elbow_{s}"), col))
    T(C.sphere(f"{P}_Jaket_Lencana", (-.095, -.150, .255), (.020, .006, .026), k, o("Spine"), col, 1, (0, 0, R(-24))))
    BC.set_fx(P, "jaket", True)


def ambil_maneh():
    with bpy.data.libraries.load(str(H.parents[1] / "Assets/characters/CHR_Seri.blend"), link=False) as (a, b): b.collections = ["CHR_maneh"]
    c = b.collections[0]; bpy.context.scene.collection.children.link(c); bpy.data.objects["MANEH_Root"].location = (0, 0, 0)
    jaket("MANEH", c, (.07, .10, .17)); BC.set_fx("MANEH", "headset", False); return c


def main():
    C.clear_scene(); C.world((.05, .055, .065)); ambil_maneh()
    for i, (P, sp) in enumerate(SPEC.items()):
        BC.build_character(P, sp).location.x = (i + 1) * 3
    c = bpy.data.collections
    ap = C.make_clay_mat("DB_Celemek", (.10, .26, .20), .8, 0); s = bpy.data.objects["PEGAWAI_Spine"]
    BC.tag(C.shell_from_ellipsoid("PEGAWAI_Celemek", (0, 0, .10), (.205, .157, .32), lambda x, y, z: y < -.045 and z < .29, .008, ap, s, c["CHR_Pegawai"]), "PEGAWAI")
    BC.tag(C.rbox("PEGAWAI_Saku", (0, -.163, .06), (.13, .012, .075), C.make_clay_mat("DB_CelemekTua", (.07, .18, .14), .8, 0), c["CHR_Pegawai"], s, .005), "PEGAWAI")
    for P, n in (("POLISI1", "CHR_Polisi1"), ("POLISI2", "CHR_Polisi2")):
        sp = bpy.data.objects[f"{P}_Spine"]; b = SPEC[P].get("belly", 1); k = C.make_clay_mat("DB_Kuningan", (.62, .42, .14), .3, 0); h = C.make_clay_mat("DB_SabukHitam", (.02, .02, .022), .45, 0)
        BC.tag(C.sphere(f"{P}_Lencana", (-.085, -.131 * b, .245), (.022, .008, .028), k, sp, c[n], 1, (0, 0, R(-20))), P)
        BC.tag(C.capsule(f"{P}_Sabuk", (0, 0, .015), (0, 0, 0), .180 * b, .05, h, sp, c[n]), P).scale = (1, .78, 1)
        BC.tag(C.rbox(f"{P}_Gesper", (0, -.143 * b, .015), (.05, .014, .036), k, c[n], sp, .005), P)
    jaket("PELAKU", c["CHR_Pelaku"], (.02,) * 3); BC.apply_pose("PELAKU", "borgol")
    m = C.make_clay_mat("DB_SiluetHitam", (.010, .011, .013), .9, 0, .015)
    for o in list(c["CHR_Pelaku"].objects):
        if "expr" in o or any(k in o.name for k in ("Eye", "Brow", "Mouth", "Blush", "Lencana", "Button", "_Rit")): bpy.data.objects.remove(o)
        elif o.type == "MESH": o.data.materials.clear(); o.data.materials.append(m)
    c["CHR_Pelaku"]["arah_qa"] = (.5, 1, .3)
    C.save_blend(C.ASSETS_DIR / "CHR_disketbtk.blend"); print("@@ CHR", len(bpy.data.objects))


if __name__ == "__main__": main()
