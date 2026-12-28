"""Tokoh dukun-as -> assets/CHR_dukunas.blend. blender -b --factory-startup -P scripts/build_characters.py
maneh (penarik becak; fx: handuk, caping), PENUMPANG (tanpa wajah), DUKUN (siluet tanpa wajah, bukan potret orang asli),
POLISI1/2, WARGA1-3, HAKIM. API pose: BC.apply_pose / set_expression / set_fx; pose tambahan: kayuh, borgol, lapor, sila, bisik."""
import math, pathlib, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import db_clay as C, build_characters_fb as BC  # noqa: E402,E401
R = math.radians
BC.POSES.update({
    "kayuh": {"Pelvis_z": .92, "Spine": (R(8), 0, 0), "Shoulder_L": (R(-62), 0, R(4)), "Elbow_L": (R(-6), 0, 0), "Shoulder_R": (R(-62), 0, R(-4)), "Elbow_R": (R(-6), 0, 0), "Leg_L": (R(-72), 0, 0), "Knee_L": (R(72), 0, 0), "Leg_R": (R(-38), 0, 0), "Knee_R": (R(28), 0, 0)},
    "borgol": {"Spine": (R(9), 0, 0), "Head": (R(16), 0, 0), "Shoulder_L": (R(28), R(8), 0), "Elbow_L": (R(18), R(58), 0), "Shoulder_R": (R(28), R(-8), 0), "Elbow_R": (R(18), R(-58), 0)},
    "lapor": {"Spine": (R(6), 0, 0), "Shoulder_R": (R(-78), 0, R(-6)), "Elbow_R": (R(-8), 0, 0), "Shoulder_L": (R(-12), 0, 0), "Elbow_L": (R(-30), 0, 0)},
    "sila": {"Pelvis_z": .17, "Spine": (R(5), 0, 0), "Leg_L": (R(-88), 0, R(55)), "Knee_L": (0, R(115), 0), "Leg_R": (R(-88), 0, R(-55)), "Knee_R": (0, R(-115), 0), "Shoulder_L": (R(-34), 0, R(8)), "Elbow_L": (R(-38), 0, 0), "Shoulder_R": (R(-34), 0, R(-8)), "Elbow_R": (R(-38), 0, 0)},
    "bisik": {"Spine": (R(6), 0, 0), "Head": (R(6), 0, R(-14)), "Shoulder_R": (R(-62), 0, R(22)), "Elbow_R": (R(-98), 0, R(16))}})
c97 = dict(shirt=(.42, .30, .16), pants=(.115, .070, .038), shoe=(.03, .025, .02), hair=(.04, .035, .035), hair_style="cap", detail="collar", cap=(.125, .075, .040), long_sleeves=True)
SPEC = {
    "PENUMPANG": dict(col="CHR_Penumpang", skin=(.74, .53, .39), shirt=(.62, .56, .46), pants=(.16, .13, .15), hair=(.035, .028, .028), shoe=(.30, .17, .10), hair_style="neat", detail="polos", long_sleeves=True),
    "DUKUN": dict(col="CHR_Dukun", skin=(.03,) * 3, shirt=(.03,) * 3, pants=(.02,) * 3, hair=(.02,) * 3, shoe=(.02,) * 3, hair_style="neat", detail="collar", scale=1.05, long_sleeves=True, belly=1.06),
    "POLISI1": dict(c97, col="CHR_Polisi1", skin=(.66, .46, .33), scale=1.05), "POLISI2": dict(c97, col="CHR_Polisi2", skin=(.78, .57, .43), belly=1.1),
    "WARGA1": dict(col="CHR_Warga1", skin=(.68, .48, .35), shirt=(.16, .28, .36), pants=(.20, .16, .12), hair=(.05, .04, .04), shoe=(.16, .11, .08), hair_style="neat", detail="pocket"),
    "WARGA2": dict(col="CHR_Warga2", skin=(.80, .59, .45), shirt=(.46, .20, .22), pants=(.3, .2, .2), hair=(.04, .035, .035), shoe=(.25, .14, .09), hair_style="bun", detail="gamis", long_sleeves=True, scale=.98),
    "WARGA3": dict(col="CHR_Warga3", skin=(.70, .50, .38), shirt=(.56, .54, .44), pants=(.14, .15, .17), hair=(.55, .54, .52), shoe=(.12, .09, .07), hair_style="neat", detail="collar", belly=1.12),
    "HAKIM": dict(col="CHR_Hakim", skin=(.74, .54, .41), shirt=(.025, .024, .027), pants=(.02,) * 3, hair=(.30, .29, .28), shoe=(.02,) * 3, hair_style="neat", detail="gamis", long_sleeves=True, scale=1.05, belly=1.08)}
O = lambda P, n: bpy.data.objects[f"{P}_{n}"]


def main():
    C.clear_scene(); C.world((.05, .055, .065)); c = bpy.data.collections
    with bpy.data.libraries.load(str(pathlib.Path(__file__).resolve().parents[2] / "Assets/characters/CHR_Seri.blend"), link=False) as (a, b): b.collections = ["CHR_maneh"]
    mc = b.collections[0]; bpy.context.scene.collection.children.link(mc); O("MANEH", "Root").location = (0, 0, 0)
    for f in ("headset", "eyebag1", "eyebag2", "eyebag3", "sweat"): BC.set_fx("MANEH", f, False)
    sandal = C.make_clay_mat("DA_Sandal", (.20, .11, .07), .7, 0)
    for s in "LR": O("MANEH", f"Shoe_{s}").data.materials[0] = sandal
    T = lambda ob, fx: BC.tag(ob, "MANEH", fx=fx); hd = C.make_clay_mat("DA_Handuk", (.72, .70, .62), .95, 0, .09); g = C.make_clay_mat("DA_HandukGaris", (.10, .26, .42), .95, 0)
    sp = O("MANEH", "Spine"); t = T(C.torus("MANEH_Handuk_Leher", (0, .005, .405), (R(10), 0, 0), .118, .038, hd, sp, mc), "handuk"); t.scale = (1.05, .95, 1)
    for s in (-1, 1):
        T(C.rbox(f"MANEH_Handuk_Ujung{s}", (s * .092, -.124, .235), (.080, .030, .27), hd, mc, sp, .013, (0, 0, R(s * 24))), "handuk")
        T(C.rbox(f"MANEH_Handuk_Garis{s}", (s * .092, -.125, .140), (.083, .034, .026), g, mc, sp, .010, (0, 0, R(s * 24))), "handuk")
    h = O("MANEH", "Head"); an = C.make_surface_mat("DA_Caping", (.60, .43, .20), .85, "fabric", scale=.5); tua = C.make_clay_mat("DA_CapingTua", (.34, .21, .09), .85, 0)
    T(C.lathe("MANEH_Caping", [(.012, .56), (.10, .505), (.21, .425), (.335, .335), (.345, .328)], an, h, mc, 48, thickness=.012, subsurf=1), "caping")
    for r, z in ((.337, .334), (.215, .424), (.105, .505)): T(C.torus(f"MANEH_Caping_Ring{r}", (0, 0, z), (0, 0, 0), r, .008, tua, h, mc), "caping")
    for o in mc.objects:   # naik sedikit supaya jambul tidak menembus
        if o.get("fx") == "caping": o.location.z += .065
    BC.set_fx("MANEH", "handuk", True)
    for i, (P, s) in enumerate(SPEC.items()): BC.build_character(P, s).location.x = (i + 1) * 3
    # penumpang: rambut panjang + selendang (setup) yang nanti ditemukan di kotak (payoff)
    k = c["CHR_Penumpang"]; hr = bpy.data.materials["Clay_Hair_PENUMPANG"]; P = "PENUMPANG"
    BC.tag(C.sphere(f"{P}_RambutPanjang", (0, .125, .08), (.165, .085, .27), hr, O(P, "Head"), k), P)
    sl = C.make_image_mat("DA_Selendang", C.TEX_DIR / "ui/selendang.png"); sl.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .85; em = C.make_clay_mat("DA_SelendangGaris", (.80, .52, .17), .85, 0)
    BC.tag(C.lathe(f"{P}_Selendang", [(.105, .455), (.18, .43), (.262, .385), (.298, .31), (.300, .235)], sl, O(P, "Spine"), k, 48, .74, .016, 2), P)
    me = O(P, "Selendang").data; uv = me.uv_layers.new(name="UV")   # motif sama dengan selendang di peti bukti
    for f in me.polygons:
        u = [math.atan2(me.vertices[me.loops[i].vertex_index].co.y, me.vertices[me.loops[i].vertex_index].co.x) / math.tau for i in f.loop_indices]
        for i, q in zip(f.loop_indices, u): uv.data[i].uv = ((q + (1 if max(u) - q > .5 else 0)) * 5, me.vertices[me.loops[i].vertex_index].co.z * 3.3)
    for r, z in ((.302, .25),): BC.tag(C.torus(f"{P}_Selendang_Garis{z}", (0, 0, z), (0, 0, 0), r, .009, em, O(P, "Spine"), k), P).scale = (1, .75, 1)
    buang = ("Eye", "Brow", "Mouth", "Blush", "Teeth", "Tongue", "Pupil", "Sweat")
    for P, n in (("PENUMPANG", "CHR_Penumpang"), ("DUKUN", "CHR_Dukun")):
        for o in list(c[n].objects):
            if "expr" in o or any(q in o.name for q in buang) or "Nose" in o.name or (P == "PENUMPANG" and "Parting" in o.name): bpy.data.objects.remove(o)
    kulit, baju, bawah = C.make_clay_mat("DA_SiluetKulit", (.014, .012, .012), .85, 0, .02), C.make_clay_mat("DA_SiluetBaju", (.013, .014, .017), .9, 0, .02), C.make_clay_mat("DA_SiluetCelana", (.008, .008, .010), .9, 0, .02)
    for o in c["CHR_Dukun"].objects:
        if o.type != "MESH": continue
        w = kulit if any(q in o.name for q in ("HeadMesh", "Neck", "Ear", "Nose", "Hand", "Thumb")) else bawah if any(q in o.name for q in ("Hair", "Sideburn", "Parting", "Hips", "Thigh", "Knee", "Shin", "Shoe", "Sole", "Collar", "Button")) else baju
        o.data.materials.clear(); o.data.materials.append(w)
    kn, sb = C.make_clay_mat("DA_Kuningan", (.62, .42, .14), .3, 0), C.make_clay_mat("DA_Sabuk", (.02, .018, .016), .45, 0)
    for P, n in (("POLISI1", "CHR_Polisi1"), ("POLISI2", "CHR_Polisi2")):
        s, b = O(P, "Spine"), SPEC[P].get("belly", 1)
        BC.tag(C.sphere(f"{P}_Lencana", (-.085, -.131 * b, .245), (.020, .008, .024), kn, s, c[n], 1, (0, 0, R(-20))), P)
        BC.tag(C.capsule(f"{P}_Sabuk", (0, 0, .015), (0, 0, 0), .180 * b, .05, sb, s, c[n]), P).scale = (1, .78, 1); BC.tag(C.rbox(f"{P}_Gesper", (0, -.143 * b, .015), (.05, .014, .036), kn, c[n], s, .005), P)
    s = O("HAKIM", "Spine"); pt = bpy.data.materials["Clay_TrimWhite"]; mr = C.make_clay_mat("DA_JubahMerah", (.36, .03, .03), .8, 0)
    bpy.data.objects.remove(O("HAKIM", "Brooch")); BC.tag(C.rbox("HAKIM_Bef", (0, -.142, .285), (.085, .022, .17), pt, c["CHR_Hakim"], s, .01, (R(-9), 0, 0)), "HAKIM")
    for q in (-1, 1): BC.tag(C.rbox(f"HAKIM_Merah{q}", (q * .085, -.134, .19), (.045, .024, .27), mr, c["CHR_Hakim"], s, .01, (0, 0, R(q * 24))), "HAKIM")
    c["CHR_Penumpang"]["arah_qa"] = (.6, 1, .35); C.save_blend(C.ASSETS_DIR / "CHR_dukunas.blend"); print("@@ CHR", len(bpy.data.objects))


if __name__ == "__main__": main()
