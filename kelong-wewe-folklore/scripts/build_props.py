"""Phase 2 props for kelong-wewe-folklore (Blender 5.2, Eevee). One .blend per prop in assets/.
Run: blender -b -P scripts/build_props.py
Each prop: <NAME>_Root empty at ground origin, +Y forward, meters, custom props for scale/notes, ANCHOR_* empties.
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


# ---------------------------------------------------------------- materials
def mat_leaf(name, color, rough=0.6):
    m = C.principled(name, color=color, rough=rough)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.08
    m.use_backface_culling = False
    return m


def mat_noise(name, c1, c2, scale=6.0, rough=0.8, bump=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = C.ramp(nt, [(0.3, c1), (0.7, c2)])
    L.new(nz.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*c2, 1)
    return m


def mat_weave(name, c1, c2, scale=40.0):
    """Anyaman bambu (tampah): rotated checker + bump."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, deg(45))
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1)
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], ck.inputs["Vector"])
    L.new(ck.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    L.new(ck.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = (*c1, 1)
    return m


def mesh_obj(name, coll, bm, mat=None, parent=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    if mat:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    if parent:
        o.parent = parent
    return o


def root(name, coll, **props):
    r = C.empty(name, coll, kind="ARROWS", size=0.6)
    for k, v in props.items():
        r[k] = v
    return r


# ---------------------------------------------------------------- aren (kawung)
def frond(name, coll, length, droop, n_leaf, leaf_len, mat, rng):
    bm = bmesh.new()
    pts = []
    for i in range(14):
        t = i / 13
        pts.append(Vector((0, t * length, -droop * (t ** 2) * length)))
    w = 0.035
    prev = None
    for p in pts:  # rachis ribbon
        a = bm.verts.new(p + Vector((-w, 0, 0))); b = bm.verts.new(p + Vector((w, 0, 0)))
        if prev:
            bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    for i in range(n_leaf):
        t = 0.12 + 0.86 * i / (n_leaf - 1)
        k = t * 13; i0 = min(int(k), 12); f = k - i0
        base = pts[i0].lerp(pts[i0 + 1], f)
        ll = leaf_len * (1.0 - 0.55 * t) * rng.uniform(0.85, 1.1)
        for side in (-1, 1):
            tip = base + Vector((side * ll * 0.8, ll * 0.25, -ll * 0.55 * rng.uniform(0.8, 1.2)))
            mid = base.lerp(tip, 0.5) + Vector((0, 0, ll * 0.06))
            v = [bm.verts.new(base + Vector((0, -0.025, 0))), bm.verts.new(base + Vector((0, 0.025, 0))),
                 bm.verts.new(mid + Vector((0, 0.03, 0))), bm.verts.new(tip), bm.verts.new(mid + Vector((0, -0.03, 0)))]
            bm.faces.new((v[0], v[1], v[2], v[4])); bm.faces.new((v[4], v[2], v[3]))
    return mesh_obj(name, coll, bm, mat)


def build_aren():
    C.reset()
    coll = C.collection("PROP_aren_palm")
    rng = random.Random(7)
    r = root("PROP_aren_palm_Root", coll, height_m=10.5, species="Arenga pinnata (kawung/aren)",
             note="Siluet untuk S06 (low-angle, langit senja). Ijuk hitam di batang atas, pelepah melengkung.")
    bark = mat_noise("MAT_Aren_Bark", (0.16, 0.13, 0.1), (0.3, 0.25, 0.2), 4, 0.9, 0.5)
    ijuk = mat_noise("MAT_Aren_Ijuk", (0.02, 0.02, 0.02), (0.08, 0.06, 0.05), 30, 0.95, 0.8)
    leaf = mat_leaf("MAT_Aren_Leaf", (0.07, 0.17, 0.06))
    dead = mat_leaf("MAT_Aren_LeafDead", (0.26, 0.18, 0.09), 0.85)
    trunk = C.prim("cyl", "AREN_Trunk", coll, parent=r, vertices=14, radius=0.24, depth=9.0, location=(0, 0, 4.5))
    C.assign(trunk, bark)
    bm = bmesh.new(); bm.from_mesh(trunk.data)
    for v in bm.verts:  # taper + gentle lean
        t = (v.co.z + 4.5) / 9.0
        v.co.x *= 1.0 - 0.25 * t; v.co.y *= 1.0 - 0.25 * t; v.co.x += 0.18 * t * t
    bm.to_mesh(trunk.data); bm.free()
    fib = C.prim("cyl", "AREN_Ijuk", coll, parent=r, vertices=12, radius=0.33, depth=3.4, location=(0.15, 0, 7.4))
    C.assign(fib, ijuk)
    d = fib.modifiers.new("Shag", "DISPLACE"); tex = bpy.data.textures.new("TEX_Ijuk", "CLOUDS"); tex.noise_scale = 0.12
    d.texture = tex; d.strength = 0.12
    C.subdivide_long_edges(fib, "z", 8)
    top = Vector((0.18, 0, 9.0))
    C.empty("ANCHOR_CrownCenter", coll, loc=top, parent=r)
    C.empty("ANCHOR_HideSpot", coll, loc=top + Vector((0, 0, 0.6)), parent=r)  # 'anak disembunyikan di atas'
    for i in range(18):  # aren: long, stiff, mostly upright fronds (not coconut-like drooping)
        ang = i * (360 / 18) + rng.uniform(-8, 8)
        up = rng.uniform(45, 75) if i % 3 else rng.uniform(15, 35)
        f = frond(f"AREN_Frond_{i:02d}", coll, rng.uniform(5.0, 6.2), rng.uniform(0.12, 0.25), 30, 1.25, leaf, rng)
        f.parent = r; f.location = top; f.rotation_euler = (deg(up), 0, deg(ang))
    for i in range(5):  # dead fronds hanging down
        f = frond(f"AREN_Dead_{i}", coll, rng.uniform(2.4, 3.0), 0.9, 16, 0.6, dead, rng)
        f.parent = r; f.location = top + Vector((0, 0, -0.5)); f.rotation_euler = (deg(-55), 0, deg(i * 72 + 20))
    C.stats(coll)
    C.save(A / "PROP_aren_palm.blend")


# ---------------------------------------------------------------- pisang
def banana_leaf(name, coll, L, W, droop, mat, rng, torn=False):
    bm = bmesh.new()
    nu, nv = 12, 5
    grid = []
    for i in range(nu + 1):
        t = i / nu
        row = []
        for j in range(nv):
            s = (j / (nv - 1)) * 2 - 1
            width = W * (math.sin(math.pi * min(1, t * 1.05)) ** 0.6) * 0.5
            x = s * width
            if torn and abs(s) > 0.4 and i % 3 == 1:
                x *= 0.55
            y = t * L
            z = -droop * (t ** 2) * L - abs(s) * width * 0.35
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(nu):
        for j in range(nv - 1):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    return mesh_obj(name, coll, bm, mat)


def build_banana():
    C.reset()
    coll = C.collection("PROP_banana_tree")
    rng = random.Random(11)
    r = root("PROP_banana_tree_Root", coll, height_m=3.6,
             note="Pohon pisang kampung. S09: anak ditemukan duduk di bawahnya; S16-S17: tempat ngumpet.")
    stem_m = mat_noise("MAT_Banana_Stem", (0.25, 0.32, 0.14), (0.42, 0.45, 0.22), 3, 0.7, 0.2)
    leaf = mat_leaf("MAT_Banana_Leaf", (0.12, 0.33, 0.08))
    dry = mat_leaf("MAT_Banana_LeafDry", (0.36, 0.27, 0.12), 0.9)
    stem = C.prim("cyl", "BAN_Stem", coll, parent=r, vertices=12, radius=0.15, depth=2.5, location=(0, 0, 1.25))
    C.assign(stem, stem_m)
    for v in stem.data.vertices:
        t = (v.co.z + 1.25) / 2.5
        v.co.x *= 1.15 - 0.35 * t; v.co.y *= 1.15 - 0.35 * t
    top = Vector((0, 0, 2.45))
    C.empty("ANCHOR_StemTop", coll, loc=top, parent=r)
    C.empty("ANCHOR_SitSpot", coll, loc=(0, -0.45, 0), parent=r)  # kid sits facing -Y
    for i in range(9):  # big blades, fairly upright, petiole built into the blade start
        lf = banana_leaf(f"BAN_Leaf_{i}", coll, rng.uniform(2.3, 2.8), rng.uniform(0.6, 0.75), rng.uniform(0.15, 0.35), leaf, rng, torn=(i % 2 == 0))
        lf.parent = r; lf.location = top; lf.rotation_euler = (deg(rng.uniform(40, 70)), 0, deg(i * 40 + rng.uniform(-10, 10)))
    for i in range(3):  # dry leaves folded flat against the stem (not tentacles)
        lf = banana_leaf(f"BAN_Dry_{i}", coll, 1.3, 0.22, 0.0, dry, rng, torn=True)
        lf.parent = r; lf.location = top + Vector((0, 0, -0.2)); lf.rotation_euler = (deg(-80), 0, deg(i * 120 + 30))
        off = Vector((math.sin(deg(i * 120 + 30)), -math.cos(deg(i * 120 + 30)), 0)) * -0.13
        lf.location += off
    C.stats(coll)
    C.save(A / "PROP_banana_tree.blend")


# ---------------------------------------------------------------- semak
def build_bush():
    C.reset()
    coll = C.collection("PROP_bush")
    rng = random.Random(3)
    r = root("PROP_bush_Root", coll, height_m=1.3,
             note="Semak di ujung gang. S13/S19: tampak seperti bentuk gelap saat senja, lalu ternyata semak biasa.")
    m = mat_leaf("MAT_Bush", (0.08, 0.2, 0.07))
    tex = bpy.data.textures.new("TEX_Bush", "CLOUDS"); tex.noise_scale = 0.35
    tex.noise_scale = 0.18
    for i in range(12):
        s = rng.uniform(0.3, 0.55)
        o = C.prim("ico", f"BUSH_Blob_{i}", coll, parent=r, smooth=False, subdivisions=3, radius=s,
                   location=(rng.uniform(-0.75, 0.75), rng.uniform(-0.45, 0.45), s * 0.7 + rng.uniform(0, 0.6)))
        C.assign(o, m)
        d = o.modifiers.new("Leafy", "DISPLACE"); d.texture = tex; d.strength = 0.32
    C.empty("ANCHOR_BushCenter", coll, loc=(0, 0, 0.8), parent=r)
    C.stats(coll)
    C.save(A / "PROP_bush.blend")


# ---------------------------------------------------------------- sandal jepit anak
def build_sandals():
    C.reset()
    coll = C.collection("PROP_sandals")
    r = root("PROP_sandals_Root", coll, size="anak (~18 cm)", note="Sandal jepit anak tertinggal di gang (S07).")
    sole = C.principled("MAT_Sandal_Sole", (0.1, 0.25, 0.55), 0.7)
    strap = C.principled("MAT_Sandal_Strap", (0.9, 0.9, 0.85), 0.5)
    for k, (x, rot) in enumerate([(-0.07, -12), (0.09, 25)]):
        s = C.prim("cube", f"SANDAL_Sole_{k}", coll, parent=r, size=1, location=(x, 0.03 * k, 0.008))
        s.scale = (0.075, 0.18, 0.016); s.rotation_euler = (0, 0, deg(rot)); C.assign(s, sole)
        C.subsurf(s, 2)
        for side in (-1, 1):  # V-shaped jepit strap as a bevelled curve: toe post -> top -> side of sole
            cu = bpy.data.curves.new(f"SANDAL_Strap_{k}_{side}", "CURVE"); cu.dimensions = "3D"
            cu.bevel_depth = 0.006; cu.bevel_resolution = 2
            sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
            for bp, co in zip(sp.bezier_points, [(0, 0.06, 0.016), (side * 0.022, 0.03, 0.034), (side * 0.036, -0.01, 0.016)]):
                bp.co = co; bp.handle_left_type = bp.handle_right_type = "AUTO"
            st = bpy.data.objects.new(cu.name, cu); coll.objects.link(st); cu.materials.append(strap)
            st.parent = r; st.location = (x, 0.03 * k, 0); st.rotation_euler = (0, 0, deg(rot))
    C.stats(coll)
    C.save(A / "PROP_sandals.blend")


# ---------------------------------------------------------------- panci, tampah, pemukul, senter
def build_search_props():
    C.reset()
    coll = C.collection("PROP_panci_tampah")
    r = root("PROP_panci_tampah_Root", coll, note="Alat warga mencari anak hilang: panci + pemukul, tampah, senter. Dipegang via ANCHOR_*_Grip.")
    alu = C.principled("MAT_Panci_Alu", (0.75, 0.76, 0.78), 0.3, metal=1.0)
    wood = C.principled("MAT_Wood_Stick", (0.4, 0.26, 0.14), 0.7)
    bamboo = mat_weave("MAT_Tampah_Weave", (0.72, 0.58, 0.34), (0.55, 0.42, 0.22))
    rim = C.principled("MAT_Tampah_Rim", (0.5, 0.36, 0.18), 0.75)
    black = C.principled("MAT_Senter_Body", (0.03, 0.03, 0.035), 0.4)
    lens = C.principled("MAT_Senter_Lens", (1, 0.95, 0.8), 0.1, emit=(1, 0.93, 0.75), emit_strength=6.0)
    # panci
    pg = C.empty("PANCI_Group", coll, loc=(-0.6, 0, 0), parent=r)
    pot = C.prim("cyl", "PANCI_Body", coll, parent=pg, vertices=24, radius=0.14, depth=0.12, location=(-0.6, 0, 0.06))
    bm = bmesh.new(); bm.from_mesh(pot.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES"); bm.to_mesh(pot.data); bm.free()
    sol = pot.modifiers.new("Wall", "SOLIDIFY"); sol.thickness = 0.004
    C.assign(pot, alu); C.set_smooth(pot)
    for side in (-1, 1):
        h = C.prim("torus", f"PANCI_Handle_{side}", coll, parent=pg, major_radius=0.03, minor_radius=0.006,
                   location=(-0.6 + side * 0.15, 0, 0.1))
        h.rotation_euler = (deg(90), 0, 0); C.assign(h, alu)
    C.empty("ANCHOR_Panci_Grip", coll, loc=(-0.45, 0, 0.1), parent=pg)
    st = C.prim("cyl", "PEMUKUL_Stick", coll, parent=r, vertices=8, radius=0.012, depth=0.35, location=(-0.2, 0, 0.012))
    st.rotation_euler = (deg(90), 0, 0); C.assign(st, wood)
    C.empty("ANCHOR_Pemukul_Grip", coll, loc=(-0.2, -0.14, 0.012), parent=r)
    # tampah
    tp = C.prim("cyl", "TAMPAH_Disc", coll, vertices=40, radius=0.3, depth=0.015, location=(0.25, 0, 0.3))
    C.assign(tp, bamboo)
    tr = C.prim("torus", "TAMPAH_Rim", coll, major_radius=0.3, minor_radius=0.014, location=(0.25, 0, 0.3))
    C.assign(tr, rim)
    C.keep_parent(tr, tp)  # parent while both are flat, then tilt the disc so the rim follows
    tp.rotation_euler = (deg(80), 0, 0); C.keep_parent(tp, r)
    C.empty("ANCHOR_Tampah_Grip", coll, loc=(0.25, 0, 0.02), parent=r)
    # senter
    sg = C.empty("SENTER_Group", coll, loc=(0.8, 0, 0.03), parent=r)
    body = C.prim("cyl", "SENTER_Body", coll, parent=sg, vertices=12, radius=0.022, depth=0.16, location=(0.8, 0, 0.03))
    body.rotation_euler = (deg(-90), 0, 0); C.assign(body, black)
    head = C.prim("cone", "SENTER_Head", coll, parent=sg, vertices=12, radius1=0.022, radius2=0.035, depth=0.05, location=(0.8, 0.1, 0.03))
    head.rotation_euler = (deg(-90), 0, 0); C.assign(head, black)
    ln = C.prim("cyl", "SENTER_Lens", coll, parent=sg, vertices=16, radius=0.032, depth=0.004, location=(0.8, 0.127, 0.03))
    ln.rotation_euler = (deg(-90), 0, 0); C.assign(ln, lens)
    ld = bpy.data.lights.new("SENTER_Beam", "SPOT"); ld.energy = 25; ld.spot_size = deg(32); ld.spot_blend = 0.35
    ld.color = (1, 0.93, 0.78); ld.shadow_soft_size = 0.02
    lo = bpy.data.objects.new("SENTER_Beam", ld); coll.objects.link(lo); lo.parent = sg
    lo.location = (0.8, 0.13, 0.03); lo.rotation_euler = (deg(-90), 0, 0)
    C.prop(r, "senter_power", 1.0, "0 = mati, 1 = nyala (beam + lensa)", 0.0, 2.0)
    C.drive(ld, "energy", None, r, "senter_power", "25*var")
    C.drive(lens.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, r, "senter_power", "6*var")
    C.empty("ANCHOR_Senter_Grip", coll, loc=(0.8, -0.03, 0.03), parent=sg)
    C.stats(coll)
    C.save(A / "PROP_panci_tampah.blend")


if __name__ == "__main__":
    which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    jobs = {"aren": build_aren, "banana": build_banana, "bush": build_bush, "sandals": build_sandals, "search": build_search_props}
    for k, fn in jobs.items():
        if "all" in which or k in which:
            fn()
