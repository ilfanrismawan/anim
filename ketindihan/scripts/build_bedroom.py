"""Build SET_bedroom.blend: stylized child's bedroom (meters, Z up).
Layout: bed headboard against +Y wall, window on +X wall, wardrobe in the (-X,-Y) corner
(the 'dark corner' seen from the bed in S05), nightstand with lamp + alarm clock + phone at -X of bed head.
Lighting moods are controlled from SET_Root custom props (keyframeable): moon, lamp_on, morning, phone_screen.
Front wall (-Y) can be hidden for cutaway cameras via SET_Root.front_wall_visible (drives hide_render)."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import kt_common as C
import kt_mats as M

deg = math.radians
C.reset()
sc = bpy.context.scene
col = C.collection("SET_bedroom")
root = C.empty("SET_Root", col, kind="CUBE", size=0.25)

RX, RY, RH = 1.75, 1.6, 2.7   # half width, half depth, height

# ---------------- materials ----------------
WALL = M.painted_wall("MAT_Wall", (0.36, 0.38, 0.44), low_color=(0.2, 0.22, 0.29), split_z=0.95)
WALL_TRIM = C.principled("MAT_WallTrim", (0.75, 0.74, 0.7), rough=0.7)
CEIL = C.principled("MAT_Ceiling", (0.7, 0.72, 0.75), rough=0.95)
WOOD_D = M.wood_grain("MAT_WoodDark", (0.17, 0.095, 0.055), rough=0.5, scale=8.0)
WOOD_L = M.wood_grain("MAT_WoodLight", (0.5, 0.33, 0.19), rough=0.55, scale=12.0)
FLOOR = M.wood_planks("MAT_FloorPlanks", (0.3, 0.19, 0.11), (0.42, 0.28, 0.17))
SHEET = M.dotted_fabric("MAT_Sheet", (0.6, 0.62, 0.68), (0.54, 0.57, 0.66), dot_scale=40, dot_size=0.08)
BLANKET = M.dotted_fabric("MAT_Blanket", (0.09, 0.1, 0.24), (0.8, 0.68, 0.36), dot_scale=14, dot_size=0.1)
PILLOW = M.dotted_fabric("MAT_Pillow", (0.74, 0.72, 0.69), (0.86, 0.76, 0.42), dot_scale=30, dot_size=0.07)
RUG = M.rings_rug("MAT_Rug", (0.42, 0.2, 0.2), (0.7, 0.55, 0.32), rings=5.0)
CURTAIN = M.dotted_fabric("MAT_Curtain", (0.28, 0.33, 0.5), (0.36, 0.42, 0.6), dot_scale=18, dot_size=0.12)
METAL = C.principled("MAT_Metal", (0.6, 0.6, 0.62), rough=0.35, metal=1.0)
PLASTIC_W = C.principled("MAT_PlasticWhite", (0.85, 0.85, 0.82), rough=0.4)
PLASTIC_B = C.principled("MAT_PlasticBlack", (0.02, 0.02, 0.025), rough=0.35)
CLOCK_FACE = C.principled("MAT_ClockFace", (0.95, 0.93, 0.85), rough=0.5)
SHADE = C.principled("MAT_LampShade", (0.95, 0.85, 0.65), rough=0.8,
                     emit=(1.0, 0.72, 0.4), emit_strength=0.0)
SCREEN = C.principled("MAT_PhoneScreen", (0.01, 0.01, 0.015), rough=0.2,
                      emit=(0.55, 0.7, 1.0), emit_strength=0.0)
BOOKS = [C.principled(f"MAT_Book{i}", c, rough=0.7) for i, c in enumerate(
    [(0.55, 0.15, 0.12), (0.12, 0.35, 0.25), (0.75, 0.6, 0.2), (0.2, 0.25, 0.5)])]
TOY = C.principled("MAT_ToyBear", (0.5, 0.33, 0.18), rough=0.95)

# sky behind window: gradient + stars (night); node "SkyMix" Factor -> warm morning
SKY = M.night_sky("MAT_WindowSky")

# ---------------- room shell ----------------
def box(name, loc, dims, mat, bev=0.0, parent=root):
    o = C.prim("cube", name, col, size=1.0, location=loc)
    o.scale = dims
    C.apply_scale(o)
    if bev:
        C.bevel(o, bev, 2)
    C.assign(o, mat)
    C.keep_parent(o, parent)
    return o

floor = box("SET_Floor", (0, 0, -0.025), (2 * RX, 2 * RY, 0.05), FLOOR)
ceil = box("SET_Ceiling", (0, 0, RH + 0.025), (2 * RX, 2 * RY, 0.05), CEIL)
box("SET_Wall_Back", (0, RY + 0.05, RH / 2), (2 * RX + 0.2, 0.1, RH), WALL)
front = box("SET_Wall_Front", (0, -RY - 0.05, RH / 2), (2 * RX + 0.2, 0.1, RH), WALL)
box("SET_Wall_Left", (-RX - 0.05, 0, RH / 2), (0.1, 2 * RY, RH), WALL)
# right wall (+X) with window opening: y in [0.15, 1.15], z in [0.9, 2.1]
WY0, WY1, WZ0, WZ1 = 0.15, 1.15, 0.9, 2.1
box("SET_Wall_Right_A", (RX + 0.05, (-RY + WY0) / 2, RH / 2), (0.1, WY0 + RY, RH), WALL)
box("SET_Wall_Right_B", (RX + 0.05, (WY1 + RY) / 2, RH / 2), (0.1, RY - WY1, RH), WALL)
box("SET_Wall_Right_Low", (RX + 0.05, (WY0 + WY1) / 2, WZ0 / 2), (0.1, WY1 - WY0, WZ0), WALL)
box("SET_Wall_Right_High", (RX + 0.05, (WY0 + WY1) / 2, (WZ1 + RH) / 2), (0.1, WY1 - WY0, RH - WZ1), WALL)
# skirting boards
for n, loc, d in [("B", (0, RY - 0.01, 0.05), (2 * RX, 0.02, 0.1)), ("F", (0, -RY + 0.01, 0.05), (2 * RX, 0.02, 0.1)),
                  ("L", (-RX + 0.01, 0, 0.05), (0.02, 2 * RY, 0.1))]:
    box(f"SET_Skirting_{n}", loc, d, WALL_TRIM)

# window frame + mullions
wc = Vector((RX + 0.02, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2))
ww, wh = WY1 - WY0, WZ1 - WZ0
for n, loc, d in [("T", (wc.x, wc.y, WZ1), (0.14, ww + 0.1, 0.05)), ("Bt", (wc.x, wc.y, WZ0), (0.2, ww + 0.1, 0.05)),
                  ("L", (wc.x, WY0, wc.z), (0.14, 0.05, wh)), ("R", (wc.x, WY1, wc.z), (0.14, 0.05, wh)),
                  ("MV", (wc.x + 0.03, wc.y, wc.z), (0.04, 0.035, wh)), ("MH", (wc.x + 0.03, wc.y, wc.z + 0.1), (0.04, ww, 0.035))]:
    box(f"SET_WindowFrame_{n}", loc, d, WALL_TRIM)
sky = C.prim("plane", "SET_WindowSky", col, size=1.0, location=(RX + 1.2, wc.y, wc.z))
sky.rotation_euler = (0, deg(90), 0); sky.scale = (3.0, 3.0, 1); C.assign(sky, SKY); C.keep_parent(sky, root)
sky.visible_shadow = False
# curtains: wavy planes
for n, y in (("L", WY0 - 0.12), ("R", WY1 + 0.12)):
    c = C.prim("plane", f"SET_Curtain_{n}", col, size=1.0, location=(RX - 0.06, y, (WZ0 + WZ1) / 2 + 0.25))
    c.rotation_euler = (0, deg(90), 0); c.scale = (1.75, 0.38, 1); C.apply_scale(c)
    C.subdivide_long_edges(c, "y", 24)
    for v in c.data.vertices:
        v.co.x += 0.03 * math.sin(v.co.y * 55)
    C.subsurf(c, 1); s = c.modifiers.new("Solid", "SOLIDIFY"); s.thickness = 0.01
    C.assign(c, CURTAIN); C.keep_parent(c, root)
rod = C.prim("cyl", "SET_CurtainRod", col, vertices=16, radius=0.012, depth=1.7,
             location=(RX - 0.06, wc.y, WZ1 + 0.2), rotation=(deg(90), 0, 0))
C.assign(rod, METAL); C.keep_parent(rod, root)

# door on -X wall
box("SET_Door", (-RX + 0.02, 0.9, 1.0), (0.05, 0.85, 2.0), WOOD_D, bev=0.01)
knob = C.prim("sphere", "SET_DoorKnob", col, radius=0.03, location=(-RX + 0.07, 0.55, 0.95))
C.assign(knob, METAL); C.keep_parent(knob, root)

# ---------------- bed ----------------
BX, BY0, BY1, BW = 0.6, -0.45, RY - 0.05, 1.05   # bed centre x, foot y, head y, width
BL = BY1 - BY0
bed = C.empty("BED_Root", col, loc=(BX, (BY0 + BY1) / 2, 0), size=0.3); bed.parent = root
box("BED_Frame", (BX, (BY0 + BY1) / 2, 0.2), (BW + 0.08, BL, 0.2), WOOD_D, bev=0.015, parent=bed)
for sx in (-1, 1):
    for y in (BY0 + 0.04, BY1 - 0.04):
        box(f"BED_Leg_{sx}_{y:.1f}", (BX + sx * (BW / 2), y, 0.05), (0.07, 0.07, 0.1), WOOD_D, parent=bed)
box("BED_Headboard", (BX, BY1 - 0.02, 0.62), (BW + 0.12, 0.05, 0.85), WOOD_D, bev=0.02, parent=bed)
box("BED_Footboard", (BX, BY0 + 0.02, 0.38), (BW + 0.12, 0.05, 0.38), WOOD_D, bev=0.02, parent=bed)
mat = box("BED_Mattress", (BX, (BY0 + BY1) / 2 + 0.01, 0.4), (BW - 0.02, BL - 0.1, 0.2), SHEET, bev=0.05, parent=bed)
MTOP = 0.5
pil = C.prim("sphere", "BED_Pillow", col, segments=32, ring_count=16, radius=1.0, location=(BX, BY1 - 0.3, MTOP + 0.07))
pil.scale = (0.34, 0.2, 0.075); C.apply_scale(pil); C.assign(pil, PILLOW); C.keep_parent(pil, bed)
# blanket: subdivided plane draped over the lower 2/3 of mattress, rounded edges hanging down
bl = C.prim("plane", "BED_Blanket", col, size=1.0, location=(BX, BY0 + 0.62, MTOP + 0.11))
bl.scale = (BW + 0.3, 1.45, 1); C.apply_scale(bl)
C.subdivide_long_edges(bl, "x", 30); C.subdivide_long_edges(bl, "y", 40)
half = (BW + 0.3) / 2
for v in bl.data.vertices:
    ax = abs(v.co.x)
    if ax > BW / 2 - 0.02:               # hang over sides
        v.co.z -= (ax - (BW / 2 - 0.02)) * 1.9
        v.co.x = math.copysign(min(ax, BW / 2 + 0.03), v.co.x)
    v.co.z += 0.012 * math.sin(v.co.y * 9 + v.co.x * 4)   # soft folds
    if v.co.y < -0.68:                   # foot end drops
        v.co.z -= (-0.68 - v.co.y) * 2.5
bl.data.update()
# shape key 'Covered': soft hump where a lying child (kt_pose.place_kid_lying) is under the blanket
bl.shape_key_add(name="Basis")
kc = bl.shape_key_add(name="Covered")
for i, v in enumerate(bl.data.vertices):
    x, y = v.co.x, v.co.y
    along = max(0.0, min(1.0, (y + 0.72) / 0.5))          # ramps up from the feet
    hump = 0.085 * math.exp(-(x / 0.2) ** 2) * (0.55 + 0.45 * along)
    kc.data[i].co.z = v.co.z + hump
C.prop(root, "blanket_covered", 1.0, "Blanket hump over a lying child 0=flat 1=covered", 0.0, 1.0)
s = bl.modifiers.new("Solid", "SOLIDIFY"); s.thickness = 0.03; s.offset = -1
C.subsurf(bl, 2); C.assign(bl, BLANKET); C.keep_parent(bl, bed)
# small plush bear at the foot corner (friendly prop)
bear = C.empty("PROP_Bear", col, loc=(BX + 0.38, BY0 + 0.25, MTOP + 0.1), size=0.1); bear.parent = bed
for n, l, sz in [("Body", (0, 0, 0.0), (0.07, 0.06, 0.08)), ("Head", (0, 0, 0.11), (0.06, 0.055, 0.055)),
                 ("EarL", (0.04, 0, 0.16), (0.02, 0.012, 0.02)), ("EarR", (-0.04, 0, 0.16), (0.02, 0.012, 0.02))]:
    o = C.prim("sphere", f"PROP_Bear_{n}", col, segments=20, ring_count=10, radius=1.0,
               location=Vector(bear.location) + Vector(l))
    o.scale = sz; C.assign(o, TOY); C.keep_parent(o, bear)

# ---------------- nightstand + props ----------------
NX, NY = BX - BW / 2 - 0.32, BY1 - 0.25
box("NS_Body", (NX, NY, 0.27), (0.42, 0.38, 0.54), WOOD_L, bev=0.01)
box("NS_Drawer", (NX, NY - 0.19, 0.36), (0.36, 0.01, 0.14), WOOD_D)
NTOP = 0.54
# lamp
lb = C.prim("cyl", "LAMP_Base", col, vertices=24, radius=0.07, depth=0.03, location=(NX - 0.08, NY + 0.06, NTOP + 0.015))
C.assign(lb, PLASTIC_W); C.keep_parent(lb, root)
ls = C.prim("cyl", "LAMP_Stem", col, vertices=12, radius=0.01, depth=0.22, location=(NX - 0.08, NY + 0.06, NTOP + 0.13))
C.assign(ls, METAL); C.keep_parent(ls, root)
sh = C.prim("cone", "LAMP_Shade", col, vertices=32, radius1=0.12, radius2=0.07, depth=0.15,
            location=(NX - 0.08, NY + 0.06, NTOP + 0.28), end_fill_type="NOTHING")
sm = sh.modifiers.new("Solid", "SOLIDIFY"); sm.thickness = 0.004
C.assign(sh, SHADE); C.keep_parent(sh, root)
# alarm clock (face tilted toward the bed / up for top-down readability)
clock = C.empty("PROP_Clock", col, loc=(NX + 0.1, NY - 0.06, NTOP + 0.066), size=0.08)
clock.rotation_euler = (deg(-35), 0, deg(65)); clock.parent = root   # face (-Y local) turned toward bed, tilted up
body = C.prim("cyl", "PROP_Clock_Body", col, vertices=32, radius=0.065, depth=0.05)
body.parent = clock; body.location = (0, 0, 0); body.rotation_euler = (deg(90), 0, 0)
C.assign(body, PLASTIC_B)
face = C.prim("cyl", "PROP_Clock_Face", col, vertices=32, radius=0.056, depth=0.004)
face.parent = clock; face.location = (0, -0.026, 0); face.rotation_euler = (deg(90), 0, 0); C.assign(face, CLOCK_FACE)
for i in range(12):
    a = i * math.pi / 6
    t = C.prim("cube", f"PROP_Clock_Tick{i:02d}", col, size=1.0)
    t.parent = clock; t.location = (0.046 * math.sin(a), -0.029, 0.046 * math.cos(a))
    t.rotation_euler = (0, -a, 0); t.scale = (0.003, 0.002, 0.009 if i % 3 else 0.014); C.assign(t, PLASTIC_B)
def hand(name, length, width):
    piv = C.empty(f"{name}_Pivot", col, size=0.02); piv.parent = clock; piv.location = (0, -0.031, 0)
    h = C.prim("cube", name, col, size=1.0); h.parent = piv
    h.location = (0, 0, length / 2); h.scale = (width, 0.002, length); C.assign(h, PLASTIC_B)
    return piv
hour_p = hand("PROP_Clock_Hour", 0.028, 0.005)
min_p = hand("PROP_Clock_Minute", 0.042, 0.0035)
for s in (1, -1):
    bell = C.prim("sphere", f"PROP_Clock_Bell{s}", col, segments=16, ring_count=8, radius=0.025)
    bell.parent = clock; bell.location = (0.04 * s, 0, 0.065); bell.scale = (1, 1, 0.6); C.assign(bell, METAL)
# phone lying face up
ph = C.empty("PROP_Phone", col, loc=(NX + 0.08, NY + 0.1, NTOP + 0.006), size=0.05); ph.parent = root
ph.rotation_euler = (0, 0, deg(15))
pb = C.prim("cube", "PROP_Phone_Body", col, size=1.0); pb.parent = ph
pb.scale = (0.072, 0.15, 0.008); C.bevel(pb, 0.004, 2); C.assign(pb, PLASTIC_B)
ps = C.prim("plane", "PROP_Phone_Screen", col, size=1.0); ps.parent = ph
ps.location = (0, 0, 0.0042); ps.scale = (0.066, 0.142, 1); C.assign(ps, SCREEN)

# ---------------- wardrobe in the dark corner (-X,-Y) + chair + shelf + rug ----------------
WX, WYc = -RX + 0.32, -RY + 0.45
box("WARD_Body", (WX, WYc, 0.95), (0.6, 0.85, 1.9), WOOD_D, bev=0.012)
box("WARD_DoorGap", (WX + 0.301, WYc, 0.97), (0.004, 0.01, 1.75), PLASTIC_B)
for s in (1, -1):
    k = C.prim("cyl", f"WARD_Handle{s}", col, vertices=12, radius=0.01, depth=0.14,
               location=(WX + 0.315, WYc + 0.05 * s, 1.0))
    C.assign(k, METAL); C.keep_parent(k, root)
# chair with a hoodie draped (classic 'figure' shape in the dark, but plain object)
CXc, CYc = 1.1, -1.05
box("CHAIR_Seat", (CXc, CYc, 0.45), (0.42, 0.42, 0.04), WOOD_L, bev=0.01)
box("CHAIR_Back", (CXc, CYc - 0.19, 0.75), (0.42, 0.03, 0.56), WOOD_L, bev=0.01)
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f"CHAIR_Leg_{sx}{sy}", (CXc + 0.18 * sx, CYc + 0.18 * sy, 0.215), (0.035, 0.035, 0.43), WOOD_L)
box("DESK_Top", (CXc, CYc - 0.42, 0.74), (0.9, 0.5, 0.04), WOOD_L, bev=0.01)
for sx in (-1, 1):
    box(f"DESK_Side{sx}", (CXc + 0.42 * sx, CYc - 0.42, 0.36), (0.04, 0.48, 0.72), WOOD_L)
box("SHELF_Board", (-RX + 0.15, -0.2, 1.55), (0.25, 0.9, 0.03), WOOD_L)
for i in range(7):
    b = box(f"SHELF_Book{i}", (-RX + 0.14, -0.55 + i * 0.1, 1.67), (0.18, 0.05, 0.2 + 0.03 * (i % 3)), BOOKS[i % 4])
    b.rotation_euler.x = deg(6 if i == 6 else 0)
rug = C.prim("cyl", "SET_Rug", col, vertices=48, radius=1.0, depth=0.01, location=(-0.3, -0.35, 0.005))
rug.scale = (0.75, 0.55, 1); C.assign(rug, RUG); C.keep_parent(rug, root)

# ---------------- detail pass: storytelling props (no text anywhere) ----------------
PAPER = C.principled("MAT_Paper", (0.92, 0.9, 0.82), rough=0.9)
CRAYON = [C.principled(f"MAT_Crayon{i}", c, rough=0.8) for i, c in enumerate(
    [(0.95, 0.65, 0.1), (0.2, 0.55, 0.25), (0.85, 0.2, 0.18), (0.25, 0.45, 0.85)])]


def drawing(name, center, w, h, kind):
    """Child drawing in a frame on the back wall (+Y): simple shapes only."""
    box(f"{name}_Frame", center, (w + 0.05, 0.02, h + 0.05), WOOD_L, bev=0.004)
    box(f"{name}_Paper", (center[0], center[1] - 0.012, center[2]), (w, 0.004, h), PAPER)
    y = center[1] - 0.016

    def blob(n, dx, dz, sx, sz, mat):
        o = C.prim("cyl", f"{name}_{n}", col, vertices=24, radius=1.0, depth=0.003,
                   location=(center[0] + dx, y, center[2] + dz), rotation=(deg(90), 0, 0))
        o.scale = (sx, sz, 1); C.assign(o, mat); C.keep_parent(o, root)
    if kind == "house":
        blob("Sun", w * 0.28, h * 0.28, 0.035, 0.035, CRAYON[0])
        box(f"{name}_House", (center[0] - w * 0.1, y, center[2] - h * 0.15), (w * 0.38, 0.003, h * 0.3), CRAYON[2])
        box(f"{name}_Roof", (center[0] - w * 0.1, y, center[2] + h * 0.06), (w * 0.44, 0.003, h * 0.06), CRAYON[3])
        box(f"{name}_Grass", (center[0], y, center[2] - h * 0.42), (w * 0.95, 0.003, h * 0.1), CRAYON[1])
    else:
        blob("Moon", -w * 0.2, h * 0.25, 0.05, 0.05, CRAYON[0])
        blob("Cat", w * 0.12, -h * 0.15, 0.06, 0.05, CRAYON[3])
        blob("CatHead", w * 0.2, -h * 0.02, 0.035, 0.032, CRAYON[3])


drawing("ART_A", (-0.95, RY - 0.02, 1.55), 0.32, 0.4, "house")
drawing("ART_B", (-1.35, RY - 0.02, 1.3), 0.26, 0.26, "cat")
cl = C.prim("sphere", "SET_CeilingLamp", col, segments=32, ring_count=16, radius=0.2, location=(0, 0, RH - 0.02))
cl.scale = (1, 1, 0.35); C.assign(cl, PLASTIC_W); C.keep_parent(cl, root)
for s_ in (1, -1):
    box(f"WARD_Panel{s_}", (WX + 0.302, WYc + 0.2 * s_, 1.35), (0.012, 0.3, 0.75), WOOD_D, bev=0.006)
    box(f"WARD_PanelLow{s_}", (WX + 0.302, WYc + 0.2 * s_, 0.5), (0.012, 0.3, 0.5), WOOD_D, bev=0.006)
SLIP = C.principled("MAT_Slipper", (0.85, 0.45, 0.35), rough=0.9)
for i, dx in enumerate((-0.07, 0.07)):
    sl = C.prim("sphere", f"PROP_Slipper{i}", col, segments=24, ring_count=12, radius=1.0,
                location=(BX - BW / 2 - 0.12 + dx, BY0 + 0.55, 0.025), rotation=(0, 0, deg(8 * (i * 2 - 1))))
    sl.scale = (0.045, 0.11, 0.025); C.assign(sl, SLIP); C.keep_parent(sl, root)
for i, (x, y, c) in enumerate([(-0.5, -0.8, 0), (-0.38, -0.86, 2), (-0.45, -0.8, 3)]):
    b_ = box(f"PROP_Block{i}", (x, y, 0.035 + (0.07 if i == 2 else 0)), (0.07, 0.07, 0.07), CRAYON[c], bev=0.008)
    b_.rotation_euler.z = deg(20 * i)
ball = C.prim("sphere", "PROP_Ball", col, segments=32, ring_count=16, radius=0.09, location=(0.15, -1.2, 0.09))
C.assign(ball, CRAYON[0]); C.keep_parent(ball, root)
cup = C.prim("cyl", "DESK_PencilCup", col, vertices=24, radius=0.035, depth=0.1, location=(CXc + 0.3, CYc - 0.55, 0.81))
C.assign(cup, CRAYON[3]); C.keep_parent(cup, root)
for i in range(3):
    pc = C.prim("cyl", f"DESK_Pencil{i}", col, vertices=6, radius=0.005, depth=0.16,
                location=(CXc + 0.3 + 0.01 * (i - 1), CYc - 0.55, 0.88), rotation=(deg(8 * (i - 1)), deg(6 * i), 0))
    C.assign(pc, CRAYON[i]); C.keep_parent(pc, root)
box("DESK_Notebook", (CXc - 0.15, CYc - 0.45, 0.765), (0.22, 0.3, 0.012), CRAYON[2], bev=0.002)

# ---------------- lights ----------------
def light(name, kind, loc, energy, color, size=None, rot=None, spot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if size is not None:
        if kind == "AREA":
            ld.shape = "RECTANGLE"; ld.size, ld.size_y = size
        else:
            ld.shadow_soft_size = size
    if spot:
        ld.spot_size = spot
    o = bpy.data.objects.new(name, ld); col.objects.link(o); o.location = loc
    if rot:
        o.rotation_euler = rot
    o.parent = root
    return o

moon = light("LIGHT_Moon", "AREA", (RX + 0.6, wc.y, wc.z + 0.5), 300, (0.58, 0.66, 1.0), size=(1.0, 1.2),
             rot=(0, deg(-75), 0))
# crisp moon key: small spot outside the window -> window-frame shadow pattern across the bed (horror look)
moonspot = light("LIGHT_MoonSpot", "SPOT", (RX + 1.6, wc.y + 0.1, wc.z + 1.1), 0, (0.62, 0.7, 1.0), size=0.06, spot=deg(38))
moonspot.rotation_euler = (Vector((BX, (WY0 + WY1) / 2, 0.45)) - moonspot.location).to_track_quat("-Z", "Y").to_euler()
moonspot.data.spot_blend = 0.3
moonfill = light("LIGHT_MoonFill", "AREA", (0, -0.3, RH - 0.05), 25, (0.45, 0.5, 0.8), size=(3.0, 3.0))
lamp = light("LIGHT_Lamp", "POINT", (NX - 0.08, NY + 0.06, NTOP + 0.26), 0, (1.0, 0.68, 0.38), size=0.05)
morning = light("LIGHT_Morning", "SUN", (RX + 2, 0.6, 3), 0, (1.0, 0.86, 0.68), size=deg(3),
                rot=(0, deg(-60), deg(-10)))
mfill = light("LIGHT_MorningFill", "AREA", (0.6, 0.6, RH - 0.05), 0, (1.0, 0.85, 0.65), size=(2.5, 2.5))
phone_l = light("LIGHT_PhoneGlow", "POINT", (NX + 0.08, NY + 0.1, NTOP + 0.06), 0, (0.6, 0.72, 1.0), size=0.04)

# world
w = bpy.data.worlds.new("WORLD_Night"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.005, 0.008, 0.02, 1)
bg.inputs["Strength"].default_value = 1.0

# ---------------- controls ----------------
C.prop(root, "moon", 1.0, "Moonlight intensity multiplier (night mood)", 0.0, 3.0)
C.prop(root, "lamp_on", 0.0, "Bedside lamp 0=off 1=on (warm)", 0.0, 1.0)
C.prop(root, "morning", 0.0, "Morning sunlight 0=night 1=full morning", 0.0, 1.0)
C.prop(root, "phone_screen", 0.0, "Phone screen glow 0..1 (diegetic, no UI text)", 0.0, 1.0)
C.prop(root, "clock_hours", 2.0, "Alarm clock time in hours (e.g. 2.0 = 02:00, 6.5 = 06:30)", 0.0, 24.0)
C.prop(root, "front_wall_visible", 1, "1 = render front (-Y) wall; 0 = hide for cutaway cameras", 0, 1)

C.drive(moonspot.data, "energy", None, root, "moon", "1000*var*(1-m)")
v = moonspot.data.animation_data.drivers[0].driver.variables.new(); v.name = "m"
v.targets[0].id = root; v.targets[0].data_path = '["morning"]'
C.drive(moon.data, "energy", None, root, "moon", "220*var*(1-0.85*m)")
v = moon.data.animation_data.drivers[0].driver.variables.new(); v.name = "m"
v.targets[0].id = root; v.targets[0].data_path = '["morning"]'
C.drive(mfill.data, "energy", None, root, "morning", "120*var")
C.drive(moonfill.data, "energy", None, root, "moon", "22*var*(1-m)")
v = moonfill.data.animation_data.drivers[0].driver.variables.new(); v.name = "m"
v.targets[0].id = root; v.targets[0].data_path = '["morning"]'
C.drive(lamp.data, "energy", None, root, "lamp_on", "40*var")
C.drive(morning.data, "energy", None, root, "morning", "6*var")
C.drive(phone_l.data, "energy", None, root, "phone_screen", "3*var")
C.drive(SHADE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "lamp_on", "3*var")
C.drive(SCREEN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, root, "phone_screen", "4*var")
C.drive(SKY.node_tree.nodes["SkyMix"].inputs["Factor"], "default_value", None, root, "morning")
C.drive(SKY.node_tree.nodes["SkyEmit"].inputs["Strength"], "default_value", None, root, "morning", "0.6+2.4*var")
C.drive(bg.inputs["Strength"], "default_value", None, root, "morning", "1+2*var")
# clock hands: rotation about local Y (face normal = -Y)
C.drive(hour_p, "rotation_euler", 1, root, "clock_hours", "(var % 12) / 12 * 6.283185")
C.drive(min_p, "rotation_euler", 1, root, "clock_hours", "(var % 1) * 6.283185")
C.drive(bl.data.shape_keys.key_blocks["Covered"], "value", None, root, "blanket_covered")
C.drive(front, "hide_render", None, root, "front_wall_visible", "1-var")
C.drive(front, "hide_viewport", None, root, "front_wall_visible", "1-var")

# ---------------- anchors ----------------
for n, loc in {
    "ANCHOR_SleepHead": (BX, BY1 - 0.32, MTOP + 0.16),      # where the kid's head rests on the pillow
    "ANCHOR_SleepPelvis": (BX, BY1 - 0.95, MTOP + 0.1),
    "ANCHOR_DarkCorner": (WX + 0.45, WYc - 0.25, 1.1),       # where the shadow figure forms (S05)
    "ANCHOR_WindowOutside": (RX + 0.4, wc.y, wc.z),          # S20 pull-back path start
    "ANCHOR_Ceiling": (BX, 0.3, RH - 0.15),                   # top-down camera reference
    "ANCHOR_BedFoot": (BX, BY0 - 0.25, 0.7),                  # low-angle from foot (S06)
    "ANCHOR_Clock": tuple(clock.location),
}.items():
    C.empty(n, col, loc=loc, size=0.1).parent = root

sc.render.engine = "BLENDER_EEVEE"
C.stats(col)
C.save(C.ASSETS / "SET_bedroom.blend")
