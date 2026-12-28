"""Phase 3 mechanism asset: ASSET_eye_cutaway (S11 push-through pupil; inside-look-out view for the S13->S14 pupil/lamp match).
Run: blender -b -P scripts/build_eye_cutaway.py

Separate SCALED eye set (eyeball radius 1.0 m, ~38x the kid's 0.026 m eye) so the camera can travel through a REAL
opening (the pupil) instead of passing through an opaque mesh. Front of the eye faces -Y, same as KID_Eye.L.
Proportions match CHR_kid: iris radius ~0.52 of eye, pupil ~0.26 (pupil=0.6) and the same dark-brown iris colour,
so the S11 match on the pupil circle (kid scene -> this set) is seamless.

Controls on CTRL_Eye:
  pupil       0..1  pupil size (0 = constricted/day, 1 = dilated/dark). Dusk default 0.6.
  inner_glow  0..1  light inside the eye (retina glow + beam through the pupil). Keep 0 at the match-cut frame.
  outside     0..1  bright disc in front of the eye: seen through the pupil from inside (= future lamp match).
  cornea_on / lens_on 0|1  hide the cornea / lens for the frames where the camera crosses them.
Stylized: the retina fundus (orange-red, vessels, optic disc, macula) is simplified for a 7-year-old audience.
"""
import math
import random
import sys
import pathlib

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402

A = C.ASSETS
deg = math.radians
rng = random.Random(11)

R_EYE = 1.0
R_RETINA = 0.955
IRIS_OUT = 0.54
PUPIL_MIN, PUPIL_MAX = 0.17, 0.31
FOVEA = Vector((0, R_RETINA, 0))
DISC_DIR = Vector((-0.27, 1.0, 0.0)).normalized()     # optic disc ~15 deg nasal (left eye: nose is -X)
DISC = DISC_DIR * R_RETINA


def sphere_part(name, coll, radius, keep, segs=96, rings=64, flip=False):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius)
    # bmesh sphere is Z-up; rotate so its poles lie on Y (front/back of the eye)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(deg(90), 3, "X"))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context="VERTS")
    if flip:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    return o


def two_sided(name, front_nodes, back_color, rough=0.5):
    """Material whose back faces (seen from inside the eye) show a dark pigment colour."""
    m = C.principled(name, (0.8, 0.8, 0.8), rough)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = C.node(nt, "ShaderNodeNewGeometry", loc=(-600, 300))
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.location = (-250, 250)
    mix.inputs["B"].default_value = (*back_color, 1)
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Factor"])
    nt.links.new(front_nodes(nt), mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def sclera_color(nt):
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1200, 300))
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-1000, 300), Scale=7.0, Detail=6.0, Distortion=0.6)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = C.ramp(nt, [(0.0, (0.86, 0.83, 0.79)), (0.62, (0.84, 0.78, 0.74)), (0.7, (0.62, 0.22, 0.18)), (0.72, (0.85, 0.8, 0.76))],
               "SCLERA_Veins", (-800, 300))
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"])
    return r.outputs["Color"]


def iris_color(nt):
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1600, 300))
    sx = C.node(nt, "ShaderNodeSeparateXYZ", loc=(-1400, 300))
    nt.links.new(tc.outputs["Object"], sx.inputs[0])
    ang = nt.nodes.new("ShaderNodeMath"); ang.operation = "ARCTAN2"; ang.location = (-1200, 400)
    nt.links.new(sx.outputs["Z"], ang.inputs[0]); nt.links.new(sx.outputs["X"], ang.inputs[1])
    cmb = C.node(nt, "ShaderNodeCombineXYZ", loc=(-1200, 200))
    nt.links.new(sx.outputs["X"], cmb.inputs["X"]); nt.links.new(sx.outputs["Z"], cmb.inputs["Z"])
    rad = nt.nodes.new("ShaderNodeVectorMath"); rad.operation = "LENGTH"; rad.location = (-1000, 200)
    nt.links.new(cmb.outputs[0], rad.inputs[0])
    ang_s = nt.nodes.new("ShaderNodeMath"); ang_s.operation = "MULTIPLY"; ang_s.inputs[1].default_value = 9.0; ang_s.location = (-1000, 400)
    nt.links.new(ang.outputs[0], ang_s.inputs[0])
    rad_s = nt.nodes.new("ShaderNodeMath"); rad_s.operation = "MULTIPLY"; rad_s.inputs[1].default_value = 2.2; rad_s.location = (-800, 200)
    nt.links.new(rad.outputs[0], rad_s.inputs[0])
    uv = C.node(nt, "ShaderNodeCombineXYZ", loc=(-800, 400))
    nt.links.new(ang_s.outputs[0], uv.inputs["X"]); nt.links.new(rad_s.outputs[0], uv.inputs["Y"])
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-600, 400), Scale=4.0, Detail=8.0, Roughness=0.62, Distortion=0.2)
    nt.links.new(uv.outputs[0], nz.inputs["Vector"])
    col = C.ramp(nt, [(0.25, (0.04, 0.019, 0.009)), (0.5, (0.16, 0.075, 0.032)), (0.75, (0.42, 0.22, 0.09))], "IRIS_Striation", (-400, 400))
    nt.links.new(nz.outputs["Fac"], col.inputs["Fac"])
    limb = nt.nodes.new("ShaderNodeMapRange"); limb.location = (-600, 100)
    limb.inputs["From Min"].default_value = 0.44; limb.inputs["From Max"].default_value = IRIS_OUT
    limb.inputs["To Min"].default_value = 1.0; limb.inputs["To Max"].default_value = 0.12
    nt.links.new(rad.outputs[0], limb.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.location = (-200, 300)
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(col.outputs["Color"], mul.inputs["A"])
    gray = C.node(nt, "ShaderNodeCombineColor", loc=(-400, 100))
    for ch in ("Red", "Green", "Blue"):
        nt.links.new(limb.outputs["Result"], gray.inputs[ch])
    nt.links.new(gray.outputs[0], mul.inputs["B"])
    return mul.outputs["Result"]


def build_iris(coll, ctrl, mat):
    """Flat-ish annulus; shape key 'Dilate' moves the pupil edge (driven by CTRL_Eye['pupil'])."""
    N, RINGS = 128, 14
    verts, faces = [], []
    for j in range(RINGS + 1):
        t = j / RINGS
        r = PUPIL_MIN + (IRIS_OUT - PUPIL_MIN) * t
        y = -0.835 + 0.04 * t          # pupil margin rests further forward, iris root further back
        for i in range(N):
            a = 2 * math.pi * i / N
            verts.append((r * math.cos(a), y, r * math.sin(a)))
    for j in range(RINGS):
        for i in range(N):
            a, b = j * N + i, j * N + (i + 1) % N
            faces.append((a + N, b + N, b, a))   # normals face -Y (front)
    me = bpy.data.meshes.new("EYE_Iris"); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new("EYE_Iris", me); coll.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="Dilate")
    for j in range(RINGS + 1):
        t = j / RINGS
        r_new = PUPIL_MAX + (IRIS_OUT - PUPIL_MAX) * t
        r_old = PUPIL_MIN + (IRIS_OUT - PUPIL_MIN) * t
        for i in range(N):
            v = k.data[j * N + i].co
            s = r_new / r_old
            k.data[j * N + i].co = (v.x * s, v.y, v.z * s)
    C.drive(k, "value", None, ctrl, "pupil")
    C.assign(o, mat)
    return o


def vessel_tree(coll, mat):
    """Branching retinal vessels drawn on the inner wall (gnomonic projection around the fovea)."""
    def to_wall(u, v, inset=0.007):
        return Vector((u, 1.0, v)).normalized() * (R_RETINA - inset)

    du = DISC_DIR.x / DISC_DIR.y
    paths = []

    def grow(p, ang, length, width, depth):
        pts = [(p, width)]
        cur, a = Vector(p), ang
        steps = max(4, int(length / 0.06))
        for s in range(steps):
            a += rng.uniform(-0.18, 0.18)
            cur = cur + Vector((math.cos(a), math.sin(a))) * (length / steps)
            pts.append((cur.copy(), width * (1 - 0.55 * (s + 1) / steps)))
            if depth < 3 and s > 1 and rng.random() < 0.16:
                grow(cur.copy(), a + rng.choice((-1, 1)) * rng.uniform(0.5, 0.9), length * 0.45, width * 0.6, depth + 1)
        paths.append(pts)

    disc = Vector((du, 0.0))
    # temporal arcades curve over and under the macula; nasal ones spread out
    for sign in (1, -1):
        grow(disc + Vector((0.02, 0.03 * sign)), math.radians(62 * sign), 0.32, 0.016, 0)
        grow(disc + Vector((0.02, 0.03 * sign)), math.radians(40 * sign), 0.95, 0.017, 0)
        grow(disc + Vector((-0.02, 0.03 * sign)), math.radians(180 - 45 * sign), 0.8, 0.014, 0)
        grow(disc + Vector((-0.02, 0.0)), math.radians(180 - 12 * sign), 0.6, 0.011, 1)
    cu = bpy.data.curves.new("EYE_RetinaVessels", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = 1.0; cu.bevel_resolution = 2; cu.use_fill_caps = True
    for pts in paths:
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for k, (q, w) in enumerate(pts):
            # bend the temporal arcades around the macula (keeps the fovea clear like a real fundus)
            sp.points[k].co = (*to_wall(q.x, q.y), 1.0)
            sp.points[k].radius = w
    o = bpy.data.objects.new("EYE_RetinaVessels", cu); coll.objects.link(o)
    C.assign(o, mat)
    return o, len(paths)


def main():
    sc = C.reset()
    root_c = C.collection("ASSET_eye_cutaway")
    geo_c = C.collection("EYE_Geometry", root_c)
    lit_c = C.collection("EYE_Lights", root_c)
    anc_c = C.collection("EYE_Anchors", root_c)
    R = C.empty("ASSET_eye_cutaway_Root", root_c, kind="ARROWS", size=1.2)
    R["scale_note"] = "Eyeball radius 1.0 m (~38x KID_Eye.L 0.026 m). Front = -Y."
    ctrl = C.empty("CTRL_Eye", anc_c, loc=(1.8, -1.5, 1.2), parent=R, kind="SPHERE", size=0.15)
    C.prop(ctrl, "pupil", 0.6, "0 = pupil kecil (terang) .. 1 = pupil lebar (gelap). Senja = 0.6", 0.0, 1.0)
    C.prop(ctrl, "inner_glow", 0.0, "Cahaya di dalam mata (retina menyala + berkas dari pupil). 0 saat match-cut", 0.0, 1.0)
    C.prop(ctrl, "outside", 0.0, "Cakram terang di depan mata, terlihat lewat pupil dari dalam (match ke lampu jalan)", 0.0, 1.0)
    C.prop(ctrl, "cornea_on", 1, "0 = sembunyikan kornea saat kamera menembusnya", 0, 1)
    C.prop(ctrl, "lens_on", 1, "0 = sembunyikan lensa saat kamera menembusnya", 0, 1)

    # --- sclera (front opening = limbus, radius ~0.52) ---
    sclera = sphere_part("EYE_Sclera", geo_c, R_EYE, lambda co: co.y > -0.852)
    C.assign(sclera, two_sided("MAT_Eye_Sclera", sclera_color, (0.05, 0.02, 0.016), 0.35))
    # --- retina: inner wall of the back ~3/4 (normals point inward) ---
    retina = sphere_part("EYE_Retina", geo_c, R_RETINA, lambda co: co.y > -0.5, flip=True)
    mr = C.principled("MAT_Eye_Retina", (0.7, 0.2, 0.07), 0.55)
    nt = mr.node_tree; b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1400, 300))
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-1200, 450), Scale=14.0, Detail=5.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = C.ramp(nt, [(0.3, (0.5, 0.11, 0.04)), (0.7, (0.78, 0.26, 0.09))], "RETINA_Mottle", (-1000, 450))
    nt.links.new(nz.outputs["Fac"], base.inputs["Fac"])

    def dist_to(pt, loc):
        d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.location = loc
        d.inputs[1].default_value = tuple(pt)
        nt.links.new(tc.outputs["Object"], d.inputs[0])
        return d

    def band(d, lo, hi, loc):
        m = nt.nodes.new("ShaderNodeMapRange"); m.location = loc; m.interpolation_type = "SMOOTHSTEP"
        m.inputs["From Min"].default_value = lo; m.inputs["From Max"].default_value = hi
        m.inputs["To Min"].default_value = 1.0; m.inputs["To Max"].default_value = 0.0
        nt.links.new(d.outputs["Value"], m.inputs["Value"])
        return m

    mac = band(dist_to(FOVEA, (-1200, 150)), 0.04, 0.3, (-1000, 150))
    disc = band(dist_to(DISC, (-1200, -100)), 0.085, 0.11, (-1000, -100))
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.location = (-750, 350)
    m1.inputs["B"].default_value = (0.3, 0.06, 0.025, 1)                     # macula: darker
    nt.links.new(base.outputs["Color"], m1.inputs["A"]); nt.links.new(mac.outputs["Result"], m1.inputs["Factor"])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.location = (-550, 300)
    m2.inputs["B"].default_value = (0.95, 0.74, 0.44, 1)                     # optic disc: pale yellow
    nt.links.new(m1.outputs["Result"], m2.inputs["A"]); nt.links.new(disc.outputs["Result"], m2.inputs["Factor"])
    # stylized: the pupil reads BLACK at the match-cut (inner_glow 0); the retina "wakes up" as the camera enters
    dim = nt.nodes.new("ShaderNodeMix"); dim.data_type = "RGBA"; dim.blend_type = "MULTIPLY"; dim.location = (-350, 300)
    dim.inputs["Factor"].default_value = 1.0
    nt.links.new(m2.outputs["Result"], dim.inputs["A"])
    C.drive(dim.inputs["B"], "default_value", 0, ctrl, "inner_glow", "0.06 + 0.94*var")
    C.drive(dim.inputs["B"], "default_value", 1, ctrl, "inner_glow", "0.06 + 0.94*var")
    C.drive(dim.inputs["B"], "default_value", 2, ctrl, "inner_glow", "0.06 + 0.94*var")
    nt.links.new(dim.outputs["Result"], b.inputs["Base Color"])
    nt.links.new(m2.outputs["Result"], b.inputs["Emission Color"])
    C.drive(b.inputs["Emission Strength"], "default_value", None, ctrl, "inner_glow", "0.55*var")
    C.assign(retina, mr)
    mv = C.principled("MAT_Eye_Vessel", (0.28, 0.02, 0.015), 0.4, emit=(0.35, 0.03, 0.02))
    vb = mv.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    for i, base in enumerate((0.28, 0.02, 0.015)):
        C.drive(vb, "default_value", i, ctrl, "inner_glow", f"{base}*(0.06 + 0.94*var)")
    C.drive(mv.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, ctrl, "inner_glow", "0.25*var")
    vessels, nves = vessel_tree(geo_c, mv)
    vessels.data.bevel_depth = 1.0
    # ciliary ring: dark band hiding the seam between iris root, sclera and retina
    cil = C.prim("torus", "EYE_CiliaryRing", geo_c, major_radius=0.53, minor_radius=0.045, major_segments=96, minor_segments=16,
                 location=(0, -0.76, 0), rotation=(deg(90), 0, 0))
    C.assign(cil, C.principled("MAT_Eye_Ciliary", (0.04, 0.015, 0.012), 0.6))
    # --- iris + pupil (real hole) ---
    mi = two_sided("MAT_Eye_Iris", iris_color, (0.008, 0.005, 0.004), 0.45)
    iris = build_iris(geo_c, ctrl, mi)
    # --- lens (behind the iris) ---
    lens = C.prim("sphere", "EYE_Lens", geo_c, segments=64, ring_count=32, radius=1.0, location=(0, -0.62, 0))
    lens.scale = (0.42, 0.17, 0.42); C.apply_scale(lens)
    ml = bpy.data.materials.new("MAT_Eye_Lens"); ml.use_nodes = True; ml.surface_render_method = "BLENDED"
    _glass(ml, (1.0, 0.93, 0.78), 0.1)
    C.assign(lens, ml)
    C.drive(lens, "hide_render", None, ctrl, "lens_on", "var < 0.5")
    C.drive(lens, "hide_viewport", None, ctrl, "lens_on", "var < 0.5")
    # --- cornea cap: sphere R 0.711 centred y=-0.369, apex y=-1.08, meets limbus (r 0.52, y -0.854) ---
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=0.711)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(deg(90), 3, "X"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -0.369, 0))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.845], context="VERTS")
    me = bpy.data.meshes.new("EYE_Cornea"); bm.to_mesh(me); bm.free()
    cornea = bpy.data.objects.new("EYE_Cornea", me); geo_c.objects.link(cornea)
    for p in me.polygons:
        p.use_smooth = True
    mc = bpy.data.materials.new("MAT_Eye_Cornea"); mc.use_nodes = True; mc.surface_render_method = "BLENDED"
    _glass(mc, (1, 1, 1), 0.02)
    C.assign(cornea, mc)
    C.drive(cornea, "hide_render", None, ctrl, "cornea_on", "var < 0.5")
    C.drive(cornea, "hide_viewport", None, ctrl, "cornea_on", "var < 0.5")
    for o in (sclera, retina, vessels, cil, iris, lens, cornea):
        C.keep_parent(o, R)

    # --- lights ---
    key_d = bpy.data.lights.new("LIGHT_EyeKey", "AREA"); key_d.energy = 220; key_d.shape = "DISK"; key_d.size = 1.6; key_d.color = (1.0, 0.82, 0.62)
    key = bpy.data.objects.new("LIGHT_EyeKey", key_d); lit_c.objects.link(key)
    key.location = (2.2, -3.2, 2.4); key.rotation_euler = (deg(60), 0, deg(35)); C.keep_parent(key, R)
    beam_d = bpy.data.lights.new("LIGHT_PupilBeam", "SPOT"); beam_d.spot_size = deg(55); beam_d.spot_blend = 0.6
    beam_d.color = (1.0, 0.8, 0.55)
    beam = bpy.data.objects.new("LIGHT_PupilBeam", beam_d); lit_c.objects.link(beam)
    beam.location = (0, -0.7, 0); beam.rotation_euler = (deg(-90), 0, 0); C.keep_parent(beam, R)
    C.drive(beam_d, "energy", None, ctrl, "inner_glow", "90*var")
    fill_d = bpy.data.lights.new("LIGHT_EyeInnerFill", "POINT"); fill_d.color = (1.0, 0.55, 0.35); fill_d.shadow_soft_size = 0.3
    fill = bpy.data.objects.new("LIGHT_EyeInnerFill", fill_d); lit_c.objects.link(fill)
    fill.location = (0, 0.1, 0); C.keep_parent(fill, R)
    C.drive(fill_d, "energy", None, ctrl, "inner_glow", "12*var")
    # outside glow disc (seen through the pupil from inside; future match to the street lamp)
    disc_o = C.prim("circle", "EYE_OutsideGlow", geo_c, vertices=64, radius=3.0, fill_type="NGON",
                    location=(0, -7.0, 0), rotation=(deg(90), 0, 0))
    mo = C.principled("MAT_Eye_OutsideGlow", (0, 0, 0), 1.0, emit=(1.0, 0.72, 0.4))
    C.drive(mo.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, ctrl, "outside", "8*var")
    C.assign(disc_o, mo); C.keep_parent(disc_o, R)
    disc_o.visible_shadow = False

    # world: dark dusk
    w = bpy.data.worlds.new("WORLD_Eye"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.009, 0.012, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

    # anchors
    for n, p in {"ANCHOR_EyeCenter": (0, 0, 0), "ANCHOR_CorneaApex": (0, -1.08, 0), "ANCHOR_PupilCenter": (0, -0.835, 0),
                 "ANCHOR_Fovea": tuple(FOVEA), "ANCHOR_OpticDisc": tuple(DISC),
                 "ANCHOR_CamApproach": (0, -3.0, 0), "ANCHOR_CamPupilFill": (0, -1.32, 0),
                 "ANCHOR_CamInside": (0, 0.05, 0.02), "ANCHOR_CamLookOut": (0, 0.55, 0)}.items():
        C.empty(n, anc_c, loc=p, parent=R, size=0.08)

    sc.eevee.taa_render_samples = 32
    print("EYE vessels", nves)
    C.stats(root_c)
    C.save(A / "ASSET_eye_cutaway.blend")


def _glass(m, tint, rough):
    """Clear surface: Fresnel-weighted gloss over transparency (Eevee-friendly, no refraction cost)."""
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = rough
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.38
    mx = nt.nodes.new("ShaderNodeMixShader")
    boost = nt.nodes.new("ShaderNodeMath"); boost.operation = "MULTIPLY_ADD"
    boost.inputs[1].default_value = 2.5; boost.inputs[2].default_value = 0.04; boost.use_clamp = True
    nt.links.new(fr.outputs[0], boost.inputs[0]); nt.links.new(boost.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = False


main()
