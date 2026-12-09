"""Dressed sets for 'Teror Pocong Ketuk Pintu' (Blender 5.2, Eevee, clay/stylized, meters, Z up).

  SET_gang       -> assets/SET_gang.blend       kampung alley at night (Padalarang/Ngamprah-style, generic, no real
                    address): concrete path + drains, two rows of dressed houses (plaster, tile dado, wooden doors with
                    hinge pivots, louvre 'nako' windows with frosted slats + bars, tile eaves, porch bulbs), electric poles
                    with sagging cables + street lamp, potted plants; alley mouth plaza (y < -10) for the pos ronda.
                    Hero house A: door centred at (1.35, 0) facing -X (alley). Anchors: ANCHOR_DoorA_Outside,
                    ANCHOR_PosRonda, ANCHOR_AlleyView.
  SET_ruangtamu  -> assets/SET_ruangtamu.blend  living room INSIDE house A: front wall with a frosted louvre window and a
                    door with a frosted top panel (translucent: a figure outside lit by the porch bulb throws a soft
                    silhouette on the glass), curtains, ceramic tile floor, dado, sofa set, coffee table, wall clock,
                    frames, TV cabinet, rug. Outside strip with porch bulb (DO_ porch light) for silhouette shots.
                    Anchors: ANCHOR_WindowCenter, ANCHOR_SofaSeat, ANCHOR_CurtainPeek.
  SET_ruangbina  -> assets/SET_ruangbina.blend  generic office room for the 'pembinaan' (NO police logo, flag or insignia):
                    desk + chair, monitor, folders, blank nameplate, a row of folding chairs, filing cabinet, notice
                    board with blank sheets, window with blinds, ceiling light panels, dispenser, plant, door.
                    Anchors: ANCHOR_DeskChair, ANCHOR_RowChair0..5.
Usage: blender -b --python scripts/build_sets.py -- gang|ruangtamu|ruangbina"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
import pk_build as C

deg = math.radians
WHICH = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "gang"
rnd = random.Random(5)


# ================================================================ materials
def plaster(name, color, scale=6.0):
    m = C.principled(name, color, rough=0.85)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, 0))
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-700, 0), Scale=scale, Detail=6.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = C.ramp(nt, [(0.35, tuple(c * 0.86 for c in color)), (0.7, color)], loc=(-480, 100))
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    n2 = C.node(nt, "ShaderNodeTexNoise", loc=(-700, -250), Scale=70.0, Detail=3.0)
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    bp = C.node(nt, "ShaderNodeBump", loc=(-300, -250), Strength=0.12, Distance=0.01)
    nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def tiles(name, c1, c2, mortar=(0.5, 0.5, 0.48), size=0.4, rough=0.35, coord="Object"):
    m = C.principled(name, c1, rough=rough)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-1000, 0))
    br = C.node(nt, "ShaderNodeTexBrick", loc=(-750, 0), Scale=1.0 / size, **{"Mortar Size": 0.012, "Mortar Smooth": 0.1})
    br.offset = 0.0
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
    nt.links.new(tc.outputs[coord], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    inv = C.node(nt, "ShaderNodeMath", loc=(-500, -250)); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs["Fac"], inv.inputs[1])
    bp = C.node(nt, "ShaderNodeBump", loc=(-300, -250), Strength=0.25, Distance=0.004)
    nt.links.new(inv.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def concrete(name, color=(0.42, 0.41, 0.39), panel=1.0):
    return tiles(name, color, tuple(c * 0.93 for c in color), mortar=tuple(c * 0.55 for c in color), size=panel, rough=0.9)


def genteng(name, color=(0.42, 0.16, 0.08)):
    m = C.principled(name, color, rough=0.7)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, 0))
    wv = C.node(nt, "ShaderNodeTexWave", loc=(-700, 0), Scale=9.0, Distortion=0.3)
    wv.bands_direction = "X"
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    w2 = C.node(nt, "ShaderNodeTexWave", loc=(-700, -250), Scale=4.0); w2.bands_direction = "Y"; w2.wave_profile = "SAW"
    nt.links.new(tc.outputs["Object"], w2.inputs["Vector"])
    mx = C.node(nt, "ShaderNodeMath", loc=(-480, -100)); mx.operation = "ADD"
    nt.links.new(wv.outputs["Fac"], mx.inputs[0]); nt.links.new(w2.outputs["Fac"], mx.inputs[1])
    bp = C.node(nt, "ShaderNodeBump", loc=(-300, -150), Strength=0.6, Distance=0.03)
    nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    r = C.ramp(nt, [(0.0, tuple(c * 0.6 for c in color)), (1.0, color)], loc=(-480, 200))
    nt.links.new(wv.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return m


def frosted(name, tint=(0.85, 0.88, 0.9)):
    """Kaca es: translucent (receives light/shadow from behind) mixed with a soft glossy front."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    tr = C.node(nt, "ShaderNodeBsdfTranslucent", loc=(-400, 150)); tr.inputs["Color"].default_value = (*tint, 1)
    gl = C.node(nt, "ShaderNodeBsdfPrincipled", loc=(-400, -150))
    gl.inputs["Base Color"].default_value = (*[c * 0.25 for c in tint], 1); gl.inputs["Roughness"].default_value = 0.28
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, -300))
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-700, -300), Scale=180.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = C.node(nt, "ShaderNodeBump", loc=(-600, -350), Strength=0.35); nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], gl.inputs["Normal"])
    mix = C.node(nt, "ShaderNodeMixShader", loc=(-150, 0)); mix.inputs[0].default_value = 0.35
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*tint, 1)
    return m


M = {}


def attach(o, parent):
    """Parent with the object's current location/rotation interpreted in the PARENT's local frame."""
    loc, rot = o.location.copy(), o.rotation_euler.copy()
    o.parent = parent; o.matrix_parent_inverse.identity()
    o.location, o.rotation_euler = loc, rot
    return o


def base_mats():
    M["wood"] = C.wood("MAT_Wood", (0.30, 0.17, 0.09))
    M["wood_dark"] = C.wood("MAT_WoodDark", (0.16, 0.09, 0.05))
    M["door_green"] = C.wood("MAT_DoorGreen", (0.10, 0.22, 0.18), scale=10.0)
    M["door_brown"] = C.wood("MAT_DoorBrown", (0.28, 0.14, 0.07), scale=10.0)
    M["iron"] = C.principled("MAT_Iron", (0.03, 0.03, 0.035), rough=0.45, metal=0.8)
    M["alu"] = C.principled("MAT_Alu", (0.55, 0.56, 0.58), rough=0.35, metal=0.9)
    M["frost"] = frosted("MAT_FrostedGlass")
    M["concrete"] = concrete("MAT_Concrete")
    M["curb"] = concrete("MAT_Curb", (0.5, 0.49, 0.46), panel=0.5)
    M["drain"] = C.principled("MAT_DrainDark", (0.02, 0.022, 0.02), rough=0.3)
    M["genteng"] = genteng("MAT_Genteng")
    M["fascia"] = C.principled("MAT_Fascia", (0.85, 0.84, 0.8), rough=0.7)
    M["bulb"] = C.principled("MAT_BulbWarm", (1, 0.85, 0.6), rough=0.3, emit=(1.0, 0.72, 0.42), emit_strength=2.5)
    M["pot"] = C.clay("MAT_PotClay", (0.45, 0.2, 0.1), rough=0.8)
    M["leaf"] = C.clay("MAT_Leaf", (0.08, 0.25, 0.08), rough=0.6, bump=0.05)
    M["leaf2"] = C.clay("MAT_Leaf2", (0.18, 0.35, 0.08), rough=0.6, bump=0.05)
    M["pole"] = concrete("MAT_PoleConcrete", (0.55, 0.55, 0.53), panel=0.7)
    M["cable"] = C.principled("MAT_Cable", (0.01, 0.01, 0.01), rough=0.5)
    M["dado"] = tiles("MAT_DadoTile", (0.62, 0.55, 0.46), (0.58, 0.51, 0.43), mortar=(0.35, 0.33, 0.3), size=0.2)
    M["floor_tile"] = tiles("MAT_FloorTile", (0.78, 0.76, 0.7), (0.74, 0.72, 0.66), mortar=(0.45, 0.43, 0.4), size=0.4, rough=0.25)
    M["fabric_red"] = C.clay("MAT_CushionRed", (0.45, 0.1, 0.08), rough=0.8, bump=0.06, scale=90)
    M["fabric_cream"] = C.clay("MAT_CurtainCream", (0.75, 0.66, 0.48), rough=0.85, bump=0.04, scale=60)
    M["rug"] = C.clay("MAT_Rug", (0.32, 0.12, 0.12), rough=0.95, bump=0.15, scale=200)
    M["black"] = C.principled("MAT_BlackPlastic", (0.015, 0.015, 0.017), rough=0.35)
    M["white_plastic"] = C.principled("MAT_WhitePlastic", (0.82, 0.82, 0.8), rough=0.4)
    M["paper"] = C.principled("MAT_Paper", (0.9, 0.88, 0.82), rough=0.9)


def cube(name, coll, size, loc, mat, rot=(0, 0, 0), bev=0.0, parent=None):
    o = C.prim("cube", name, coll, size=1.0, location=loc, rotation=rot)
    o.scale = size; C.apply_scale(o)
    if bev:
        C.bevel(o, bev, 2)
    C.assign(o, mat)
    if parent:
        attach(o, parent)
    return o


def cyl(name, coll, r, depth, loc, mat, rot=(0, 0, 0), verts=24, parent=None):
    o = C.prim("cyl", name, coll, vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    C.assign(o, mat)
    if parent:
        attach(o, parent)
    return o


def boolean_cut(obj, cutters):
    for c in cutters:
        md = obj.modifiers.new("Cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = c; md.solver = "EXACT"
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(c, do_unlink=True)


def point_light(name, coll, loc, energy, color=(1.0, 0.72, 0.45), radius=0.05, parent=None):
    ld = bpy.data.lights.new(name, "POINT"); ld.energy, ld.color = energy, color
    ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); coll.objects.link(o); o.location = loc
    if parent:
        attach(o, parent)
    return o


def spot_light(name, coll, loc, target, energy, angle=110, color=(1.0, 0.74, 0.45), radius=0.08):
    ld = bpy.data.lights.new(name, "SPOT"); ld.energy, ld.color = energy, color
    ld.spot_size = deg(angle); ld.spot_blend = 0.6; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); coll.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# ================================================================ reusable pieces (local frame: facade in XZ plane,
# outside = -Y, wall thickness along +Y; the caller rotates/places the parent empty)
def door(coll, pid, w, h, mat, parent, frosted_top=False, open_inward=True):
    """Door in the wall's local frame: centred on x=0, bottom z=0, outside face at y=0. Hinge at -x edge.
    Leaf children of DOOR_<pid>_Pivot (rotate Z to open)."""
    fr_t = 0.06
    cube(f"DOOR_{pid}_FrameL", coll, (fr_t, 0.16, h + fr_t), (-w / 2 - fr_t / 2, 0.06, (h + fr_t) / 2), M["wood_dark"], bev=0.006, parent=parent)
    cube(f"DOOR_{pid}_FrameR", coll, (fr_t, 0.16, h + fr_t), (w / 2 + fr_t / 2, 0.06, (h + fr_t) / 2), M["wood_dark"], bev=0.006, parent=parent)
    cube(f"DOOR_{pid}_FrameTop", coll, (w + 2 * fr_t, 0.16, fr_t), (0, 0.06, h + fr_t / 2), M["wood_dark"], bev=0.006, parent=parent)
    piv = C.empty(f"DOOR_{pid}_Pivot", coll, loc=(-w / 2, 0.06, 0), size=0.15)
    attach(piv, parent)
    X = w / 2                                    # door-local x -> pivot-local x (+w/2), y 0.06 -> 0
    leaf = cube(f"DOOR_{pid}_Leaf", coll, (w - 0.01, 0.045, h - 0.01), (X, 0, h / 2), mat, bev=0.004, parent=piv)
    rows = [(0.18, 0.62), (0.9, 0.55)] if frosted_top else [(0.18, 0.75), (1.05, 0.75)]
    for i, (z0, ph) in enumerate(rows):
        cube(f"DOOR_{pid}_Panel{i}", coll, (w - 0.22, 0.012, ph), (X, -0.028, z0 + ph / 2), mat, bev=0.004, parent=piv)
    if frosted_top:
        gz, gh = h - 0.32, 0.42
        cut = C.prim("cube", "_cut", coll, size=1.0); cut.scale = (w - 0.26, 0.3, gh); C.apply_scale(cut)
        attach(cut, piv); cut.location = (X, 0, gz)
        bpy.context.view_layer.update()
        boolean_cut(leaf, [cut])
        cube(f"DOOR_{pid}_Glass", coll, (w - 0.25, 0.01, gh + 0.01), (X, 0, gz), M["frost"], parent=piv)
    for nm, dy in (("Knob", -0.05), ("KnobIn", 0.05)):
        kn = C.prim("sphere", f"DOOR_{pid}_{nm}", coll, segments=16, ring_count=8, radius=0.028, location=(X + w / 2 - 0.09, dy, 1.0))
        C.assign(kn, M["alu"]); attach(kn, piv)
    return piv


def nako_window(coll, pid, w, h, z0, parent, bars=True):
    fr = 0.05
    for nm, sz, lc in (("L", (fr, 0.14, h), (-w / 2 + fr / 2, 0.06, z0 + h / 2)), ("R", (fr, 0.14, h), (w / 2 - fr / 2, 0.06, z0 + h / 2)),
                       ("T", (w, 0.14, fr), (0, 0.06, z0 + h - fr / 2)), ("B", (w + 0.08, 0.2, fr * 1.2), (0, 0.04, z0 + fr * 0.6))):
        cube(f"WIN_{pid}_Frame{nm}", coll, sz, lc, M["wood_dark"], bev=0.005, parent=parent)
    mid = cube(f"WIN_{pid}_Mullion", coll, (0.035, 0.12, h - 2 * fr), (0, 0.06, z0 + h / 2), M["wood_dark"], parent=parent)
    n = int((h - 2 * fr) / 0.1)
    for side in (-1, 1):
        for i in range(n):
            z = z0 + fr + 0.05 + i * (h - 2 * fr) / n
            cube(f"WIN_{pid}_Slat{side}_{i}", coll, (w / 2 - fr - 0.03, 0.006, 0.095), ((w / 4) * side, 0.06, z),
                 M["frost"], rot=(deg(-14), 0, 0), parent=parent)
        cube(f"WIN_{pid}_Clip{side}", coll, (0.012, 0.03, h - 2 * fr), ((w / 2 - fr - 0.01) * side, 0.06, z0 + h / 2), M["alu"], parent=parent)
    if bars:
        nb = int(w / 0.12)
        for i in range(nb + 1):
            x = -w / 2 + 0.06 + i * (w - 0.12) / nb
            cyl(f"WIN_{pid}_Bar{i}", coll, 0.009, h - 0.06, (x, -0.03, z0 + h / 2), M["iron"], verts=10, parent=parent)
        for zz in (z0 + 0.12, z0 + h - 0.12):
            cube(f"WIN_{pid}_BarH{zz:.2f}", coll, (w - 0.06, 0.012, 0.018), (0, -0.03, zz), M["iron"], parent=parent)


def porch_bulb(coll, pid, loc, parent, energy=18.0):
    br = cube(f"LAMP_{pid}_Bracket", coll, (0.05, 0.14, 0.04), (loc[0], loc[1] - 0.07, loc[2] + 0.06), M["white_plastic"], bev=0.01, parent=parent)
    so = cyl(f"LAMP_{pid}_Socket", coll, 0.022, 0.05, (loc[0], loc[1] - 0.13, loc[2] + 0.025), M["white_plastic"], parent=parent)
    bl = C.prim("sphere", f"LAMP_{pid}_Bulb", coll, segments=20, ring_count=10, radius=0.035, location=(loc[0], loc[1] - 0.13, loc[2] - 0.02))
    C.assign(bl, M["bulb"]); bl.visible_shadow = False; attach(bl, parent)
    li = point_light(f"LIGHT_Porch_{pid}", coll, (loc[0], loc[1] - 0.15, loc[2] - 0.05), energy, parent=parent)
    return li


def plant(coll, pid, loc, s=1.0, parent=None):
    p = cyl(f"PLANT_{pid}_Pot", coll, 0.13 * s, 0.24 * s, (loc[0], loc[1], loc[2] + 0.12 * s), M["pot"], verts=20)
    C.bevel(p, 0.01, 2)
    rim = C.prim("torus", f"PLANT_{pid}_Rim", coll, major_radius=0.135 * s, minor_radius=0.018 * s, location=(loc[0], loc[1], loc[2] + 0.24 * s))
    C.assign(rim, M["pot"])
    parts = []
    for i in range(7):
        a = i / 7 * math.tau + rnd.random()
        r = 0.07 * s
        parts.append(("ell", (loc[0] + math.cos(a) * r, loc[1] + math.sin(a) * r, loc[2] + (0.34 + 0.1 * rnd.random()) * s),
                      (0.09 * s, 0.05 * s, 0.13 * s), (deg(rnd.uniform(-35, 35)), deg(rnd.uniform(-35, 35)), a)))
    leaves = C.fuse(f"PLANT_{pid}_Leaves", coll, parts, voxel=0.01 * s, smooth_iter=6)
    C.assign(leaves, M["leaf"] if rnd.random() > 0.5 else M["leaf2"])
    if parent:
        for o in (p, rim, leaves):
            attach(o, parent)


# ================================================================ SET_gang
def build_gang():
    col = C.collection("SET_gang")
    ALLEY, DRAIN = 1.1, 0.25
    FACE_X = ALLEY + DRAIN                # facade outer face distance from centreline
    # ground: alley path + drains + plaza at the mouth
    g = cube("GANG_Path", col, (2 * ALLEY, 26, 0.12), (0, 2, -0.06), M["concrete"])
    for s in (1, -1):
        cube(f"GANG_DrainBed.{s}", col, (DRAIN, 26, 0.05), (s * (ALLEY + DRAIN / 2), 2, -0.32), M["drain"])
        cube(f"GANG_DrainWall.{s}", col, (0.06, 26, 0.36), (s * (ALLEY + 0.03), 2, -0.14), M["curb"], bev=0.01)
        for i in range(26):
            if rnd.random() < 0.45:
                cube(f"GANG_DrainCover.{s}.{i}", col, (DRAIN - 0.02, 0.48, 0.05), (s * (ALLEY + DRAIN / 2), -10.7 + i * 1.0, -0.02), M["curb"], bev=0.008)
    cube("GANG_Plaza", col, (12, 8, 0.12), (0, -15, -0.06), M["concrete"])
    cube("GANG_Asphalt", col, (40, 8, 0.1), (0, -23, -0.08), C.principled("MAT_Asphalt", (0.05, 0.05, 0.055), rough=0.8))
    PAL = [(0.78, 0.74, 0.6), (0.62, 0.72, 0.62), (0.82, 0.62, 0.5), (0.66, 0.72, 0.8), (0.8, 0.78, 0.72), (0.74, 0.64, 0.74)]
    wall_mats = [plaster(f"MAT_Plaster{i}", c) for i, c in enumerate(PAL)]

    def house(hid, side, y0, L, k, door_off, win_off, hero=False, porch=True, door_mat=None, H=3.0):
        """side +1: house on +X, facade faces -X. Local frame of the empty: facade along local X, outside -Y."""
        e = C.empty(f"HOUSE_{hid}", col, loc=(side * FACE_X, y0 + L / 2, 0), size=0.3)
        e.rotation_euler = (0, 0, deg(-90) if side > 0 else deg(90))
        bpy.context.view_layer.update()
        wall = C.prim("cube", f"HOUSE_{hid}_Wall", col, size=1.0, location=(0, 0, 0))
        wall.scale = (L, 0.2, H); C.apply_scale(wall)
        wall.location = (0, 0.1, H / 2)
        attach(wall, e); wall.location = (0, 0.1, H / 2)
        bpy.context.view_layer.update()
        DW, DH = (0.9, 2.1)
        WW, WH, WZ = (1.2, 1.1, 0.95)
        cutters = []
        for (cx, cw, cz, ch) in ((door_off, DW, 0.0, DH), (win_off, WW, WZ, WH)):
            c = C.prim("cube", "_cut", col, size=1.0); c.scale = (cw, 0.6, ch); C.apply_scale(c)
            c.parent = e; c.location = (cx, 0.1, cz + ch / 2)
            cutters.append(c)
        bpy.context.view_layer.update()
        boolean_cut(wall, cutters)
        C.bevel(wall, 0.01, 2)
        C.assign(wall, wall_mats[k % len(wall_mats)])
        # tile dado on the facade (with gaps for the door)
        dado_h = 0.85
        segs = sorted([(-L / 2, door_off - DW / 2 - 0.06), (door_off + DW / 2 + 0.06, L / 2)])
        for i, (a, b) in enumerate(segs):
            if b - a > 0.05:
                d = cube(f"HOUSE_{hid}_Dado{i}", col, (b - a, 0.012, dado_h), (0, 0, 0), M["dado"])
                d.parent = e; d.location = ((a + b) / 2, -0.006, dado_h / 2)
        door_root = C.empty(f"HOUSE_{hid}_DoorRoot", col, size=0.1); door_root.parent = e; door_root.location = (door_off, 0, 0)
        bpy.context.view_layer.update()
        door(col, hid, DW, DH, door_mat or (M["door_green"] if k % 2 else M["door_brown"]), door_root, frosted_top=hero or k % 3 == 0)
        win_root = C.empty(f"HOUSE_{hid}_WinRoot", col, size=0.1); win_root.parent = e; win_root.location = (win_off, 0, 0)
        bpy.context.view_layer.update()
        nako_window(col, hid, WW, WH, WZ, win_root)
        # step + eave
        st = cube(f"HOUSE_{hid}_Step", col, (DW + 0.5, 0.35, 0.12), (0, 0, 0), M["curb"], bev=0.01)
        st.parent = e; st.location = (door_off, -0.12, 0.06)
        ev = cube(f"HOUSE_{hid}_Eave", col, (L + 0.02, 0.75, 0.04), (0, 0, 0), M["genteng"])
        ev.parent = e; ev.location = (0, -0.3, H + 0.12); ev.rotation_euler = (deg(-18), 0, 0)
        fa = cube(f"HOUSE_{hid}_Fascia", col, (L + 0.02, 0.025, 0.16), (0, 0, 0), M["fascia"])
        fa.parent = e; fa.location = (0, -0.66, H + 0.03)
        roof = cube(f"HOUSE_{hid}_Roof", col, (L + 0.02, 4.0, 0.05), (0, 0, 0), M["genteng"])
        roof.parent = e; roof.location = (0, 1.8, H + 0.65); roof.rotation_euler = (deg(-18), 0, 0)
        for sx in (-1, 1):                               # side walls so the end houses read as solid blocks
            sw = cube(f"HOUSE_{hid}_Side{sx}", col, (0.2, 4.2, H), (0, 0, 0), wall_mats[k % len(wall_mats)])
            sw.parent = e; sw.location = (sx * (L / 2 - 0.1), 2.1, H / 2)
        if porch:
            lr = C.empty(f"HOUSE_{hid}_LampRoot", col, size=0.05); lr.parent = e; lr.location = (door_off + DW / 2 + 0.25, 0, 2.35)
            bpy.context.view_layer.update()
            porch_bulb(col, hid, (0, 0, 0), lr, energy=40.0 if hero else 22.0)
        if rnd.random() < 0.7:
            pr = C.empty(f"HOUSE_{hid}_PlantRoot", col, size=0.05); pr.parent = e
            pr.location = (door_off - DW / 2 - 0.35 if door_off > win_off else door_off + DW / 2 + 0.35, -0.2, 0)
            bpy.context.view_layer.update()
            plant(col, hid, (0, 0, 0), s=rnd.uniform(0.8, 1.15), parent=pr)
        return e

    k = 0
    for hid, side, y0, door_off, win_off, hero in (
            ("R1", 1, -10, -0.9, 0.8, False), ("R2", 1, -6, 0.9, -0.8, False), ("A", 1, -2, 0.0, 1.25, True),
            ("R4", 1, 2, -0.9, 0.9, False), ("R5", 1, 6, 0.9, -0.8, False), ("R6", 1, 10, -0.8, 0.9, False),
            ("L1", -1, -9, 0.9, -0.8, False), ("L2", -1, -5, -0.9, 0.8, False), ("L3", -1, -1, 0.9, -0.9, False),
            ("L4", -1, 3, -0.8, 0.9, False), ("L5", -1, 7, 0.9, -0.8, False), ("L6", -1, 11, -0.9, 0.8, False)):
        house(hid, side, y0, 4.0, k, door_off, win_off, hero=hero, door_mat=M["door_brown"] if hero else None)
        k += 1
    # end wall of the alley + mosque dome silhouette far away
    cube("GANG_EndWall", col, (2 * FACE_X + 0.4, 0.25, 2.6), (0, 14.2, 1.3), wall_mats[4], bev=0.01)
    dome_m = C.principled("MAT_FarDome", (0.12, 0.16, 0.14), rough=0.6)
    d = C.prim("sphere", "GANG_FarDome", col, segments=32, ring_count=16, radius=2.2, location=(1.5, 30, 6.5)); C.assign(d, dome_m)
    cube("GANG_FarDomeBase", col, (5, 4, 6.5), (1.5, 30, 3.25), dome_m)
    cyl("GANG_FarMinaret", col, 0.45, 13, (-4, 29, 6.5), dome_m, verts=12)
    # electric poles, cables, street lamp
    poles = [(-1.3, -8.0), (-1.3, 4.5), (-1.3, 13.0)]
    for i, (x, y) in enumerate(poles):
        p = C.prim("cone", f"POLE_{i}", col, vertices=16, radius1=0.13, radius2=0.08, depth=7.5, location=(x, y, 3.75)); C.assign(p, M["pole"])
        cube(f"POLE_{i}_Arm", col, (1.2, 0.08, 0.08), (x + 0.3, y, 7.0), M["iron"])
        for dx in (-0.2, 0.3, 0.8):
            cyl(f"POLE_{i}_Insul{dx}", col, 0.025, 0.08, (x + dx, y, 7.08), M["white_plastic"], verts=8)

    def cable(name, a, b, sag=0.35, r=0.008):
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2
        sp = cu.splines.new("POLY"); n = 16; sp.points.add(n)
        for j in range(n + 1):
            t = j / n
            p = Vector(a).lerp(Vector(b), t); p.z -= sag * 4 * t * (1 - t)
            sp.points[j].co = (*p, 1)
        o = bpy.data.objects.new(name, cu); col.objects.link(o); cu.materials.append(M["cable"])
        return o

    for i in range(len(poles) - 1):
        for dx in (-0.2, 0.3, 0.8):
            cable(f"CABLE_{i}_{dx}", (poles[i][0] + dx, poles[i][1], 7.1), (poles[i + 1][0] + dx, poles[i + 1][1], 7.1), sag=0.45)
    for hy in (-4.0, 0.6, 8.0):                    # service drops into the houses on +X
        cable(f"CABLE_drop_{hy}", (-1.0, poles[1][1] if abs(hy - poles[1][1]) < 6 else poles[0][1], 6.9), (FACE_X + 0.05, hy, 3.4), sag=0.6, r=0.005)
    # street lamp on pole 1 (arm over the alley)
    lx, ly = poles[1]
    cube("STREETLAMP_Arm", col, (1.3, 0.05, 0.05), (lx + 0.65, ly, 5.2), M["iron"], rot=(0, deg(-8), 0))
    kap = C.prim("cone", "STREETLAMP_Shade", col, vertices=24, radius1=0.2, radius2=0.05, depth=0.12, location=(lx + 1.3, ly, 5.08))
    C.assign(kap, M["iron"])
    sb = C.prim("sphere", "STREETLAMP_Bulb", col, segments=16, ring_count=8, radius=0.05, location=(lx + 1.3, ly, 5.0))
    C.assign(sb, M["bulb"]); sb.visible_shadow = False
    spot_light("LIGHT_StreetLamp", col, (lx + 1.3, ly, 4.95), (lx + 1.3, ly + 0.3, 0), 900, angle=125)
    # world + moon
    w = bpy.data.worlds.new("WORLD_GangNight")
    if w.node_tree is None:
        w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.012, 0.018, 0.04, 1); bg.inputs["Strength"].default_value = 1.4
    sd = bpy.data.lights.new("LIGHT_Moon", "SUN"); sd.energy = 0.6; sd.color = (0.55, 0.65, 1.0); sd.angle = deg(3)
    so = bpy.data.objects.new("LIGHT_Moon", sd); col.objects.link(so); so.rotation_euler = (deg(55), deg(-20), deg(-30))
    # anchors
    C.empty("ANCHOR_DoorA_Outside", col, loc=(FACE_X - 0.45, 0.0, 0.0), size=0.25)
    C.empty("ANCHOR_AlleyView", col, loc=(0.0, -6.0, 1.45), size=0.25)
    C.empty("ANCHOR_PosRonda", col, loc=(-3.2, -13.5, 0.0), size=0.4)
    C.stats(col)
    return col


# ================================================================ SET_ruangtamu (inside house A)
def build_ruangtamu():
    col = C.collection("SET_ruangtamu")
    RW, RD, RH = 4.2, 3.8, 2.8                     # x width, y depth, height; front wall (window+door) at y = -RD/2
    Y0 = -RD / 2
    wall_m = plaster("MAT_RT_Wall", (0.7, 0.76, 0.66))
    cube("RT_Floor", col, (RW, RD, 0.05), (0, 0, -0.025), M["floor_tile"])
    cube("RT_Ceiling", col, (RW, RD, 0.05), (0, 0, RH + 0.025), plaster("MAT_RT_Ceiling", (0.82, 0.82, 0.78)))
    front = C.prim("cube", "RT_WallFront", col, size=1.0); front.scale = (RW, 0.2, RH); C.apply_scale(front)
    front.location = (0, Y0 - 0.1, RH / 2)
    DX, DW, DH = -1.1, 0.9, 2.1
    WX, WW, WH, WZ = 0.75, 1.3, 1.15, 0.95
    cs = []
    for (cx, cw, cz, ch) in ((DX, DW, 0, DH), (WX, WW, WZ, WH)):
        c = C.prim("cube", "_cut", col, size=1.0); c.scale = (cw, 0.6, ch); C.apply_scale(c); c.location = (cx, Y0 - 0.1, cz + ch / 2); cs.append(c)
    boolean_cut(front, cs); C.assign(front, wall_m)
    for nm, sz, lc in (("Back", (RW, 0.2, RH), (0, -Y0 + 0.1, RH / 2)), ("L", (0.2, RD, RH), (-RW / 2 - 0.1, 0, RH / 2)),
                       ("R", (0.2, RD, RH), (RW / 2 + 0.1, 0, RH / 2))):
        cube(f"RT_Wall{nm}", col, sz, lc, wall_m)
    # dado + baseboard on side/back walls (inside faces)
    for nm, sz, lc in (("Back", (RW, 0.015, 1.0), (0, -Y0 - 0.008, 0.5)), ("L", (0.015, RD, 1.0), (-RW / 2 + 0.008, 0, 0.5)),
                       ("R", (0.015, RD, 1.0), (RW / 2 - 0.008, 0, 0.5))):
        cube(f"RT_Dado{nm}", col, sz, lc, M["dado"])
    for nm, sz, lc in (("Back", (RW, 0.03, 0.08), (0, -Y0 - 0.02, 1.04)), ("L", (0.03, RD, 0.08), (-RW / 2 + 0.02, 0, 1.04)),
                       ("R", (0.03, RD, 0.08), (RW / 2 - 0.02, 0, 1.04))):
        cube(f"RT_DadoRail{nm}", col, sz, lc, M["wood_dark"], bev=0.006)
    # front wall openings: frosted louvre window (inside view) + door with frosted top panel. The window/door builders
    # use 'outside = -Y' which matches this front wall.
    wr = C.empty("RT_WinRoot", col, loc=(WX, Y0 - 0.2, 0), size=0.1)
    nako_window(col, "RT", WW, WH, WZ, wr, bars=True)
    dr = C.empty("RT_DoorRoot", col, loc=(DX, Y0 - 0.2, 0), size=0.1)
    door(col, "RT", DW, DH, M["door_brown"], dr, frosted_top=True)
    # curtains (two clay panels with folds) on a rod, slightly open in the middle
    rod = cyl("RT_CurtainRod", col, 0.012, WW + 0.5, (WX, Y0 + 0.08, WZ + WH + 0.12), M["alu"], rot=(0, deg(90), 0), verts=12)
    for s in (-1, 1):
        cw = 0.5
        cu = C.prim("plane", f"RT_Curtain.{s}", col, size=1.0, location=(WX + s * (WW / 2 - cw / 2 + 0.18), Y0 + 0.1, WZ + WH / 2 - 0.05),
                    rotation=(deg(90), 0, 0))
        cu.scale = (cw, WH + 0.35, 1); C.apply_scale(cu)
        C.subdivide_long_edges(cu, "x", 40); C.subdivide_long_edges(cu, "z", 12)
        for v in cu.data.vertices:
            v.co.y += 0.035 * math.sin(v.co.x * 48) * (0.6 + 0.4 * (0.5 - v.co.z / (WH + 0.35)))
        so = cu.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.012
        C.subsurf(cu, 1); C.set_smooth(cu); C.assign(cu, M["fabric_cream"])
    # sofa set: long bench + two arm chairs (wood frame + red cushions) around a coffee table
    def chair(cid, loc, rotz, seats=1):
        e = C.empty(f"SOFA_{cid}", col, loc=loc, size=0.2); e.rotation_euler = (0, 0, deg(rotz))
        bpy.context.view_layer.update()
        L = 0.62 * seats
        for (nm, sz, lc, mt) in (("Seat", (L, 0.55, 0.08), (0, 0, 0.42), M["wood"]), ("Back", (L, 0.06, 0.5), (0, 0.26, 0.72), M["wood"]),
                                 ("ArmL", (0.06, 0.55, 0.08), (-L / 2 - 0.03, 0, 0.64), M["wood"]), ("ArmR", (0.06, 0.55, 0.08), (L / 2 + 0.03, 0, 0.64), M["wood"])):
            o = cube(f"SOFA_{cid}_{nm}", col, sz, (0, 0, 0), mt, bev=0.01); o.parent = e; o.location = lc
        for (x, y) in ((-L / 2, -0.24), (L / 2, -0.24), (-L / 2, 0.24), (L / 2, 0.24)):
            leg = cube(f"SOFA_{cid}_Leg{x:.2f}{y}", col, (0.05, 0.05, 0.42), (0, 0, 0), M["wood_dark"]); leg.parent = e; leg.location = (x, y, 0.21)
            if y > 0:
                post = cube(f"SOFA_{cid}_Post{x:.2f}", col, (0.05, 0.05, 0.25), (0, 0, 0), M["wood_dark"]); post.parent = e; post.location = (x, y, 0.62)
        for i in range(seats):
            cu = cube(f"SOFA_{cid}_Cushion{i}", col, (0.58, 0.5, 0.1), (0, 0, 0), M["fabric_red"], bev=0.04); cu.parent = e
            cu.location = (-L / 2 + 0.31 + i * 0.62, -0.02, 0.51)
            bc = cube(f"SOFA_{cid}_BackCushion{i}", col, (0.56, 0.1, 0.38), (0, 0, 0), M["fabric_red"], bev=0.04); bc.parent = e
            bc.location = (-L / 2 + 0.31 + i * 0.62, 0.2, 0.75)
        return e

    chair("Bench", (0.3, 1.25, 0), 0, seats=3)
    chair("ArmL", (-1.35, 0.45, 0), -90)
    chair("ArmR", (1.75, 0.45, 0), 90)
    C.empty("ANCHOR_SofaSeat", col, loc=(0.3, 1.25, 0.47), size=0.15)
    tb = cube("TABLE_Top", col, (1.1, 0.6, 0.04), (0.3, 0.45, 0.42), C.principled("MAT_GlassTop", (0.05, 0.07, 0.07), rough=0.05, coat=1.0), bev=0.01)
    for x in (-0.22, 0.82):
        for y in (0.2, 0.7):
            cube(f"TABLE_Leg{x}{y}", col, (0.05, 0.05, 0.4), (x, y, 0.2), M["wood_dark"])
    cube("TABLE_Shelf", col, (1.0, 0.5, 0.02), (0.3, 0.45, 0.12), M["wood"])
    for i, x in enumerate((0.05, 0.3)):                     # toples (cookie jars) with red lids
        j = cyl(f"TOPLES_{i}", col, 0.07, 0.16, (x, 0.45, 0.52), C.principled(f"MAT_Toples{i}", (0.8, 0.85, 0.85), rough=0.05, alpha=0.35), verts=24)
        cyl(f"TOPLES_{i}_Lid", col, 0.075, 0.03, (x, 0.45, 0.615), M["fabric_red"], verts=24)
    rug = cube("RT_Rug", col, (2.4, 1.6, 0.012), (0.3, 0.55, 0.006), M["rug"], bev=0.004)
    # TV cabinet + CRT-ish TV against the left wall, wall clock, frames, calendar
    cube("TVCAB_Body", col, (0.45, 1.3, 0.55), (-RW / 2 + 0.25, -0.6, 0.275), M["wood"], bev=0.01)
    tv = cube("TV_Body", col, (0.4, 0.62, 0.45), (-RW / 2 + 0.3, -0.6, 0.78), M["black"], bev=0.03)
    cube("TV_Screen", col, (0.01, 0.52, 0.36), (-RW / 2 + 0.505, -0.6, 0.79), C.principled("MAT_TVScreenOff", (0.02, 0.025, 0.03), rough=0.15, coat=1.0))
    clock = cyl("CLOCK_Body", col, 0.16, 0.04, (0.3, -Y0 - 0.03, 2.15), M["white_plastic"], rot=(deg(90), 0, 0), verts=32)
    cyl("CLOCK_Rim", col, 0.17, 0.03, (0.3, -Y0 - 0.035, 2.15), M["wood_dark"], rot=(deg(90), 0, 0), verts=32)
    for i, ang in enumerate((-60, 30)):
        h = cube(f"CLOCK_Hand{i}", col, (0.012, 0.004, 0.1 + 0.03 * i), (0.3, -Y0 - 0.06, 2.15), M["black"], rot=(0, deg(ang), 0))
    for i, (x, z, w, h) in enumerate(((-1.0, 1.7, 0.5, 0.38), (1.4, 1.75, 0.36, 0.46), (1.0, 1.55, 0.26, 0.2))):
        cube(f"FRAME_{i}", col, (w, 0.025, h), (x, -Y0 - 0.02, z), M["wood_dark"], bev=0.006)
        art = C.principled(f"MAT_FrameArt{i}", [(0.35, 0.45, 0.3), (0.5, 0.35, 0.25), (0.3, 0.35, 0.5)][i], rough=0.8)
        cube(f"FRAME_{i}_Art", col, (w - 0.06, 0.005, h - 0.06), (x, -Y0 - 0.035, z), art)
    # lights: dim ceiling lamp (off by default, energy 0 key-able), night light, porch bulb OUTSIDE the window
    cyl("RT_CeilLamp", col, 0.18, 0.06, (0.3, 0.3, RH - 0.03), M["white_plastic"], verts=24)
    li = bpy.data.lights.new("LIGHT_RT_Ceiling", "AREA"); li.energy = 0.0; li.size = 0.3; li.color = (1, 0.92, 0.8)
    lo = bpy.data.objects.new("LIGHT_RT_Ceiling", li); col.objects.link(lo); lo.location = (0.3, 0.3, RH - 0.08)
    point_light("LIGHT_RT_NightFill", col, (1.6, 1.4, 1.6), 30.0, color=(0.55, 0.62, 1.0), radius=0.5)
    # outside strip: ground + porch bulb + street glow, so a figure outside casts a silhouette on the frosted glass
    out = C.collection("RT_Outside", col)
    cube("RT_Out_Ground", out, (RW + 2, 2.5, 0.1), (0, Y0 - 1.5, -0.05), M["concrete"])
    pb = C.empty("RT_Out_LampRoot", out, loc=(WX - 0.85, Y0 - 0.2, 2.35), size=0.05)
    porch_bulb(out, "RT_Out", (0, 0, 0), pb, energy=25.0)
    spot_light("LIGHT_RT_Out_Street", out, (WX, Y0 - 5.5, 1.9), (WX, Y0, 1.5), 1500, angle=40, radius=0.15)   # backlight -> silhouette on glass
    C.empty("ANCHOR_OutsideWindow", out, loc=(WX, Y0 - 0.75, 0), size=0.2)
    C.empty("ANCHOR_WindowCenter", col, loc=(WX, Y0, WZ + WH / 2), size=0.15)
    C.empty("ANCHOR_CurtainPeek", col, loc=(WX + 0.32, Y0 + 0.35, 0), size=0.15)
    w = bpy.data.worlds.new("WORLD_RTNight")
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.014, 0.03, 1)
    C.stats(col)
    return col


# ================================================================ SET_ruangbina (generic office, no insignia)
def build_ruangbina():
    col = C.collection("SET_ruangbina")
    RW, RD, RH = 5.2, 4.4, 2.9
    Y0 = -RD / 2
    wall_m = plaster("MAT_RB_Wall", (0.8, 0.8, 0.74))
    lower_m = plaster("MAT_RB_WallLow", (0.42, 0.5, 0.46))
    cube("RB_Floor", col, (RW, RD, 0.05), (0, 0, -0.025), tiles("MAT_RB_Floor", (0.62, 0.6, 0.56), (0.58, 0.56, 0.52), size=0.6, rough=0.3))
    cube("RB_Ceiling", col, (RW, RD, 0.05), (0, 0, RH + 0.025), plaster("MAT_RB_Ceil", (0.85, 0.85, 0.82)))
    back = C.prim("cube", "RB_WallBack", col, size=1.0); back.scale = (RW, 0.2, RH); C.apply_scale(back); back.location = (0, -Y0 + 0.1, RH / 2)
    c = C.prim("cube", "_cut", col, size=1.0); c.scale = (1.6, 0.6, 1.3); C.apply_scale(c); c.location = (1.3, -Y0 + 0.1, 1.55)
    boolean_cut(back, [c]); C.assign(back, wall_m)
    for nm, sz, lc in (("L", (0.2, RD, RH), (-RW / 2 - 0.1, 0, RH / 2)), ("R", (0.2, RD, RH), (RW / 2 + 0.1, 0, RH / 2)),
                       ("Front", (RW, 0.2, RH), (0, Y0 - 0.1, RH / 2))):
        cube(f"RB_Wall{nm}", col, sz, lc, wall_m)
    for nm, sz, lc in (("Back", (RW, 0.012, 1.0), (0, -Y0 - 0.006, 0.5)), ("L", (0.012, RD, 1.0), (-RW / 2 + 0.006, 0, 0.5)),
                       ("R", (0.012, RD, 1.0), (RW / 2 - 0.006, 0, 0.5))):
        cube(f"RB_Lower{nm}", col, sz, lc, lower_m)
    for nm, sz, lc in (("Back", (RW, 0.03, 0.06), (0, -Y0 - 0.02, 1.02)), ("L", (0.03, RD, 0.06), (-RW / 2 + 0.02, 0, 1.02)),
                       ("R", (0.03, RD, 0.06), (RW / 2 - 0.02, 0, 1.02))):
        cube(f"RB_Rail{nm}", col, sz, lc, M["wood_dark"], bev=0.005)
    # window with blinds (back wall) + daylight
    for i in range(18):
        cube(f"RB_Blind{i}", col, (1.56, 0.004, 0.06), (1.3, -Y0 - 0.03, 2.15 - i * 0.068), M["white_plastic"], rot=(deg(25), 0, 0))
    cube("RB_WinFrame", col, (1.66, 0.08, 1.36), (1.3, -Y0 + 0.02, 1.55), M["alu"]).modifiers.new("x", "WIREFRAME").thickness = 0.04
    glow = C.prim("plane", "RB_WindowGlow", col, size=1.0, location=(1.3, -Y0 + 0.3, 1.55), rotation=(deg(90), 0, 0))
    glow.scale = (1.7, 1.4, 1); C.assign(glow, C.emissive("MAT_RB_Daylight", (0.85, 0.92, 1.0), 1.6))
    al = bpy.data.lights.new("LIGHT_RB_Window", "AREA"); al.energy = 120; al.size = 1.5; al.color = (0.85, 0.92, 1.0)
    ao = bpy.data.objects.new("LIGHT_RB_Window", al); col.objects.link(ao); ao.location = (1.3, -Y0 - 0.2, 1.6)
    ao.rotation_euler = (deg(-90), 0, 0)
    for i, x in enumerate((-1.2, 1.2)):
        cube(f"RB_CeilPanel{i}", col, (1.2, 0.3, 0.03), (x, 0, RH - 0.015), C.emissive("MAT_RB_Panel", (1, 0.97, 0.9), 2.5))
        ld = bpy.data.lights.new(f"LIGHT_RB_Panel{i}", "AREA"); ld.energy = 70; ld.shape = "RECTANGLE"; ld.size, ld.size_y = 1.2, 0.3
        lo = bpy.data.objects.new(f"LIGHT_RB_Panel{i}", ld); col.objects.link(lo); lo.location = (x, 0, RH - 0.05)
    # desk + chair + monitor + folders + blank nameplate
    DESK = (0.0, 1.2)
    cube("DESK_Top", col, (1.6, 0.75, 0.04), (DESK[0], DESK[1], 0.75), M["wood"], bev=0.008)
    cube("DESK_Modesty", col, (1.55, 0.03, 0.55), (DESK[0], DESK[1] - 0.34, 0.45), M["wood"])
    for x in (-0.77, 0.77):
        cube(f"DESK_Side{x}", col, (0.04, 0.72, 0.73), (DESK[0] + x, DESK[1], 0.365), M["wood"])
    cube("DESK_Drawers", col, (0.42, 0.7, 0.55), (DESK[0] + 0.52, DESK[1], 0.42), M["wood"], bev=0.006)
    cube("MON_Screen", col, (0.55, 0.03, 0.34), (DESK[0] - 0.15, DESK[1] + 0.15, 1.08), M["black"], bev=0.01)
    cube("MON_Glow", col, (0.5, 0.004, 0.29), (DESK[0] - 0.15, DESK[1] + 0.133, 1.08), C.emissive("MAT_RB_Monitor", (0.35, 0.5, 0.75), 1.2))
    cube("MON_Neck", col, (0.04, 0.04, 0.16), (DESK[0] - 0.15, DESK[1] + 0.2, 0.85), M["black"])
    cube("MON_Base", col, (0.2, 0.15, 0.015), (DESK[0] - 0.15, DESK[1] + 0.2, 0.775), M["black"])
    cube("KEYBOARD", col, (0.42, 0.14, 0.02), (DESK[0] - 0.15, DESK[1] - 0.12, 0.78), M["black"], bev=0.004)
    for i in range(4):
        cube(f"FOLDER_{i}", col, (0.24, 0.32, 0.025), (DESK[0] + 0.5, DESK[1] - 0.05, 0.785 + i * 0.026),
             C.principled(f"MAT_Folder{i}", [(0.2, 0.35, 0.6), (0.7, 0.55, 0.15), (0.6, 0.2, 0.15), (0.2, 0.45, 0.25)][i], rough=0.6),
             rot=(0, 0, deg(rnd.uniform(-6, 6))))
    cube("NAMEPLATE", col, (0.3, 0.05, 0.08), (DESK[0] - 0.5, DESK[1] - 0.3, 0.8), M["wood_dark"], rot=(deg(-20), 0, 0), bev=0.004)
    cube("NAMEPLATE_Blank", col, (0.26, 0.003, 0.05), (DESK[0] - 0.5, DESK[1] - 0.326, 0.805), M["paper"], rot=(deg(-20), 0, 0))
    def office_chair(cid, loc, rotz):
        e = C.empty(f"OCHAIR_{cid}", col, loc=loc, size=0.2); e.rotation_euler = (0, 0, deg(rotz)); bpy.context.view_layer.update()
        for nm, sz, lc in (("Seat", (0.48, 0.46, 0.08), (0, 0, 0.47)), ("Back", (0.46, 0.06, 0.5), (0, 0.24, 0.8))):
            o = cube(f"OCHAIR_{cid}_{nm}", col, sz, (0, 0, 0), M["black"], bev=0.03); o.parent = e; o.location = lc
        p = cyl(f"OCHAIR_{cid}_Post", col, 0.025, 0.4, (0, 0, 0), M["alu"]); p.parent = e; p.location = (0, 0, 0.25)
        for k in range(5):
            a = k / 5 * math.tau
            leg = cube(f"OCHAIR_{cid}_Leg{k}", col, (0.3, 0.035, 0.03), (0, 0, 0), M["black"]); leg.parent = e
            leg.location = (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.06); leg.rotation_euler = (0, 0, a)
        return e

    office_chair("Desk", (DESK[0], DESK[1] + 0.6, 0), 0)
    C.empty("ANCHOR_DeskChair", col, loc=(DESK[0], DESK[1] + 0.6, 0.0), size=0.2)
    fold = C.principled("MAT_FoldChair", (0.12, 0.2, 0.42), rough=0.45)
    for i in range(6):
        x = -1.75 + i * 0.7
        e = C.empty(f"FCHAIR_{i}", col, loc=(x, -0.6, 0), size=0.15); bpy.context.view_layer.update()
        for nm, sz, lc in (("Seat", (0.44, 0.42, 0.035), (0, 0, 0.46)), ("Back", (0.42, 0.03, 0.28), (0, -0.21, 0.78))):
            o = cube(f"FCHAIR_{i}_{nm}", col, sz, (0, 0, 0), fold, bev=0.01); o.parent = e; o.location = lc
        for (lx, ly) in ((-0.2, -0.19), (0.2, -0.19), (-0.2, 0.19), (0.2, 0.19)):
            l = cyl(f"FCHAIR_{i}_Leg{lx}{ly}", col, 0.011, 0.46 if ly > 0 else 0.92, (0, 0, 0), M["alu"], verts=8); l.parent = e
            l.location = (lx, ly, 0.23 if ly > 0 else 0.46)
        e.rotation_euler = (0, 0, deg(180))
        C.empty(f"ANCHOR_RowChair{i}", col, loc=(x, -0.6, 0.0), size=0.12)
    # filing cabinet, notice board with blank sheets, dispenser, plant, door, wall clock
    cube("CABINET", col, (0.5, 0.6, 1.3), (-RW / 2 + 0.3, 1.5, 0.65), C.principled("MAT_Cabinet", (0.45, 0.47, 0.48), rough=0.4, metal=0.6), bev=0.01)
    for i in range(4):
        cube(f"CABINET_Handle{i}", col, (0.02, 0.12, 0.02), (-RW / 2 + 0.56, 1.5, 0.25 + i * 0.3), M["alu"])
    cube("BOARD", col, (1.3, 0.03, 0.85), (-1.2, -Y0 - 0.02, 1.7), C.principled("MAT_Cork", (0.55, 0.38, 0.22), rough=0.95), bev=0.01)
    for i in range(6):
        cube(f"BOARD_Sheet{i}", col, (0.21, 0.004, 0.29), (-1.65 + (i % 3) * 0.4 + rnd.uniform(-0.03, 0.03), -Y0 - 0.04, 1.9 - (i // 3) * 0.38),
             M["paper"], rot=(0, deg(rnd.uniform(-4, 4)), 0))
    cube("DISP_Body", col, (0.32, 0.32, 0.95), (RW / 2 - 0.3, 1.7, 0.475), M["white_plastic"], bev=0.02)
    cyl("DISP_Gallon", col, 0.14, 0.42, (RW / 2 - 0.3, 1.7, 1.16), C.principled("MAT_Gallon", (0.55, 0.75, 0.95), rough=0.05, alpha=0.5), verts=24)
    plant(col, "RB", (RW / 2 - 0.35, -1.5, 0), s=1.6)
    dr = C.empty("RB_DoorRoot", col, loc=(-1.6, Y0 + 0.0, 0), size=0.1)
    dr.rotation_euler = (0, 0, deg(180)); bpy.context.view_layer.update()
    door(col, "RB", 0.9, 2.1, M["door_brown"], dr)
    cyl("RB_Clock", col, 0.17, 0.04, (0.0, -Y0 - 0.03, 2.35), M["white_plastic"], rot=(deg(90), 0, 0), verts=32)
    w = bpy.data.worlds.new("WORLD_RBDay")
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.28, 0.32, 1)
    C.stats(col)
    return col


C.reset()
base_mats()
coll = {"gang": build_gang, "ruangtamu": build_ruangtamu, "ruangbina": build_ruangbina}[WHICH]()
world = [w for w in bpy.data.worlds][-1]
bpy.context.scene.world = world
C.save(C.ASSETS / f"SET_{WHICH}.blend")
