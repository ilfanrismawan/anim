"""Polish + detail pass: opens assets/<name>.blend, adds detail/materials, saves assets/<name>_v2.blend.

blender -b assets/<name>.blend --python scripts/polish_v2.py -- <name>
Rules: original file untouched; every existing object, collection, root, anchor, control (name + range) and driver kept;
driver paths on Principled sockets switched from index to socket name (Blender-version safe). New detail objects only
add; existing geometry is replaced only where a finding says so (hands, clearing dirt), keeping object names/parents.
No text, no logos, no new factual claims.
"""
import math, random, re, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector, Euler
sys.path.insert(0, str(Path(__file__).resolve().parent))
import asset_lib as L
from asset_lib import box, cylinder, empty, material, glow, bsdf, flat_shade, ico, cone, uv_sphere, rounded_slab, prism, torus, tube, drive, drive_curve, arc_band

NAME = sys.argv[sys.argv.index("--") + 1]
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OB = bpy.data.objects
R = random.Random(7)
ORIGINAL_OBJECTS = {o.name for o in bpy.data.objects}


# ------------------------------------------------------------------ shared helpers
def fix_driver_paths():
    n = 0
    trees = [m.node_tree for m in bpy.data.materials if m.node_tree] + [w.node_tree for w in bpy.data.worlds if w.node_tree]
    for nt in trees:
        ad = nt.animation_data
        if not ad:
            continue
        for fc in ad.drivers:
            m = re.match(r'nodes\["(.+?)"\]\.inputs\[(\d+)\]\.default_value', fc.data_path)
            if not m:
                continue
            node = nt.nodes.get(m.group(1))
            if node is not None and node.type == "BSDF_PRINCIPLED":
                fc.data_path = f'nodes["{m.group(1)}"].inputs["{node.inputs[int(m.group(2))].name}"].default_value'
                n += 1
    print("DRIVER_PATHS_FIXED", n)


def coll(name):
    return bpy.data.collections[name]


def nodes_of(mat):
    return mat.node_tree.nodes, mat.node_tree.links


def add_noise_bump(mat, scale=40.0, strength=0.25, color_var=0.0, coords="Object", detail=4.0):
    """Adds procedural bump (and optional value variation of Base Color) to a Principled material."""
    nd, lk = nodes_of(mat)
    b = bsdf(mat)
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    lk.new(tc.outputs[coords], nz.inputs["Vector"])
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    lk.new(nz.outputs["Fac"], bp.inputs["Height"]); lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    if color_var and not b.inputs["Base Color"].is_linked:
        base = tuple(b.inputs["Base Color"].default_value)
        mr = nd.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - color_var, 1 + color_var
        lk.new(nz.outputs["Fac"], mr.inputs["Value"])
        mul = nd.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
        mul.inputs[6].default_value = base
        cmb = nd.new("ShaderNodeCombineColor"); [lk.new(mr.outputs[0], cmb.inputs[i]) for i in range(3)]
        lk.new(cmb.outputs[0], mul.inputs[7]); lk.new(mul.outputs[2], b.inputs["Base Color"])
    return nz


def merged_mesh(name, parts):
    """parts: list of (kind, args) built as temp objects in a scratch collection, joined into one mesh datablock."""
    scratch = bpy.data.collections.new("_scratch"); bpy.context.scene.collection.children.link(scratch)
    objs = [fn(*args, scratch) for fn, args in parts]
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy(); me.transform(o.matrix_basis); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for o in objs:
        bpy.data.meshes.remove(o.data)
    bpy.data.collections.remove(scratch)
    for p in me.polygons:
        p.use_smooth = False
    return me


def _box(size, loc, c, rot=(0, 0, 0)):
    o = box("_t", size, loc, c, None, bevel=0.0); o.rotation_euler = rot; return o


def _caps(a, b, r, c):
    a, b = Vector(a), Vector(b); d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r, radius2=r, depth=max(d.length, 1e-4))
    for end in (-d.length / 2, d.length / 2):
        s = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        bmesh.ops.translate(bm, vec=(0, 0, end), verts=s["verts"])
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized() if d.length else Vector((0, 0, 1))).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((a + b) / 2) @ rot, verts=bm.verts)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    return L.finish("_t", bm, c, None)


def raycast_down(target, x, y, top=200.0):
    inv = target.matrix_world.inverted()
    o = inv @ Vector((x, y, top)); d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
    ok, loc, nrm, _ = target.ray_cast(o, d)
    if not ok:
        return None, None
    n = (target.matrix_world.to_3x3() @ nrm).normalized()
    if n.z < 0:  # open terrain grid: face winding may point down; scatter logic wants the up-facing normal
        n = -n
    return target.matrix_world @ loc, n


def clean_new_geometry():
    """Remove zero-area faces from objects added by this pass only (original geometry untouched)."""
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name in ORIGINAL_OBJECTS or o.data.users > 1:
            continue
        bm = bmesh.new(); bm.from_mesh(o.data)
        bad = [f for f in bm.faces if f.calc_area() < 1e-9]
        if bad:
            n += len(bad); bmesh.ops.delete(bm, geom=bad, context="FACES"); bm.to_mesh(o.data)
        bm.free()
    print("ZERO_AREA_REMOVED", n)


def save():
    clean_new_geometry()
    fix_driver_paths()
    bpy.context.view_layer.update()
    L.save(ASSETS / f"{NAME}_v2.blend")


# ------------------------------------------------------------------ env_mountain
def haze_group():
    g = bpy.data.node_groups.get("ENV_Haze")
    if g:
        return g
    g = bpy.data.node_groups.new("ENV_Haze", "ShaderNodeTree")
    g.interface.new_socket("Color", in_out="INPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("HazeColor", in_out="INPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Emission", in_out="OUTPUT", socket_type="NodeSocketColor")
    n, l = g.nodes, g.links
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    cam = n.new("ShaderNodeCameraData")
    mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 35.0, 420.0
    mr.inputs["To Max"].default_value = 0.85
    l.new(cam.outputs["View Distance"], mr.inputs["Value"])
    inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; l.new(mr.outputs[0], inv.inputs[1])
    m1 = n.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"; m1.inputs[0].default_value = 1.0
    cmb = n.new("ShaderNodeCombineColor"); [l.new(inv.outputs[0], cmb.inputs[i]) for i in range(3)]
    l.new(gi.outputs[0], m1.inputs[6]); l.new(cmb.outputs[0], m1.inputs[7]); l.new(m1.outputs[2], go.inputs[0])
    m2 = n.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = 1.0
    cmb2 = n.new("ShaderNodeCombineColor"); [l.new(mr.outputs[0], cmb2.inputs[i]) for i in range(3)]
    l.new(gi.outputs[1], m2.inputs[6]); l.new(cmb2.outputs[0], m2.inputs[7]); l.new(m2.outputs[2], go.inputs[1])
    return g


def apply_haze(mat, root, haze_rgb_node=None):
    nd, lk = nodes_of(mat)
    b = bsdf(mat)
    gn = nd.new("ShaderNodeGroup"); gn.node_tree = haze_group(); gn.name = "Haze"
    src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
    if src is None:
        rgb = nd.new("ShaderNodeRGB"); rgb.outputs[0].default_value = b.inputs["Base Color"].default_value; src = rgb.outputs[0]
    lk.new(src, gn.inputs[0])
    hz = nd.new("ShaderNodeRGB"); hz.name = "HazeColor"
    for i, (day, night) in enumerate(((0.62, 0.05), (0.66, 0.06), (0.78, 0.12))):
        drive_curve(mat.node_tree, f'nodes["HazeColor"].outputs[0].default_value', root, "dusk", [(0, day), (1, night)], index=i)
    lk.new(hz.outputs[0], gn.inputs[1])
    lk.new(gn.outputs[0], b.inputs["Base Color"]); lk.new(gn.outputs[1], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0


def polish_env():
    root = OB["ENV_Root"]
    c = coll("ENV_Mountain")
    # --- terrain faces pointed down (open grid winding): flip so shading/slope maths see up-facing normals
    ter = OB["ENV_Terrain"].data
    if sum(p.normal.z for p in ter.polygons) < 0:
        bm = bmesh.new(); bm.from_mesh(ter); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(ter); bm.free(); ter.update()
        print("TERRAIN_FLIPPED")
    # --- terrain material rebuilt in place (same name)
    m = bpy.data.materials["ENV_Mat_Terrain"]
    nt = m.node_tree; nd, lk = nt.nodes, nt.links
    for n in list(nd):
        if n.type not in ("OUTPUT_MATERIAL", "BSDF_PRINCIPLED"):
            nd.remove(n)
    b = bsdf(m); b.inputs["Roughness"].default_value = 0.92
    geo = nd.new("ShaderNodeNewGeometry"); sep = nd.new("ShaderNodeSeparateXYZ"); lk.new(geo.outputs["Normal"], sep.inputs[0])
    tc = nd.new("ShaderNodeTexCoord"); sp = nd.new("ShaderNodeSeparateXYZ"); lk.new(tc.outputs["Object"], sp.inputs[0])
    nz = nd.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.09; nz.inputs["Detail"].default_value = 6
    lk.new(tc.outputs["Object"], nz.inputs["Vector"])
    nz2 = nd.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 1.6; nz2.inputs["Detail"].default_value = 3
    lk.new(tc.outputs["Object"], nz2.inputs["Vector"])
    grass = nd.new("ShaderNodeValToRGB"); lk.new(nz.outputs["Fac"], grass.inputs[0])
    e = grass.color_ramp.elements
    e[0].position, e[0].color = 0.35, (0.10, 0.22, 0.07, 1); e[1].position, e[1].color = 0.65, (0.25, 0.38, 0.12, 1)
    ee = grass.color_ramp.elements.new(0.52); ee.color = (0.30, 0.30, 0.13, 1)
    rock = nd.new("ShaderNodeValToRGB"); lk.new(nz2.outputs["Fac"], rock.inputs[0])
    r_ = rock.color_ramp.elements
    r_[0].position, r_[0].color = 0.35, (0.27, 0.25, 0.23, 1); r_[1].position, r_[1].color = 0.7, (0.46, 0.44, 0.41, 1)
    slope = nd.new("ShaderNodeMapRange"); slope.inputs["From Min"].default_value, slope.inputs["From Max"].default_value = 0.74, 0.58
    lk.new(sep.outputs["Z"], slope.inputs["Value"])
    hgt = nd.new("ShaderNodeMapRange"); hgt.inputs["From Min"].default_value, hgt.inputs["From Max"].default_value = 34.0, 52.0
    lk.new(sp.outputs["Z"], hgt.inputs["Value"])
    mx = nd.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; lk.new(slope.outputs[0], mx.inputs[0]); lk.new(hgt.outputs[0], mx.inputs[1])
    jit = nd.new("ShaderNodeMath"); jit.operation = "ADD"; lk.new(mx.outputs[0], jit.inputs[0])
    jm = nd.new("ShaderNodeMath"); jm.operation = "MULTIPLY_ADD"; jm.inputs[1].default_value = 0.5; jm.inputs[2].default_value = -0.25
    lk.new(nz2.outputs["Fac"], jm.inputs[0]); lk.new(jm.outputs[0], jit.inputs[1])
    cl = nd.new("ShaderNodeClamp"); lk.new(jit.outputs[0], cl.inputs["Value"])
    mix = nd.new("ShaderNodeMix"); mix.data_type = "RGBA"
    lk.new(cl.outputs[0], mix.inputs[0]); lk.new(grass.outputs[0], mix.inputs[6]); lk.new(rock.outputs[0], mix.inputs[7])
    lk.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; lk.new(nz2.outputs["Fac"], bp.inputs["Height"]); lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    apply_haze(m, root)
    # --- haze + variation on other env materials
    for mn in ("ENV_Mat_FarRange", "ENV_Mat_FarRange2", "ENV_Mat_Rock", "ENV_Mat_Dirt"):
        add_noise_bump(bpy.data.materials[mn], scale=3.0, strength=0.3, color_var=0.12)
        apply_haze(bpy.data.materials[mn], root)
    for mn in ("ENV_Mat_Pine", "ENV_Mat_PineLight"):
        mm = bpy.data.materials[mn]; nd2, lk2 = nodes_of(mm); b2 = bsdf(mm)
        oi = nd2.new("ShaderNodeObjectInfo")
        mr = nd2.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.7, 1.25
        lk2.new(oi.outputs["Random"], mr.inputs["Value"])
        mul = nd2.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
        mul.inputs[6].default_value = b2.inputs["Base Color"].default_value
        cmb = nd2.new("ShaderNodeCombineColor"); cmb.inputs[0].default_value = 1.0
        lk2.new(mr.outputs[0], cmb.inputs[1]); cmb.inputs[2].default_value = 1.0
        hue = nd2.new("ShaderNodeHueSaturation"); lk2.new(mul.outputs[2], hue.inputs["Color"])
        mr2 = nd2.new("ShaderNodeMapRange"); mr2.inputs["To Min"].default_value, mr2.inputs["To Max"].default_value = 0.47, 0.53
        lk2.new(oi.outputs["Random"], mr2.inputs["Value"]); lk2.new(mr2.outputs[0], hue.inputs["Hue"])
        lk2.new(mr.outputs[0], hue.inputs["Value"])
        lk2.new(hue.outputs[0], b2.inputs["Base Color"])
        apply_haze(mm, root)
    # --- irregular clearing dirt + trail (same object name)
    dirt = OB["ENV_ClearingDirt"]
    bm = bmesh.new(); ctr = bm.verts.new((0, 0, 0)); ring = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        r = 4.6 + 0.8 * math.sin(3 * a + 1.0) + R.uniform(-0.35, 0.35)
        ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a) * 0.85, 0)))
    for i in range(40):
        bm.faces.new((ctr, ring[i], ring[(i + 1) % 40]))
    old = dirt.data; bm.to_mesh(nm := bpy.data.meshes.new("ENV_ClearingDirt")); bm.free()
    nm.materials.append(bpy.data.materials["ENV_Mat_Dirt"]); dirt.data = nm; bpy.data.meshes.remove(old)
    terrain = OB["ENV_Terrain"]
    bpy.context.view_layer.update()
    trail = bmesh.new(); prev = None
    for k in range(26):
        t = k / 25
        x = 1.5 * math.sin(t * 4.0) + 0.8 * t * 6; y = -3.5 - t * 40
        hit, _ = raycast_down(terrain, x, y)
        if hit is None:
            continue
        w = 0.45 - 0.2 * t
        a, b_ = trail.verts.new((hit.x - w, hit.y, hit.z + 0.08)), trail.verts.new((hit.x + w, hit.y, hit.z + 0.08))
        if prev:
            trail.faces.new((prev[0], prev[1], b_, a))
        prev = (a, b_)
    tr = L.finish("ENV_Trail", trail, c, bpy.data.materials["ENV_Mat_Dirt"], OB["ENV_Root"])
    # --- rock outcrops on steep / high ground
    mrock = bpy.data.materials["ENV_Mat_Rock"]
    rocks = empty("ENV_Outcrops", (0, 0, 0), c, OB["ENV_Root"], 1.0)
    n = 0
    for k in range(600):
        x, y = R.uniform(-70, 70), R.uniform(10, 90)
        hit, nrm = raycast_down(terrain, x, y)
        if hit is None or nrm.z > 0.82 or hit.z < 6:
            continue
        s = R.uniform(0.8, 3.2)
        o = ico(f"ENV_Outcrop_{n:03d}", s, tuple(hit), c, mrock, rocks, subdiv=1, jitter=0.25, seed=500 + n, scale=(1.3, 1.0, 0.55))
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(nrm).to_euler(); o.rotation_euler.z += R.uniform(0, 6.28)
        flat_shade(o); n += 1
        if n >= 90:
            break
    rocks["count"] = n
    # --- grass tufts near the clearing (instanced)
    gsrc = bpy.data.collections.new("ENV_GrassSource"); bpy.context.scene.collection.children.link(gsrc)
    mg = material("ENV_Mat_GrassTuft", (0.20, 0.34, 0.10), rough=0.9)
    oi_mat = mg.node_tree.nodes.new("ShaderNodeObjectInfo")
    hue = mg.node_tree.nodes.new("ShaderNodeHueSaturation"); hue.inputs["Color"].default_value = (0.20, 0.34, 0.10, 1)
    mr = mg.node_tree.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.7, 1.3
    mg.node_tree.links.new(oi_mat.outputs["Random"], mr.inputs["Value"]); mg.node_tree.links.new(mr.outputs[0], hue.inputs["Value"])
    mg.node_tree.links.new(hue.outputs[0], bsdf(mg).inputs["Base Color"])
    for k in range(7):
        a = 2 * math.pi * k / 7
        o = cone(f"ENV_GrassSrc_Blade{k}", 0.035, 0.0, 0.32 + 0.1 * (k % 3), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.16), gsrc, mg)
        o.rotation_euler = (0.35 * math.sin(a), 0.35 * math.cos(a), 0); flat_shade(o)
    bpy.context.view_layer.layer_collection.children["ENV_GrassSource"].exclude = True
    tufts = empty("ENV_GrassTufts", (0, 0, 0), c, OB["ENV_Root"], 1.0)
    n = 0
    for k in range(1400):
        r = math.sqrt(R.uniform(16, 900)); a = R.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        hit, nrm = raycast_down(terrain, x, y)
        if hit is None or nrm.z < 0.8:
            continue
        e = bpy.data.objects.new(f"ENV_Tuft_{n:04d}", None)
        e.instance_type, e.instance_collection = "COLLECTION", gsrc
        s = R.uniform(0.6, 1.4); e.location = hit; e.scale = (s, s, s); e.rotation_euler = (0, 0, R.uniform(0, 6.28))
        e.parent = tufts; c.objects.link(e); n += 1
        if n >= 700:
            break
    tufts["count"] = n
    print("TUFTS", n)
    # --- small stones in the clearing edge
    for k in range(18):
        a = R.uniform(0, 2 * math.pi); r = R.uniform(3.5, 7)
        hit, _ = raycast_down(terrain, r * math.cos(a), r * math.sin(a))
        if hit:
            o = ico(f"ENV_Pebble_{k:02d}", R.uniform(0.08, 0.25), tuple(hit), c, mrock, OB["ENV_Root"], subdiv=1, jitter=0.3, seed=900 + k, scale=(1, 0.8, 0.6))
            flat_shade(o)
    # --- moonlight so night is not pitch black
    md = bpy.data.lights.new("ENV_Moon", "SUN"); md.color = (0.55, 0.65, 1.0); md.angle = math.radians(1)
    moon = bpy.data.objects.new("ENV_Moon", md); moon.rotation_euler = (math.radians(55), 0, math.radians(30))
    coll("ENV_Sky").objects.link(moon); moon.parent = root
    drive_curve(md, "energy", root, "dusk", [(0, 0.0), (0.5, 0.1), (1, 0.6)])
    save()


# ------------------------------------------------------------------ characters
def bone_child(rig, ob, bone):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent, ob.parent_type, ob.parent_bone = rig, "BONE", bone
    bpy.context.view_layer.update(); ob.matrix_world = mw


def polish_char(kind):
    P = kind.upper()
    rig = OB[f"{P}_Rig"]; c = coll(f"CHAR_{kind.capitalize()}")
    rig.data.pose_position = "REST"; bpy.context.view_layer.update()
    skin = bpy.data.materials[f"{P}_Mat_Skin"]; dark = bpy.data.materials[f"{P}_Mat_Dark"]
    top = bpy.data.materials[f"{P}_Mat_Jacket" if kind == "hiker" else f"{P}_Mat_Shirt"]
    pants = bpy.data.materials[f"{P}_Mat_Pants"]
    shoe = bpy.data.materials[f"{P}_Mat_Boot" if kind == "hiker" else f"{P}_Mat_Shoe"]
    hair = bpy.data.materials.get(f"{P}_Mat_Hair") or material(f"{P}_Mat_Hair", (0.06, 0.05, 0.05), rough=0.8)
    # fabric / skin micro-variation
    for m, sc, st, cv in ((top, 120, 0.12, 0.06), (pants, 140, 0.15, 0.06), (shoe, 80, 0.2, 0.08), (skin, 60, 0.04, 0.03)):
        add_noise_bump(m, scale=sc, strength=st, color_var=cv)
    sole = material(f"{P}_Mat_Sole", (0.05, 0.05, 0.05), rough=0.8)
    trim = material(f"{P}_Mat_Trim", tuple(v * 0.55 for v in top.diffuse_color[:3]), rough=0.75)
    lips = material(f"{P}_Mat_Lips", (0.42, 0.20, 0.17), rough=0.6)
    metal = material(f"{P}_Mat_Zip", (0.75, 0.75, 0.78), metallic=0.9, rough=0.3)
    # --- hands: mitten + fused fingers + thumb (replace mesh data, keep objects)
    for s, sx in (("L", 1), ("R", -1)):
        ob = OB[f"{P}_Hand.{s}"]
        parts = [(_box, ((0.045, 0.078, 0.075), (0, 0, 0.005))),
                 (_caps, ((0, -0.03, -0.035), (0, -0.03, -0.075), 0.011)), (_caps, ((0, -0.01, -0.038), (0, -0.01, -0.082), 0.011)),
                 (_caps, ((0, 0.01, -0.038), (0, 0.01, -0.080), 0.011)), (_caps, ((0, 0.03, -0.035), (0, 0.03, -0.070), 0.010)),
                 (_caps, ((-0.012 * sx, -0.04, 0.01), (-0.02 * sx, -0.06, -0.03), 0.012))]
        old = ob.data; ob.data = merged_mesh(f"{P}_Hand.{s}", parts); ob.data.materials.append(skin)
        bpy.data.meshes.remove(old)
    # --- face
    hd = "head"
    for sx, s in ((1, "L"), (-1, "R")):
        b = box(f"{P}_Brow_{s}", (0.036, 0.008, 0.008), (0.047 * sx, -0.122, 1.635), c, hair); b.rotation_euler = (0, math.radians(-8 * sx), 0); bone_child(rig, b, hd)
        e = ico(f"{P}_Ear_{s}", 0.028, (0.118 * sx, 0.0, 1.585), c, skin, subdiv=1, scale=(0.45, 0.8, 1.15)); flat_shade(e); bone_child(rig, e, hd)
    mo = box(f"{P}_Mouth", (0.040, 0.008, 0.008), (0, -0.124, 1.528), c, lips, bevel=0.003); bone_child(rig, mo, hd)
    # --- clothing details
    col = tube(f"{P}_Collar", 0.085, 0.06, 0.06, (0, 0, 1.40), c, trim if kind == "hiker" else top); bone_child(rig, col, "spine")
    hem = box(f"{P}_Belt", (0.355, 0.215, 0.035), (0, 0, 0.985), c, sole if kind == "operator" else trim, bevel=0.01); bone_child(rig, hem, "root")
    buckle = box(f"{P}_Buckle", (0.035, 0.01, 0.025), (0, -0.112, 0.985), c, metal); bone_child(rig, buckle, "root")
    if kind == "hiker":
        z = box(f"{P}_Zipper", (0.008, 0.006, 0.44), (0, -0.112, 1.17), c, metal); bone_child(rig, z, "spine")
        for sx in (1, -1):
            pk = box(f"{P}_Pocket_{sx}", (0.085, 0.012, 0.07), (0.095 * sx, -0.112, 1.05), c, trim, bevel=0.006); bone_child(rig, pk, "spine")
            fl = box(f"{P}_PocketFlap_{sx}", (0.09, 0.016, 0.018), (0.095 * sx, -0.114, 1.09), c, trim, bevel=0.004); bone_child(rig, fl, "spine")
        hb = box(f"{P}_JacketHem", (0.39, 0.23, 0.04), (0, 0, 0.94), c, trim, bevel=0.01); bone_child(rig, hb, "spine")
        # backpack details
        pack = bpy.data.materials[f"{P}_Mat_Pack"]; add_noise_bump(pack, 90, 0.15, 0.06)
        dpack = material(f"{P}_Mat_PackDark", (0.05, 0.16, 0.24), rough=0.8)
        mat_roll = material(f"{P}_Mat_SleepMat", (0.30, 0.45, 0.15), rough=0.8)
        for sx in (1, -1):
            sp = box(f"{P}_PackSide_{sx}", (0.05, 0.12, 0.18), (0.18 * sx, 0.19, 1.02), c, dpack, bevel=0.02); bone_child(rig, sp, "spine")
        fp = box(f"{P}_PackFront", (0.22, 0.05, 0.20), (0, 0.29, 1.05), c, dpack, bevel=0.02); bone_child(rig, fp, "spine")
        roll = cylinder(f"{P}_SleepMat", 0.07, 0.36, (0, 0.21, 0.86), c, mat_roll, axis="X", segments=14); bone_child(rig, roll, "spine")
        for sx in (1, -1):
            bk = box(f"{P}_PackBuckle_{sx}", (0.03, 0.012, 0.02), (0.11 * sx, -0.12, 1.02), c, sole); bone_child(rig, bk, "spine")
        cs = box(f"{P}_ChestStrap", (0.20, 0.012, 0.02), (0, -0.124, 1.25), c, dpack); bone_child(rig, cs, "spine")
    else:
        for sx in (1, -1):
            cp = prism(f"{P}_CollarTip_{sx}", [(0, 0.0), (0.06 * sx, 0.0), (0.02 * sx, -0.05)], 0.012, (0.0, -0.112, 1.42), c, bpy.data.materials[f"{P}_Mat_Shirt"]); bone_child(rig, cp, "spine")
        for k in range(4):
            bt = ico(f"{P}_Button_{k}", 0.007, (0, -0.113, 1.33 - k * 0.09), c, bpy.data.materials[f"{P}_Mat_Headset"], subdiv=1); bone_child(rig, bt, "spine")
        badge_m = material(f"{P}_Mat_Badge", (0.92, 0.92, 0.95), rough=0.4)
        ly = material(f"{P}_Mat_Lanyard", (0.12, 0.35, 0.65), rough=0.7)
        for sx in (1, -1):
            l_ = box(f"{P}_Lanyard_{sx}", (0.008, 0.006, 0.20), (0.035 * sx, -0.114, 1.30), c, ly); l_.rotation_euler = (0, math.radians(12 * sx), 0); bone_child(rig, l_, "spine")
        bd = box(f"{P}_Badge", (0.05, 0.006, 0.07), (0, -0.117, 1.17), c, badge_m, bevel=0.004); bone_child(rig, bd, "spine")
        stripe = box(f"{P}_BadgeStripe", (0.05, 0.007, 0.012), (0, -0.118, 1.195), c, ly); bone_child(rig, stripe, "spine")
        w = cylinder(f"{P}_Watch", 0.05, 0.02, (0.26, 0.0, 0.875), c, sole, segments=12); bone_child(rig, w, "forearm.L")
        wf = cylinder(f"{P}_WatchFace", 0.016, 0.012, (0.26, -0.045, 0.875), c, metal, axis="Y", segments=12); bone_child(rig, wf, "forearm.L")
    for s, sx in (("L", 1), ("R", -1)):
        cf = cylinder(f"{P}_Cuff.{s}", 0.053, 0.035, (0.26 * sx, 0.0, 0.885), c, trim if kind == "hiker" else top, segments=12); bone_child(rig, cf, f"forearm.{s}")
        so = box(f"{P}_Sole.{s}", (0.125, 0.27, 0.03), (0.10 * sx, -0.06, 0.012), c, sole, bevel=0.01); bone_child(rig, so, f"foot.{s}")
        if kind == "hiker":
            lc = box(f"{P}_Laces.{s}", (0.05, 0.10, 0.012), (0.10 * sx, -0.09, 0.093), c, trim); lc.rotation_euler = (math.radians(-20), 0, 0); bone_child(rig, lc, f"foot.{s}")
            cuff = cylinder(f"{P}_BootCuff.{s}", 0.07, 0.05, (0.10 * sx, 0.02, 0.13), c, shoe, segments=12); bone_child(rig, cuff, f"shin.{s}")
    rig.data.pose_position = "POSE"
    save()


# ------------------------------------------------------------------ space
def polish_space():
    c = coll("SPACE_Earth"); earth = OB["EARTH_Root"]; RE = 10.0
    # land materials: variation + relief bump
    def landmat(m, ramp):
        nd, lk = nodes_of(m); b = bsdf(m)
        tc = nd.new("ShaderNodeTexCoord"); nz = nd.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 6
        lk.new(tc.outputs["Object"], nz.inputs["Vector"])
        cr = nd.new("ShaderNodeValToRGB"); lk.new(nz.outputs["Fac"], cr.inputs[0])
        el = cr.color_ramp.elements
        el[0].position, el[0].color = ramp[0][0], (*ramp[0][1], 1); el[1].position, el[1].color = ramp[-1][0], (*ramp[-1][1], 1)
        for p, col in ramp[1:-1]:
            x = el.new(p); x.color = (*col, 1)
        lk.new(cr.outputs[0], b.inputs["Base Color"])
        bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; lk.new(nz.outputs["Fac"], bp.inputs["Height"]); lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    landmat(bpy.data.materials["EARTH_Mat_Land"], [(0.3, (0.16, 0.35, 0.12)), (0.5, (0.32, 0.42, 0.16)), (0.7, (0.50, 0.44, 0.26))])
    landmat(bpy.data.materials["EARTH_Mat_LandIndonesia"], [(0.3, (0.10, 0.36, 0.10)), (0.55, (0.18, 0.46, 0.14)), (0.75, (0.30, 0.50, 0.18))])
    arid = material("EARTH_Mat_LandArid", (0.6, 0.45, 0.25), rough=0.9)
    landmat(arid, [(0.25, (0.70, 0.48, 0.25)), (0.55, (0.62, 0.40, 0.20)), (0.8, (0.40, 0.42, 0.18))])
    OB["EARTH_Land_Australia"].data.materials[0] = arid
    # shallow-water halo around every hand-made land piece
    shallow = material("EARTH_Mat_Shallow", (0.10, 0.48, 0.58), rough=0.3)
    for ob in [o for o in c.objects if o.name.startswith("EARTH_Land_")]:
        me = ob.data.copy(); me.name = ob.name.replace("Land", "Shallow")
        bm = bmesh.new(); bm.from_mesh(me)  # keep only the outward top faces; sides/bottom would collapse when projected
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(f.calc_center_median().normalized()) < 0.7], context="FACES")
        bm.to_mesh(me); bm.free()
        verts = [v.co.copy() for v in me.vertices]
        cen = sum(verts, Vector()) / len(verts); cen_n = cen.normalized()
        for v in me.vertices:
            d = v.co.normalized() - cen_n
            v.co = (cen_n + d * 1.10).normalized() * (RE * 1.0012)
        me.materials.clear(); me.materials.append(shallow)
        sh = bpy.data.objects.new(me.name, me); c.objects.link(sh); sh.parent = earth; sh.matrix_parent_inverse = ob.matrix_parent_inverse.copy()
        flat_shade(sh)
    # ocean: polar ice + depth variation
    m = bpy.data.materials["EARTH_Mat_Ocean"]; nd, lk = nodes_of(m); b = bsdf(m)
    cur = b.inputs["Base Color"].links[0].from_socket
    tc = nd.new("ShaderNodeTexCoord"); sp = nd.new("ShaderNodeSeparateXYZ"); lk.new(tc.outputs["Object"], sp.inputs[0])
    ab = nd.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; lk.new(sp.outputs["Z"], ab.inputs[0])
    ice = nd.new("ShaderNodeMapRange"); ice.inputs["From Min"].default_value, ice.inputs["From Max"].default_value = RE * 0.90, RE * 0.93
    lk.new(ab.outputs[0], ice.inputs["Value"])
    mi = nd.new("ShaderNodeMix"); mi.data_type = "RGBA"; lk.new(ice.outputs[0], mi.inputs[0]); lk.new(cur, mi.inputs[6]); mi.inputs[7].default_value = (0.92, 0.95, 1.0, 1)
    lk.new(mi.outputs[2], b.inputs["Base Color"])
    # satellite details (generic)
    sr = OB["SAT_Root"]; cs = coll("SPACE_Satellite")
    foil = bpy.data.materials["SAT_Mat_Foil"]; add_noise_bump(foil, scale=6.0, strength=0.6, color_var=0.10)
    cell = bpy.data.materials["SAT_Mat_Cell"]; nd, lk = nodes_of(cell); bc = bsdf(cell)
    tc = nd.new("ShaderNodeTexCoord"); br = nd.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 9.0; br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Color1"].default_value = (0.04, 0.09, 0.28, 1); br.inputs["Color2"].default_value = (0.06, 0.12, 0.34, 1); br.inputs["Mortar"].default_value = (0.55, 0.58, 0.62, 1)
    br.offset = 0.0
    lk.new(tc.outputs["Object"], br.inputs["Vector"]); lk.new(br.outputs["Color"], bc.inputs["Base Color"])
    white = material("SAT_Mat_Radiator", (0.92, 0.93, 0.95), rough=0.5)
    dark = bpy.data.materials["SAT_Mat_Dark"]; frame = bpy.data.materials["SAT_Mat_Frame"]
    for sx in (1, -1):
        box(f"SAT_Radiator_{sx}", (0.04, 0.85, 1.1), (0.62 * sx, 0, 0), cs, white, sr)
        for k in range(5):
            box(f"SAT_RadiatorFin_{sx}_{k}", (0.05, 0.85, 0.02), (0.63 * sx, 0, -0.45 + k * 0.22), cs, frame, sr)
    for k, (x, y) in enumerate(((0.35, -0.35), (-0.35, -0.35))):
        cylinder(f"SAT_StarTracker_{k}", 0.07, 0.16, (x, y, 0.90), cs, frame, sr, segments=12)
        cylinder(f"SAT_StarTrackerLens_{k}", 0.05, 0.02, (x, y, 0.99), cs, dark, sr, segments=12)
    for k, (x, y) in enumerate(((0.45, 0.4), (-0.45, 0.4), (0.45, -0.4), (-0.45, -0.4))):
        cone(f"SAT_Nozzle_{k}", 0.05, 0.025, 0.1, (x, y, -0.76), cs, dark, sr, segments=10)
    for k in range(3):
        a = 2 * math.pi * k / 3
        st = _caps_obj(f"SAT_DishStrut_{k}", (-0.8, 0.45 * math.cos(a), 0.45 * math.sin(a)), (-1.2, 0, 0), 0.012, cs, frame); st.parent = sr
    for k in range(4):
        box(f"SAT_MLISeam_{k}", (1.21, 1.01, 0.012), (0, 0, -0.55 + k * 0.33), cs, material("SAT_Mat_Seam", (0.55, 0.40, 0.12), metallic=0.4, rough=0.5) if k == 0 else bpy.data.materials["SAT_Mat_Seam"], sr)
    save()


def _caps_obj(name, a, b, r, c, mat):
    o = _caps(a, b, r, c); o.name = name; o.data.name = name; o.data.materials.append(mat); flat_shade(o); return o


# ------------------------------------------------------------------ relay room
def swap_operator_to_v2():
    rig = OB["OPERATOR_Rig"]; loc, rot = rig.location.copy(), rig.rotation_euler.copy()
    old = coll("CHAR_Operator")
    for o in list(old.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(old)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    with bpy.data.libraries.load(str(ASSETS / "char_operator_v2.blend"), link=False) as (src, dst):
        dst.collections = ["CHAR_Operator"]; dst.actions = ["POSE_SitDesk"]
    bpy.context.scene.collection.children.link(dst.collections[0])
    rig = OB["OPERATOR_Rig"]; rig.animation_data_create(); rig.animation_data.action = bpy.data.actions["POSE_SitDesk"]
    rig.location, rig.rotation_euler = loc, rot


def polish_relay():
    swap_operator_to_v2()
    c = coll("ENV_RelayRoom"); root = OB["RELAY_Root"]
    ceil = material("RELAY_Mat_Ceiling", (0.78, 0.79, 0.80), rough=0.9)
    panel = glow("RELAY_Mat_CeilingPanel", (1.0, 0.97, 0.92), 1.6)
    box("RELAY_Ceiling", (9, 8, 0.1), (0, 1, 3.25), c, ceil, root)
    for k, x in enumerate((-2.0, 0.0, 2.0)):
        for j, y in enumerate((0.0, 2.2)):
            box(f"RELAY_CeilingLight_{k}_{j}", (1.2, 0.6, 0.02), (x, y, 3.19), c, panel, root)
    fl = bpy.data.materials["RELAY_Mat_Floor"]; nd, lk = nodes_of(fl); b = bsdf(fl)
    tc = nd.new("ShaderNodeTexCoord"); ch = nd.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 9.0
    ch.inputs["Color1"].default_value = (0.20, 0.22, 0.26, 1); ch.inputs["Color2"].default_value = (0.215, 0.235, 0.275, 1)
    lk.new(tc.outputs["Object"], ch.inputs["Vector"]); lk.new(ch.outputs["Color"], b.inputs["Base Color"])
    add_noise_bump(fl, scale=300, strength=0.2)
    add_noise_bump(bpy.data.materials["RELAY_Mat_Wall"], scale=40, strength=0.05, color_var=0.03)
    base = material("RELAY_Mat_Baseboard", (0.25, 0.26, 0.28), rough=0.6)
    box("RELAY_BaseboardBack", (9, 0.04, 0.12), (0, 3.88, 0.06), c, base, root)
    box("RELAY_BaseboardLeft", (0.04, 8, 0.12), (-4.38, 1, 0.06), c, base, root)
    accent = material("RELAY_Mat_WallAccent", (0.18, 0.32, 0.50), rough=0.7)
    box("RELAY_WallStripe", (9, 0.03, 0.10), (0, 3.885, 1.0), c, accent, root)
    door = material("RELAY_Mat_Door", (0.40, 0.42, 0.45), rough=0.5)
    box("RELAY_Door", (0.06, 1.0, 2.1), (-4.37, -1.5, 1.05), c, door, root, bevel=0.01)
    box("RELAY_DoorHandle", (0.05, 0.14, 0.03), (-4.33, -1.15, 1.0), c, bpy.data.materials["RELAY_Mat_Metal"], root)
    # plants
    pot = material("RELAY_Mat_Pot", (0.85, 0.85, 0.82), rough=0.5); leaf = material("RELAY_Mat_Leaf", (0.12, 0.40, 0.15), rough=0.7)
    add_noise_bump(leaf, 30, 0.2, 0.15)
    for k, (x, y) in enumerate(((-3.9, 3.4), (3.9, 3.4))):
        cylinder(f"RELAY_PlantPot_{k}", 0.22, 0.45, (x, y, 0.225), c, pot, root, segments=16)
        for j in range(9):
            a = 2 * math.pi * j / 9
            lf = ico(f"RELAY_PlantLeaf_{k}_{j}", 0.18, (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), 0.65 + 0.12 * (j % 3)), c, leaf, root, subdiv=1, scale=(0.5, 1.4, 0.25))
            lf.rotation_euler = (0.6, 0, a); flat_shade(lf)
    # desk props
    mug = material("RELAY_Mat_Mug", (0.85, 0.30, 0.20), rough=0.4); paper = material("RELAY_Mat_Paper", (0.95, 0.95, 0.93), rough=0.8)
    divider = material("RELAY_Mat_Divider", (0.30, 0.36, 0.44), rough=0.8)
    for i in range(3):
        d = OB[f"RELAY_Desk_{i}"]
        cylinder(f"RELAY_Mug_{i}", 0.04, 0.10, (0.62, -0.20, 0.82), c, mug, d, segments=12)
        for k in range(3):
            box(f"RELAY_Paper_{i}_{k}", (0.21, 0.29, 0.004), (-0.60, -0.15, 0.77 + k * 0.005), c, paper, d).rotation_euler = (0, 0, 0.1 * k)
        box(f"RELAY_Divider_{i}", (1.6, 0.04, 0.35), (0, 0.42, 0.93), c, divider, d, bevel=0.01)
        box(f"RELAY_Mouse_{i}", (0.06, 0.10, 0.03), (0.35, -0.15, 0.78), c, bpy.data.materials["RELAY_Mat_Metal"], d, bevel=0.012)
        if i != 1:
            hs = arc_band(f"RELAY_DeskHeadset_{i}", 0.08, 0.095, 0, 180, 0.03, (0.45, 0.05, 0.80), c, bpy.data.materials["RELAY_Mat_Metal"], d)
    # wall display: dot grid + glowing pins
    dotm = glow("RELAY_Mat_WallDot", (0.25, 0.55, 0.85), 0.8)
    pinm = glow("RELAY_Mat_WallPin", (1.0, 0.45, 0.2), 3.0)
    for ix in range(26):
        for iz in range(9):
            x = -1.85 + ix * 0.148; z = 1.22 + iz * 0.145
            if math.sin(ix * 0.7) * math.cos(iz * 0.9) + 0.35 * math.sin(ix * 1.9 + iz) > -0.1:
                cylinder(f"RELAY_WallDot_{ix}_{iz}", 0.018, 0.01, (x, 3.84, z), c, dotm, root, axis="Y", segments=8)
    for k, (x, z) in enumerate(((-0.8, 1.85), (0.9, 1.55), (1.4, 2.2))):
        cylinder(f"RELAY_WallPin_{k}", 0.045, 0.015, (x, 3.83, z), c, pinm, root, axis="Y", segments=12)
    # two colleagues: collection instances of CHAR_Operator at desks 0 and 2 (same pose; background figures)
    for k, dx in enumerate((-2.0, 2.0)):
        e = bpy.data.objects.new(f"RELAY_Colleague_{k}", None)
        e.instance_type, e.instance_collection = "COLLECTION", coll("CHAR_Operator")
        e.location = (dx, 0, 0); c.objects.link(e); e.parent = root
    save()


# ------------------------------------------------------------------ fx
def polish_fx():
    c = coll("FX_BlockerSet"); root = OB["FXB_Root"]
    g = bpy.data.materials["FX_Mat_Ground"]; add_noise_bump(g, 0.8, 0.3, 0.18)
    hill = bpy.data.materials["FX_Mat_Hill"]; nd, lk = nodes_of(hill); b = bsdf(hill)
    geo = nd.new("ShaderNodeNewGeometry"); sp = nd.new("ShaderNodeSeparateXYZ"); lk.new(geo.outputs["Normal"], sp.inputs[0])
    mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.1, 0.25
    lk.new(sp.outputs["Z"], mr.inputs["Value"])
    mx = nd.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (0.30, 0.26, 0.20, 1); mx.inputs[7].default_value = (0.20, 0.34, 0.14, 1)
    lk.new(mr.outputs[0], mx.inputs[0]); lk.new(mx.outputs[2], b.inputs["Base Color"])
    add_noise_bump(hill, 1.5, 0.4)
    add_noise_bump(bpy.data.materials["FX_Mat_Building"], 4, 0.05, 0.05)
    # backdrop sky + far hills
    sky = bpy.data.materials.new("FX_Mat_Backdrop"); sky.use_nodes = True
    nd, lk = nodes_of(sky); nd.remove(bsdf(sky))
    tc = nd.new("ShaderNodeTexCoord"); sp = nd.new("ShaderNodeSeparateXYZ"); lk.new(tc.outputs["Generated"], sp.inputs[0])
    cr = nd.new("ShaderNodeValToRGB"); lk.new(sp.outputs["Z"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.55, 0.62, 0.78, 1); cr.color_ramp.elements[1].color = (0.12, 0.18, 0.36, 1)
    em = nd.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0; lk.new(cr.outputs[0], em.inputs["Color"])
    lk.new(em.outputs[0], nd["Material Output"].inputs["Surface"])
    bd = box("FXB_Backdrop", (60, 0.05, 40), (0, 6.0, 14), c, sky, root)
    far = bpy.data.materials.new("FX_Mat_FarHills"); far.use_nodes = True  # emission-only backdrop: no cast shadows land on it
    fnd, flk = nodes_of(far); fnd.remove(bsdf(far)); fem = fnd.new("ShaderNodeEmission")
    fem.inputs["Color"].default_value = (0.36, 0.43, 0.55, 1); fem.inputs["Strength"].default_value = 1.0
    flk.new(fem.outputs[0], fnd["Material Output"].inputs["Surface"])
    for k in range(6):
        h = ico(f"FXB_FarHill_{k}", 1.0, (-24 + k * 9.5, 5.0, 0), c, far, root, subdiv=2, jitter=0.05, seed=30 + k, scale=(7, 0.3, R.uniform(2.5, 4.5))); flat_shade(h)
    # grass tufts along the ground strip
    mg = material("FX_Mat_Tuft", (0.18, 0.30, 0.12), rough=0.9)
    for k in range(60):
        x = R.uniform(-17, 17)
        if any(abs(x - s) < 0.6 for s in (-13, -5, 3, 11)):
            continue
        o = cone(f"FXB_Tuft_{k:02d}", 0.12, 0.0, R.uniform(0.25, 0.45), (x, R.uniform(-1.2, 1.0), 0.15), c, mg, root, segments=5); flat_shade(o)
    # glow halo around each ray (same driver as the ray)
    for nm in ("Open", "Tree", "Hill", "Building"):
        ray = OB[f"FXB_Ray_{nm}"]
        hm = bpy.data.materials.new(f"FX_Mat_RayHalo_{nm}"); hm.use_nodes = True
        nd, lk = nodes_of(hm); nd.remove(bsdf(hm))
        e = nd.new("ShaderNodeEmission"); col = ray.data.materials[0].diffuse_color
        e.inputs["Color"].default_value = col; e.inputs["Strength"].default_value = 1.2
        t = nd.new("ShaderNodeBsdfTransparent"); m = nd.new("ShaderNodeMixShader"); m.inputs[0].default_value = 0.35
        lk.new(t.outputs[0], m.inputs[1]); lk.new(e.outputs[0], m.inputs[2]); lk.new(m.outputs[0], nd["Material Output"].inputs["Surface"])
        try:
            hm.surface_render_method = "BLENDED"
        except Exception:
            pass
        cu = ray.data.copy(); cu.name = f"FXB_RayHalo_{nm}"; cu.bevel_depth = 0.18; cu.materials.clear(); cu.materials.append(hm)
        ho = bpy.data.objects.new(f"FXB_RayHalo_{nm}", cu); c.objects.link(ho); ho.parent = root
        drive(cu, "bevel_factor_end", root, f"ray_{nm.lower()}")
    # small generic satellite glyph where the open ray ends
    end = Vector(OB["FXB_Ray_Open"].data.splines[0].points[1].co[:3])
    sg = empty("FXB_SatGlyph", tuple(end), c, root, 0.4)
    gm = material("FX_Mat_SatGlyph", (0.90, 0.70, 0.30), metallic=0.4, rough=0.4)
    pm = material("FX_Mat_SatGlyphPanel", (0.10, 0.20, 0.45), metallic=0.5, rough=0.3)
    box("FXB_SatGlyphBody", (0.6, 0.6, 0.7), (0, 0, 0), c, gm, sg, bevel=0.03)
    for sx in (1, -1):
        box(f"FXB_SatGlyphWing_{sx}", (1.4, 0.04, 0.55), (1.05 * sx, 0, 0), c, pm, sg)
    for a in range(3):
        drive_curve(sg, "scale", root, "ray_open", [(0.9, 0.0), (1.0, 1.0)], index=a)
    # pipe: segment rings + darker inner wall feel
    cp = coll("FX_Pipe"); pr = OB["PIPE_Root"]
    ringm = glow("PIPE_Mat_Segment", (0.3, 0.8, 1.0), 2.0)
    for k in range(1, 9):
        torus(f"PIPE_Segment_{k}", 0.325, 0.022, (0, 0, k * 1.0), cp, ringm, pr, seg_major=40, seg_minor=6)
    for k in range(3):
        a = 2 * math.pi * k / 3
        box(f"PIPE_Rail_{k}", (0.03, 0.03, 8.0), (0.33 * math.cos(a), 0.33 * math.sin(a), 4.0), cp, ringm, pr)
    save()


# ------------------------------------------------------------------ phone ui
def polish_ui():
    c = coll("ASSET_PhoneUI_SOS")
    Y0, T = -0.0046, 0.0002; L1, L2 = Y0 - 0.0003, Y0 - 0.0006
    red = bpy.data.materials["PHONEUI_SOS_Mat_Red"]; dim = bpy.data.materials["PHONEUI_SOS_Mat_Dim"]; white = bpy.data.materials["PHONEUI_SOS_Mat_White"]
    grey = bpy.data.materials["PHONEUI_SOS_Mat_Grey"]
    # wifi-off: arcs open upward with a red slash (reuse the old bar object as the slash)
    gN = OB["PHONEUI_SOS_Nosignal"]
    for n in ["PHONEUI_SOS_NoSigWifiOff"] + [f"PHONEUI_SOS_NoSigWifi{k}" for k in range(3)]:
        OB[n].hide_render = True  # superseded by the v2 icon below (kept, not moved)
    for k, r in enumerate((0.005, 0.0095, 0.014)):
        arc_band(f"PHONEUI_SOS_WifiV2_Arc{k}", r, r + 0.0022, 45, 135, T, (0, L1, -0.050), c, dim, gN)
    cylinder("PHONEUI_SOS_WifiV2_Dot", 0.0024, T, (0, L1, -0.0485), c, dim, gN, axis="Y", segments=12)
    sl = box("PHONEUI_SOS_WifiV2_Slash", (0.034, T, 0.0032), (0, L2, -0.043), c, red, gN); sl.rotation_euler = (0, math.radians(-38), 0)
    # status strip (battery glyph) on every screen
    for key, mat in (("Nosignal", grey), ("Pointing", grey), ("Questions", grey), ("Sent", grey)):
        g = OB[f"PHONEUI_SOS_{key}"]
        rounded_slab(f"PHONEUI_SOS_{key}_Battery", 0.008, 0.0042, T, 0.0012, (-0.020, L1, 0.063), c, mat, g)
        box(f"PHONEUI_SOS_{key}_BatteryCap", (0.0012, T, 0.0018), (-0.0154, L1, 0.063), c, mat, g)
        box(f"PHONEUI_SOS_{key}_BatteryLevel", (0.0045, T, 0.0028), (-0.0213, L2, 0.063), c, bpy.data.materials["PHONEUI_SOS_Mat_Green"], g)
        rounded_slab(f"PHONEUI_SOS_{key}_Island", 0.020, 0.006, T, 0.003, (0, L1, 0.064), c, bpy.data.materials["PHONEUI_SOS_Mat_BgDark"] if key == "Questions" else dim, g)
    # pointing: 24 ticks around the ring so a turn is readable
    g = OB["PHONEUI_SOS_Pointing"]
    for k in range(24):
        a = 2 * math.pi * k / 24
        ln = 0.0035 if k % 6 == 0 else 0.0018
        t = box(f"PHONEUI_SOS_RingTick_{k:02d}", (0.0008, T, ln), (0.0262 * math.sin(a), L1, 0.005 + 0.0262 * math.cos(a)), c, grey, g)
        t.rotation_euler = (0, a, 0)
    save()


fn = {"env_mountain": polish_env, "char_hiker": lambda: polish_char("hiker"), "char_operator": lambda: polish_char("operator"),
      "space_set": polish_space, "relay_room": polish_relay, "fx_concepts": polish_fx, "phone_ui_sos": polish_ui}[NAME]
fn()
