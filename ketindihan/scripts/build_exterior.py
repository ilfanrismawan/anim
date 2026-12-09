"""Build SET_house_exterior.blend - small single-storey house around the bedroom, in the SAME coordinates as
SET_bedroom (append both: the kid's window lines up with the facade opening). Used by S20 (pull-back out of the window).
Facade faces +X (outer wall face at x = 1.85). Moon sits up-left behind the house, so the facade is in soft shadow
with a cool rim; the kid's window is the warm focal point. No signage/text.
Controls on EXT_Root: moon (0..3), other_windows (0..1 warm glow of the other window), fill (0..2)."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_common as C
import kt_mats as M

deg = math.radians
C.reset()
sc = bpy.context.scene
col = C.collection("SET_house_exterior")
root = C.empty("EXT_Root", col, kind="CUBE", size=0.3)

RX = 1.75                       # bedroom half width (must match build_bedroom.py)
FX0, FX1 = RX + 0.1, RX + 0.2   # facade wall slab (outside the bedroom's own right wall)
WY0, WY1, WZ0, WZ1 = 0.15, 1.15, 0.9, 2.1   # bedroom window opening
HY = 4.6                        # house half length along Y
EAVE, RIDGE, BACK_X = 2.85, 4.4, -4.2

PLASTER = M.painted_wall("MAT_ExtPlaster", (0.68, 0.64, 0.56), low_color=(0.45, 0.4, 0.36), split_z=0.35)
TRIM = C.principled("MAT_ExtTrim", (0.85, 0.83, 0.78), rough=0.6)
ROOF = M.wood_planks("MAT_ExtRoofTiles", (0.2, 0.08, 0.07), (0.32, 0.12, 0.1), plank_w=0.18, plank_l=0.3, rough=0.7)
DOOR = M.wood_grain("MAT_ExtDoor", (0.3, 0.14, 0.08), rough=0.5)
GRASS = M.painted_wall("MAT_ExtGrass", (0.07, 0.12, 0.07), rough=1.0)
STONE = C.principled("MAT_ExtStone", (0.4, 0.4, 0.42), rough=0.9)
FENCE = C.principled("MAT_ExtFence", (0.78, 0.76, 0.72), rough=0.7)
BARK = M.wood_grain("MAT_ExtBark", (0.14, 0.09, 0.06), rough=0.9, scale=20)
LEAF = C.principled("MAT_ExtLeaves", (0.05, 0.1, 0.07), rough=0.9)
OTHERWIN = C.principled("MAT_ExtOtherWindow", (0.05, 0.06, 0.1), rough=0.1, emit=(1.0, 0.7, 0.4), emit_strength=0.0)
MOONM = C.principled("MAT_ExtMoon", (1, 1, 1), emit=(0.85, 0.9, 1.0), emit_strength=6.0)
SKY = M.night_sky("MAT_ExtSky")
SKY.node_tree.nodes["SkyMix"].inputs["Factor"].default_value = 0.0   # always night outside
SKY.node_tree.nodes["SkyEmit"].inputs["Strength"].default_value = 0.7


def box(name, loc, dims, mat, bev=0.0):
    o = C.prim("cube", name, col, size=1.0, location=loc)
    o.scale = dims; C.apply_scale(o)
    if bev:
        C.bevel(o, bev, 2)
    C.assign(o, mat); C.keep_parent(o, root)
    return o


def cut(target, name, loc, dims):
    c = C.prim("cube", name, col, size=1.0, location=loc); c.scale = dims; C.apply_scale(c)
    mod = target.modifiers.new(name, "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = c; mod.solver = "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(c, do_unlink=True)


# ---------------- facade (+X) with openings ----------------
fac = box("EXT_Facade", ((FX0 + FX1) / 2, 0, EAVE / 2 - 0.2), (FX1 - FX0, 2 * HY, EAVE + 0.4), PLASTER)
cut(fac, "CUT_KidWindow", ((FX0 + FX1) / 2, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2), (0.5, WY1 - WY0, WZ1 - WZ0))
OW = (-2.9, -1.9, 0.9, 2.1)          # other window (another room)
cut(fac, "CUT_OtherWindow", ((FX0 + FX1) / 2, (OW[0] + OW[1]) / 2, (OW[2] + OW[3]) / 2), (0.5, OW[1] - OW[0], OW[3] - OW[2]))
DR = (-1.3, -0.4, 0.0, 2.05)         # front door
cut(fac, "CUT_Door", ((FX0 + FX1) / 2, (DR[0] + DR[1]) / 2, (DR[2] + DR[3]) / 2 - 0.2), (0.5, DR[1] - DR[0], DR[3] - DR[2] + 0.4))
# window trims, sills, other window glass + curtain glow, door
for nm, (y0, y1, z0, z1) in (("Kid", (WY0, WY1, WZ0, WZ1)), ("Other", OW)):
    yc, zc, w, h = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0
    box(f"EXT_{nm}Sill", (FX1 + 0.05, yc, z0 - 0.03), (0.16, w + 0.16, 0.06), TRIM, bev=0.01)
    box(f"EXT_{nm}Lintel", (FX1 + 0.02, yc, z1 + 0.05), (0.08, w + 0.16, 0.1), TRIM, bev=0.01)
    for sgn in (-1, 1):
        box(f"EXT_{nm}Shutter{sgn}", (FX1 + 0.03, yc + sgn * (w / 2 + 0.2), zc), (0.04, 0.32, h), DOOR, bev=0.008)
box("EXT_OtherGlass", (FX0 + 0.02, (OW[0] + OW[1]) / 2, (OW[2] + OW[3]) / 2), (0.02, OW[1] - OW[0], OW[3] - OW[2]), OTHERWIN)
box("EXT_Door", (FX0 + 0.06, (DR[0] + DR[1]) / 2, DR[3] / 2 - 0.15), (0.06, DR[1] - DR[0], DR[3] - 0.3 + 0.0), DOOR, bev=0.01)
kn = C.prim("sphere", "EXT_DoorKnob", col, radius=0.035, location=(FX1 + 0.0, DR[0] + 0.12, 0.85))
C.assign(kn, TRIM); C.keep_parent(kn, root)
for i in range(3):   # front steps (house floor is level with the bedroom floor; ground is lower)
    box(f"EXT_Step{i}", (FX1 + 0.2 + i * 0.28, (DR[0] + DR[1]) / 2, -0.12 - i * 0.12), (0.3, 1.2, 0.12), STONE, bev=0.01)

# ---------------- other walls, foundation, roof ----------------
box("EXT_WallSideA", ((BACK_X + FX1) / 2, HY - 0.05, EAVE / 2 - 0.2), (FX1 - BACK_X, 0.1, EAVE + 0.4), PLASTER)
box("EXT_WallSideB", ((BACK_X + FX1) / 2, -HY + 0.05, EAVE / 2 - 0.2), (FX1 - BACK_X, 0.1, EAVE + 0.4), PLASTER)
box("EXT_WallBack", (BACK_X + 0.05, 0, EAVE / 2 - 0.2), (0.1, 2 * HY, EAVE + 0.4), PLASTER)
box("EXT_Foundation", ((BACK_X + FX1) / 2 + 0.05, 0, -0.32), (FX1 - BACK_X + 0.1, 2 * HY + 0.1, 0.25), STONE)
mid_x = (BACK_X + FX1) / 2
for side, x_eave in (("Front", FX1 + 0.45), ("Back", BACK_X - 0.45)):
    p0 = Vector((x_eave, 0, EAVE - 0.1)); p1 = Vector((mid_x, 0, RIDGE))
    d = p1 - p0; L_ = d.length
    r = box(f"EXT_Roof{side}", ((p0 + p1) / 2), (L_, 2 * HY + 0.6, 0.08), ROOF)
    r.rotation_euler.y = -math.atan2(d.z, d.x)
# gable ends: triangles
for sy in (HY, -HY):
    me = bpy.data.meshes.new(f"EXT_Gable{sy:+.0f}")
    me.from_pydata([(BACK_X, sy, EAVE), (FX1, sy, EAVE), (mid_x, sy, RIDGE - 0.05)], [], [(0, 1, 2)])
    g = bpy.data.objects.new(me.name, me); col.objects.link(g); g.parent = root
    g.modifiers.new("Solid", "SOLIDIFY").thickness = 0.1; me.materials.append(PLASTER)
box("EXT_Chimney", (mid_x - 1.2, -2.5, RIDGE - 0.1), (0.5, 0.5, 1.2), STONE, bev=0.01)

# ---------------- yard ----------------
gr = C.prim("plane", "EXT_Ground", col, size=1.0, location=(6, 0, -0.45)); gr.scale = (40, 40, 1); C.apply_scale(gr)
C.assign(gr, GRASS); C.keep_parent(gr, root)
for i in range(7):   # stepping-stone path from the steps
    s_ = C.prim("cyl", f"EXT_PathStone{i}", col, vertices=12, radius=0.22, depth=0.04,
                location=(FX1 + 1.2 + i * 0.55, (DR[0] + DR[1]) / 2 + 0.12 * math.sin(i * 1.3), -0.43))
    s_.scale = (1, 0.8, 1); C.assign(s_, STONE); C.keep_parent(s_, root)
FENCE_X = 7.5
for i in range(-14, 15):
    if abs(i * 0.32 - (DR[0] + DR[1]) / 2) < 0.6:
        continue   # gate gap on the path
    box(f"EXT_Picket{i + 14:02d}", (FENCE_X, i * 0.32, 0.05), (0.04, 0.09, 0.95), FENCE)
for z in (-0.1, 0.25):
    box(f"EXT_FenceRail{z:+.2f}", (FENCE_X - 0.03, 0, z), (0.03, 9.3, 0.05), FENCE)
for i, (x, y, h, r) in enumerate([(4.5, 3.8, 3.2, 1.3), (5.6, -4.2, 2.6, 1.0), (-2.0, 6.2, 4.5, 1.8)]):
    t = C.prim("cyl", f"EXT_TreeTrunk{i}", col, vertices=12, radius=0.12 * r, depth=h, location=(x, y, -0.45 + h / 2))
    C.assign(t, BARK); C.keep_parent(t, root)
    for j in range(4):
        a = j * 1.7
        cnp = C.prim("ico", f"EXT_TreeCanopy{i}_{j}", col, subdivisions=2, radius=r * (0.75 if j else 1.0),
                     location=(x + 0.5 * r * math.cos(a) * (j > 0), y + 0.5 * r * math.sin(a) * (j > 0), -0.45 + h + 0.2 * j))
        dm = cnp.modifiers.new("Lumpy", "DISPLACE"); tx = bpy.data.textures.get("TEX_Leaf") or bpy.data.textures.new("TEX_Leaf", "CLOUDS")
        tx.noise_scale = 0.6; dm.texture = tx; dm.strength = 0.35
        C.subsurf(cnp, 1); C.assign(cnp, LEAF); C.keep_parent(cnp, root)
for i, y in enumerate((WY0 - 0.6, (WY0 + WY1) / 2, WY1 + 0.6, OW[0] + 0.2, OW[1] - 0.2)):   # bushes under windows
    b = C.prim("ico", f"EXT_Bush{i}", col, subdivisions=2, radius=0.38, location=(FX1 + 0.45, y, -0.25))
    b.scale = (1, 1.2, 0.8); C.subsurf(b, 1); C.assign(b, LEAF); C.keep_parent(b, root)

# ---------------- sky, moon, lights ----------------
sky = C.prim("plane", "EXT_SkyBackdrop", col, size=1.0, location=(-45, 0, 18)); sky.scale = (70, 160, 1)   # plane rotated 90deg on Y: local X = height
sky.rotation_euler = (0, deg(90), 0); C.assign(sky, SKY); C.keep_parent(sky, root); sky.visible_shadow = False
moon = C.prim("sphere", "EXT_Moon", col, segments=32, ring_count=16, radius=2.2, location=(-40, -16, 24))
C.assign(moon, MOONM); C.keep_parent(moon, root); moon.visible_shadow = False
sun_d = bpy.data.lights.new("LIGHT_ExtMoon", "SUN"); sun_d.color = (0.6, 0.7, 1.0); sun_d.angle = deg(1.5)
sun = bpy.data.objects.new("LIGHT_ExtMoon", sun_d); col.objects.link(sun); sun.parent = root
sun.rotation_euler = (Vector((0, 0, 0)) - Vector((-40, -16, 24))).to_track_quat("-Z", "Y").to_euler()
fill_d = bpy.data.lights.new("LIGHT_ExtFill", "AREA"); fill_d.color = (0.45, 0.55, 0.9); fill_d.size = 8
fill = bpy.data.objects.new("LIGHT_ExtFill", fill_d); col.objects.link(fill); fill.parent = root
fill.location = (14, 2, 6); fill.rotation_euler = (Vector((0, 0, 1)) - fill.location).to_track_quat("-Z", "Y").to_euler()
C.prop(root, "moon", 1.0, "Moon sun-light strength multiplier", 0.0, 3.0)
C.prop(root, "fill", 1.0, "Cool front fill on the facade", 0.0, 2.0)
C.prop(root, "other_windows", 0.0, "Warm glow of the other window (0 = dark)", 0.0, 1.0)
C.drive(sun_d, "energy", None, root, "moon", "0.6*var")
C.drive(fill_d, "energy", None, root, "fill", "900*var")
C.drive(OTHERWIN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "other_windows", "2*var")

for n, loc in {"ANCHOR_ExtKidWindow": (FX1 + 0.05, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2),
               "ANCHOR_ExtPullbackEnd": (9.0, 0.9, 1.9), "ANCHOR_ExtHouseCenter": (mid_x, 0, 2.0)}.items():
    C.empty(n, col, loc=loc, size=0.2).parent = root
root["usage"] = ("Append together with SET_bedroom. In S20 hide SET_WindowSky (it blocks the view out) and keep "
                 "SET_Wall_Front etc. as is. Camera pulls back from ANCHOR_ExtKidWindow toward ANCHOR_ExtPullbackEnd.")
C.stats(col)
C.save(C.ASSETS / "SET_house_exterior.blend")
