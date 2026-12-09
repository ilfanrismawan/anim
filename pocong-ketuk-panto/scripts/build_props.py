"""Props for 'Teror Pocong Ketuk Pintu' -> assets/PROP_pk.blend (Blender 5.2, Eevee, clay/stylized, meters, Z up).

  PROP_phone    PHONE_Root (empty, phone lies in its local XY, screen faces +Z, top of phone = +Y).
                Generic chat app (NO WhatsApp logo/colours): group header 'KELUARGA BESAR', a forwarded video bubble
                ('Diteruskan' label, thumbnail = assets/tex/hoax_thumb.png, play icon, 0:23), text bubbles, input bar.
                Screen = plane, black base, colour only in Emission (OLED anti-glare rule, strength <= 1.8).
                Every UI element is a child of PHONE_Screen; bubbles are named UI_Msg<n>_* so a shot can reveal them one
                by one (keyframe hide_render per object, CONSTANT).
  PROP_posronda POSR_Root at the floor centre of the pos ronda (place on ANCHOR_PosRonda of SET_gang). Bale-bale (bamboo
                slats), 4 posts + tin roof, kentongan on a rope, 'JADWAL RONDA' board (generic, no names), bulb + light,
                termos + glass, senter, a pair of sandal jepit + ONE lonely sandal (POSR_SandalLone) for the gag.
  FX_map        MAP_Root: stylized West-Bandung-ish map tile (2 x 2 m, generic, not a real street map): hills, river,
                roads, ~140 house blocks. MAP_Root['spread'] (0..1) lights the blocks outward from MAP_Origin like
                a rumour spreading (each block's ['lit'] is driven; material reads it via Attribute OBJECT).
                MAP_Token: glowing chat-bubble token that can fly between houses.
Usage: blender -b --python scripts/build_props.py"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Vector
import pk_build as C

deg = math.radians
rnd = random.Random(11)
sc = C.reset()
sc.render.fps_base = 1.0


def attach(o, parent):
    loc, rot = o.location.copy(), o.rotation_euler.copy()
    o.parent = parent; o.matrix_parent_inverse.identity()
    o.location, o.rotation_euler = loc, rot
    return o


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


def ui_rect(name, coll, w, h, r, x, y, z, mat, parent):
    o = C.rounded_rect(name, coll, w, h, r, loc=(x, y, z))
    C.assign(o, mat); attach(o, parent)
    return o


def ui_text(name, coll, body, size, x, y, z, mat, parent, align="LEFT"):
    o = C.text(name, coll, body, size=size, loc=(x, y, z), mat=mat, align=align)
    attach(o, parent)
    return o


# ======================================================================= PROP_phone
pc = C.collection("PROP_phone")
PW, PH, PT = 0.072, 0.152, 0.008
SW, SH = 0.066, 0.143
root = C.empty("PHONE_Root", pc, size=0.05)
body = C.rounded_rect("PHONE_Body", pc, PW, PH, 0.009, segs=10)
so = body.modifiers.new("Solid", "SOLIDIFY"); so.thickness = PT; so.offset = -1.0
C.bevel(body, 0.0018, 3)
C.assign(body, C.principled("MAT_PhoneFrame", (0.08, 0.085, 0.1), rough=0.3, metal=0.85)); attach(body, root)
C.set_smooth(body)
# side buttons + camera bump on the back
for nm, y, ln in (("BtnPower", 0.025, 0.018), ("BtnVolA", 0.045, 0.012), ("BtnVolB", 0.03, 0.012)):
    x = PW / 2 + 0.0006 if nm == "BtnPower" else -PW / 2 - 0.0006
    cube(f"PHONE_{nm}", pc, (0.0016, ln, 0.0028), (x, y, -PT / 2), C.principled("MAT_PhoneBtn", (0.06, 0.06, 0.07), 0.35, 0.8), bev=0.0006, parent=root)
cam_mat = C.principled("MAT_PhoneLens", (0.01, 0.01, 0.015), rough=0.1)
cube("PHONE_CamBump", pc, (0.024, 0.026, 0.0016), (-0.017, 0.054, -PT - 0.0008), C.principled("MAT_PhoneBack", (0.12, 0.13, 0.16), 0.25, 0.4), bev=0.004, parent=root)
for i, (x, y) in enumerate(((-0.022, 0.06), (-0.022, 0.048), (-0.011, 0.054))):
    cyl(f"PHONE_Lens{i}", pc, 0.0042, 0.002, (x, y, -PT - 0.0016), cam_mat, verts=24, parent=root)

# screen: black base, emission-only. The base plane is a dark chat wallpaper.
screen = C.rounded_rect("PHONE_Screen", pc, SW, SH, 0.007, loc=(0, 0, 0.0003), segs=10)
C.assign(screen, C.emissive("MAT_UI_Wallpaper", (0.035, 0.04, 0.055), 1.0)); attach(screen, root)
screen.visible_shadow = False

E = {
    "header": C.emissive("MAT_UI_Header", (0.13, 0.14, 0.26), 0.9),       # indigo, not WA green
    "in": C.emissive("MAT_UI_BubbleIn", (0.16, 0.17, 0.2), 0.8),
    "out": C.emissive("MAT_UI_BubbleOut", (0.2, 0.16, 0.36), 0.8),
    "txt": C.emissive("MAT_UI_TextLight", (0.92, 0.92, 0.95), 1.6),
    "dim": C.emissive("MAT_UI_TextDim", (0.55, 0.57, 0.62), 1.4),
    "name1": C.emissive("MAT_UI_Name1", (0.95, 0.6, 0.35), 1.6),
    "name2": C.emissive("MAT_UI_Name2", (0.45, 0.8, 0.95), 1.6),
    "name3": C.emissive("MAT_UI_Name3", (0.75, 0.9, 0.45), 1.6),
    "avatar": C.emissive("MAT_UI_Avatar", (0.55, 0.45, 0.75), 1.4),
    "play": C.emissive("MAT_UI_Play", (1, 1, 1), 1.8),
    "playbg": C.emissive("MAT_UI_PlayBg", (0.02, 0.02, 0.03), 1.0),
    "badge": C.emissive("MAT_UI_Badge", (0.9, 0.25, 0.25), 1.6),
}
# thumbnail material (image -> emission only)
img = bpy.data.images.load(str(C.ASSETS / "tex" / "hoax_thumb.png"))
mthumb = C.emissive("MAT_UI_VideoThumb", (1, 1, 1), 1.3)
nt = mthumb.node_tree; b = nt.nodes["Principled BSDF"]
it = C.node(nt, "ShaderNodeTexImage", loc=(-500, 0)); it.image = img; it.extension = "EXTEND"
nt.links.new(it.outputs["Color"], b.inputs["Emission Color"])

z = 0.0006
X0, X1 = -SW / 2, SW / 2
# status bar + header
ui_text("UI_Clock", pc, "23:47", 0.0028, X0 + 0.006, SH / 2 - 0.0045, z, E["txt"], screen)
ui_text("UI_Batt", pc, "41%", 0.0024, X1 - 0.006, SH / 2 - 0.0045, z, E["txt"], screen, align="RIGHT")
ui_rect("UI_HeaderBar", pc, SW, 0.0135, 0.0, 0, SH / 2 - 0.0145, z, E["header"], screen)
ui_text("UI_Back", pc, "<", 0.004, X0 + 0.004, SH / 2 - 0.0145, z * 2, E["txt"], screen)
av = C.prim("circle", "UI_GroupAvatar", pc, vertices=32, radius=0.0042, fill_type="NGON", location=(X0 + 0.0135, SH / 2 - 0.0145, z * 2))
C.assign(av, E["avatar"]); attach(av, screen)
ui_text("UI_GroupName", pc, "KELUARGA BESAR", 0.0031, X0 + 0.0195, SH / 2 - 0.0128, z * 2, E["txt"], screen)
ui_text("UI_GroupSub", pc, "Mamah, Bapa, A Dede, +29", 0.0021, X0 + 0.0195, SH / 2 - 0.0167, z * 2, E["dim"], screen)

# --- message 1 (incoming, forwarded video)
y = SH / 2 - 0.025
bw, bh = 0.046, 0.056
bx = X0 + 0.003 + bw / 2
m1 = ui_rect("UI_Msg1_Bubble", pc, bw, bh, 0.003, bx, y - bh / 2, z, E["in"], screen)
ui_text("UI_Msg1_Name", pc, "Wa Iis", 0.0024, bx - bw / 2 + 0.002, y - 0.0035, z * 2, E["name1"], screen)
ui_text("UI_Msg1_Fwd", pc, ">> Diteruskan berkali-kali", 0.0019, bx - bw / 2 + 0.002, y - 0.0068, z * 2, E["dim"], screen)
th = C.prim("plane", "UI_Msg1_Thumb", pc, size=1.0, location=(bx, y - 0.0085 - 0.01875, z * 2))
th.scale = (0.03, 0.0375, 1); C.apply_scale(th); C.assign(th, mthumb); attach(th, screen)   # 720x900 = 0.8 -> 0.030x0.0375
pb = C.prim("circle", "UI_Msg1_PlayBg", pc, vertices=32, radius=0.0055, fill_type="NGON", location=(bx, y - 0.027, z * 3))
C.assign(pb, E["playbg"]); attach(pb, screen)
bm = bmesh.new()
for p in ((-0.0017, 0.0026, 0), (-0.0017, -0.0026, 0), (0.0029, 0, 0)):
    bm.verts.new(p)
bm.faces.new(bm.verts); me = bpy.data.meshes.new("UI_Msg1_Play"); bm.to_mesh(me); bm.free()
pl = bpy.data.objects.new("UI_Msg1_Play", me); pc.objects.link(pl); pl.location = (bx + 0.0004, y - 0.027, z * 4)
C.assign(pl, E["play"]); attach(pl, screen)
ui_text("UI_Msg1_Dur", pc, "0:23", 0.0019, bx - 0.0135, y - 0.0435, z * 3, E["txt"], screen)
ui_text("UI_Msg1_Cap", pc, "Ati2 warga, td malem pocong\nketok2 pintu di gang sebelah!!", 0.0022, bx - bw / 2 + 0.002, y - 0.0495, z * 2, E["txt"], screen)
ui_text("UI_Msg1_Time", pc, "23:41", 0.0018, bx + bw / 2 - 0.002, y - bh + 0.0016, z * 2, E["dim"], screen, align="RIGHT")
y -= bh + 0.0025

# --- message 2/3/4 (incoming short), 5 (outgoing)
msgs = [("UI_Msg2", "in", "Mang Ujang", "name2", "SERIUS IEU?? di mana?", "23:43"),
        ("UI_Msg3", "in", "Teh Rina", "name3", "pintu urang ge kaketok tadi...", "23:45"),
        ("UI_Msg4", "out", None, None, "ulah disebar heula, can tangtu bener", "23:47")]
for pid, side, who, ncol, body_txt, tm in msgs:
    h = 0.0135 if who else 0.0095
    w = 0.0485 if side == "in" else 0.05
    x = X0 + 0.003 + w / 2 if side == "in" else X1 - 0.003 - w / 2
    ui_rect(f"{pid}_Bubble", pc, w, h, 0.003, x, y - h / 2, z, E[side], screen)
    ty = y - 0.0035
    if who:
        ui_text(f"{pid}_Name", pc, who, 0.0024, x - w / 2 + 0.002, ty, z * 2, E[ncol], screen); ty -= 0.0038
    ui_text(f"{pid}_Text", pc, body_txt, 0.0022, x - w / 2 + 0.002, ty, z * 2, E["txt"], screen)
    ui_text(f"{pid}_Time", pc, tm, 0.0018, x + w / 2 - 0.002, y - h + 0.0018, z * 2, E["dim"], screen, align="RIGHT")
    y -= h + 0.002

# input bar
ui_rect("UI_InputBar", pc, SW - 0.012, 0.0085, 0.0042, -0.004, -SH / 2 + 0.008, z, E["in"], screen)
ui_text("UI_InputHint", pc, "Ketik pesan", 0.0022, X0 + 0.006, -SH / 2 + 0.008, z * 2, E["dim"], screen)
sb = C.prim("circle", "UI_SendBtn", pc, vertices=32, radius=0.0043, fill_type="NGON", location=(X1 - 0.0055, -SH / 2 + 0.008, z))
C.assign(sb, E["out"]); attach(sb, screen)
# notification badge (for the lock/notification moment)
bd = C.prim("circle", "UI_Badge", pc, vertices=32, radius=0.0026, fill_type="NGON", location=(X0 + 0.009, SH / 2 - 0.011, z * 3))
C.assign(bd, E["badge"]); attach(bd, screen); bd.hide_render = bd.hide_viewport = True
ui_text("UI_BadgeNum", pc, "99+", 0.0017, X0 + 0.009, SH / 2 - 0.011, z * 4, E["txt"], screen, align="CENTER")
ob_ = bpy.data.objects["UI_BadgeNum"]; ob_.hide_render = ob_.hide_viewport = True   # badge: enable per shot
# screen glow light (camera/glossy-invisible, low energy)
ld = bpy.data.lights.new("LIGHT_PhoneGlow", "AREA"); ld.energy = 2.0; ld.size = 0.07; ld.color = (0.75, 0.75, 1.0)
gl = bpy.data.objects.new("LIGHT_PhoneGlow", ld); pc.objects.link(gl); gl.location = (0, 0, 0.02); gl.rotation_euler = (deg(180), 0, 0)
gl.visible_camera = False; gl.visible_glossy = False; attach(gl, root)
C.prop(root, "ui_reveal", 5.0, "messages visible (1..5); shots keyframe hide_render of UI_Msg<n>_* themselves", 0.0, 5.0)


# ======================================================================= PROP_posronda
rc = C.collection("PROP_posronda")
R = C.empty("POSR_Root", rc, size=0.5)
bamboo = C.clay("MAT_Bamboo", (0.55, 0.42, 0.2), rough=0.55, bump=0.04, scale=30)
bamboo_d = C.clay("MAT_BambooDark", (0.36, 0.25, 0.11), rough=0.6, bump=0.05, scale=30)
seng = C.principled("MAT_SengRust", (0.32, 0.28, 0.25), rough=0.6, metal=0.6)
wood = C.wood("MAT_PosWood", (0.28, 0.16, 0.08))
BW, BD, BH = 2.0, 1.25, 0.45
# posts
for i, (x, y) in enumerate(((-BW / 2, -BD / 2), (BW / 2, -BD / 2), (-BW / 2, BD / 2), (BW / 2, BD / 2))):
    hgt = 2.25 if y < 0 else 2.05
    cyl(f"POSR_Post{i}", rc, 0.045, hgt, (x, y, hgt / 2), bamboo_d, verts=16, parent=R)
# bale-bale frame + slats
for i, y in enumerate((-BD / 2 + 0.05, BD / 2 - 0.05)):
    cyl(f"POSR_BeamX{i}", rc, 0.04, BW, (0, y, BH - 0.04), bamboo_d, rot=(0, deg(90), 0), verts=14, parent=R)
for i, x in enumerate((-BW / 2 + 0.05, BW / 2 - 0.05)):
    cyl(f"POSR_BeamY{i}", rc, 0.04, BD, (x, 0, BH - 0.04), bamboo_d, rot=(deg(90), 0, 0), verts=14, parent=R)
n = 22
for i in range(n):
    x = -BW / 2 + 0.06 + i * (BW - 0.12) / (n - 1)
    s = cyl(f"POSR_Slat{i:02d}", rc, 0.03, BD - 0.02, (x, 0, BH + 0.005), bamboo if i % 3 else bamboo_d, rot=(deg(90), 0, 0), verts=10, parent=R)
    s.scale = (1, 0.55, 1)
# back half-wall (bilik bambu look: thin planks)
for i in range(9):
    cube(f"POSR_Back{i}", rc, (BW / 9 - 0.01, 0.02, 0.55), (-BW / 2 + (i + 0.5) * BW / 9, BD / 2 + 0.02, BH + 0.3), bamboo if i % 2 else bamboo_d, bev=0.004, parent=R)
# roof: single-pitch seng sheet, high at front (-Y) low at back
roof = cube("POSR_Roof", rc, (BW + 0.5, BD + 0.5, 0.02), (0, 0, 2.18), seng, rot=(deg(-9), 0, 0), parent=R)
md = roof.modifiers.new("Wave", "WAVE")   # corrugation look
md.use_normal = False; md.height = 0.01; md.width = 0.06; md.narrowness = 1.0; md.speed = 0
C.subdivide_long_edges(roof, "x", 80)
cube("POSR_RoofBeam", rc, (BW + 0.2, 0.08, 0.08), (0, -BD / 2, 2.21), wood, parent=R)
# bulb hanging under the roof
cyl("POSR_BulbWire", rc, 0.004, 0.25, (0.3, -0.05, 2.0), C.principled("MAT_Wire", (0.01, 0.01, 0.01), 0.5), verts=6, parent=R)
bulb = C.prim("sphere", "POSR_Bulb", rc, radius=0.035, location=(0.3, -0.05, 1.86), segments=16, ring_count=8)
C.assign(bulb, C.principled("MAT_PosBulb", (1, 0.85, 0.6), 0.3, emit=(1.0, 0.75, 0.45), emit_strength=3.0)); attach(bulb, R)
bulb.visible_shadow = False
ld = bpy.data.lights.new("LIGHT_PosRonda", "POINT"); ld.energy = 35; ld.color = (1.0, 0.74, 0.45); ld.shadow_soft_size = 0.04
lo = bpy.data.objects.new("LIGHT_PosRonda", ld); rc.objects.link(lo); lo.location = (0.3, -0.05, 1.8); attach(lo, R)
# kentongan: hollow log with slit hanging from front post 1, + pemukul
kt = cyl("POSR_Kentongan", rc, 0.06, 0.48, (BW / 2 + 0.1, -BD / 2, 1.35), wood, verts=20, parent=R)
slit = cube("_slit", rc, (0.03, 0.1, 0.34), (BW / 2 + 0.1, -BD / 2 - 0.04, 1.35), wood)
mdb = kt.modifiers.new("Slit", "BOOLEAN"); mdb.operation = "DIFFERENCE"; mdb.object = slit
bpy.context.view_layer.objects.active = kt; bpy.ops.object.modifier_apply(modifier=mdb.name)
bpy.data.objects.remove(slit, do_unlink=True)
cyl("POSR_KentRope", rc, 0.005, 0.22, (BW / 2 + 0.1, -BD / 2, 1.7), C.principled("MAT_Rope", (0.45, 0.38, 0.25), 0.9), verts=6, parent=R)
cyl("POSR_Pemukul", rc, 0.016, 0.3, (BW / 2 + 0.03, -BD / 2 - 0.08, 1.2), wood, rot=(deg(20), 0, deg(10)), verts=10, parent=R)
# JADWAL RONDA board on the back wall (generic, no names: initials + blank lines)
board = cube("POSR_Board", rc, (0.7, 0.02, 0.5), (-0.45, BD / 2 - 0.005, 1.25), C.principled("MAT_Whiteboard", (0.82, 0.82, 0.78), 0.6), bev=0.006, parent=R)
cube("POSR_BoardFrame", rc, (0.74, 0.015, 0.54), (-0.45, BD / 2 + 0.006, 1.25), wood, parent=R)
ink = C.principled("MAT_Ink", (0.05, 0.08, 0.25), 0.5)
ui = C.text("POSR_BoardTitle", rc, "JADWAL RONDA", size=0.055, loc=(-0.45, BD / 2 - 0.017, 1.43), rot=(deg(90), 0, 0), mat=ink)
attach(ui, R)
days = "SENIN\nSELASA\nRABU\nKAMIS\nJUMAT\nSABTU\nMINGGU"
dt = C.text("POSR_BoardDays", rc, days, size=0.03, loc=(-0.77, BD / 2 - 0.017, 1.24), rot=(deg(90), 0, 0), mat=ink, align="LEFT")
dt.data.space_line = 1.1; attach(dt, R)
for i in range(7):
    cube(f"POSR_BoardLine{i}", rc, (0.34, 0.002, 0.003), (-0.37, BD / 2 - 0.016, 1.345 - i * 0.033), ink, parent=R)
# termos + glass + senter on the bale
cyl("POSR_Termos", rc, 0.045, 0.28, (-0.6, -0.15, BH + 0.16), C.principled("MAT_Termos", (0.6, 0.08, 0.06), 0.35), verts=24, parent=R)
cyl("POSR_TermosCap", rc, 0.04, 0.05, (-0.6, -0.15, BH + 0.325), C.principled("MAT_TermosCap", (0.85, 0.82, 0.75), 0.4), verts=24, parent=R)
glass = cyl("POSR_Glass", rc, 0.03, 0.08, (-0.45, -0.2, BH + 0.06), C.principled("MAT_GlassCup", (0.8, 0.85, 0.85), 0.05, transmission=1.0), verts=24, parent=R)
cyl("POSR_Kopi", rc, 0.027, 0.05, (-0.45, -0.2, BH + 0.045), C.principled("MAT_Kopi", (0.08, 0.04, 0.02), 0.2), verts=24, parent=R)
cyl("POSR_Senter", rc, 0.022, 0.18, (0.1, -0.25, BH + 0.03), C.principled("MAT_Senter", (0.85, 0.65, 0.05), 0.4), rot=(0, deg(90), deg(25)), verts=16, parent=R)
cyl("POSR_SenterHead", rc, 0.032, 0.05, (0.19, -0.21, BH + 0.035), C.principled("MAT_SenterHead", (0.1, 0.1, 0.1), 0.4, 0.6), rot=(0, deg(90), deg(25)), verts=16, parent=R)
# sandals (sandal jepit): pair on the ground + one lonely sandal near the front
sole_m = [C.clay("MAT_SandalBlue", (0.08, 0.2, 0.55), 0.6, bump=0.03), C.clay("MAT_SandalGreen", (0.1, 0.4, 0.15), 0.6, bump=0.03)]
strap_m = C.clay("MAT_SandalStrap", (0.9, 0.88, 0.85), 0.6, bump=0.02)


def sandal(name, loc, rz, mat, mirror=1):
    s = C.fuse(name, rc, [("ell", (0, 0.05, 0), (0.042, 0.06, 0.008)), ("ell", (0, -0.05, 0), (0.035, 0.055, 0.008))], voxel=0.003, smooth_iter=6)
    C.assign(s, mat); s.location = loc; s.rotation_euler = (0, 0, rz); attach(s, R)
    for side in (-1, 1):
        st = C.ellipsoid_between(f"{name}_Strap{side}", rc, (0, 0.06, 0.012), (side * 0.032, -0.005, 0.006), 0.005, mat=strap_m)
        st.parent = s; st.matrix_parent_inverse.identity()
    return s


sandal("POSR_SandalPairL", (-0.25, -BD / 2 - 0.25, 0.008), deg(5), sole_m[0])
sandal("POSR_SandalPairR", (-0.13, -BD / 2 - 0.26, 0.008), deg(-4), sole_m[0])
sandal("POSR_SandalLone", (0.75, -BD / 2 - 0.55, 0.008), deg(62), sole_m[1])
C.prop(R, "info", 0.0, "POSR_SandalLone = the single lost sandal (gag for 'Hal ra-aita hidzaa-ii?')")


# ======================================================================= FX_map
mc = C.collection("FX_map")
MR = C.empty("MAP_Root", mc, size=0.3)
C.prop(MR, "spread", 0.0, "0 = all houses dark, 1 = rumour reached every house (blocks light up outward from MAP_Origin)", 0.0, 1.0)
ground = C.prim("plane", "MAP_Ground", mc, size=2.0)
gm = C.clay("MAT_MapGround", (0.06, 0.13, 0.08), rough=0.85, bump=0.05, scale=12)
C.assign(ground, gm); attach(ground, MR)
# hills: low clay bumps along the north edge
hill = C.clay("MAT_MapHill", (0.08, 0.18, 0.09), rough=0.85, bump=0.08, scale=10)
for i in range(7):
    h = C.prim("sphere", f"MAP_Hill{i}", mc, radius=1.0, segments=24, ring_count=12, location=(-0.9 + i * 0.3, 0.92 + rnd.uniform(-0.05, 0.05), 0))
    h.scale = (rnd.uniform(0.18, 0.26), rnd.uniform(0.12, 0.18), rnd.uniform(0.06, 0.12)); C.assign(h, hill); attach(h, MR)
# river: a curve with bevel
cu = bpy.data.curves.new("MAP_River", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.018; cu.bevel_resolution = 2
sp = cu.splines.new("BEZIER"); pts = [(-1.0, -0.55, 0.002), (-0.45, -0.2, 0.002), (0.1, -0.45, 0.002), (0.55, -0.1, 0.002), (1.0, -0.3, 0.002)]
sp.bezier_points.add(len(pts) - 1)
for bp, p in zip(sp.bezier_points, pts):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
rv = bpy.data.objects.new("MAP_River", cu); mc.objects.link(rv); rv.scale = (1, 1, 0.15)
cu.materials.append(C.principled("MAT_MapRiver", (0.04, 0.12, 0.22), rough=0.15)); attach(rv, MR)
# roads
road = C.clay("MAT_MapRoad", (0.32, 0.3, 0.27), rough=0.8, bump=0.02, scale=20)
for i, (x0, y0, x1, y1, w) in enumerate(((-1.0, 0.15, 1.0, 0.25, 0.035), (-0.2, -1.0, 0.05, 1.0, 0.03), (0.45, -1.0, 0.6, 0.85, 0.02),
                                          (-1.0, 0.6, 0.6, 0.55, 0.018), (-0.75, -1.0, -0.6, 0.2, 0.018))):
    p0, p1 = Vector((x0, y0, 0.003)), Vector((x1, y1, 0.003)); d = p1 - p0
    r_ = cube(f"MAP_Road{i}", mc, (d.length, w, 0.004), (p0 + p1) / 2, road, rot=(0, 0, math.atan2(d.y, d.x)), parent=MR)
# house blocks with a driven 'lit' property
hm = C.clay("MAT_MapHouse", (0.62, 0.56, 0.48), rough=0.7, bump=0.04, scale=60)
nt = hm.node_tree; b = nt.nodes["Principled BSDF"]
at = C.node(nt, "ShaderNodeAttribute", loc=(-700, 300)); at.attribute_type = "OBJECT"; at.attribute_name = "lit"
mul = C.node(nt, "ShaderNodeMath", loc=(-450, 300)); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 6.0
nt.links.new(at.outputs["Fac"], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
b.inputs["Emission Color"].default_value = (1.0, 0.62, 0.3, 1)
rm = C.principled("MAT_MapRoof", (0.4, 0.14, 0.07), rough=0.7, emit=(1.0, 0.55, 0.25))
nt2 = rm.node_tree; b2 = nt2.nodes["Principled BSDF"]
at2 = C.node(nt2, "ShaderNodeAttribute", loc=(-700, 300)); at2.attribute_type = "OBJECT"; at2.attribute_name = "lit"
mu2 = C.node(nt2, "ShaderNodeMath", loc=(-450, 300)); mu2.operation = "MULTIPLY"; mu2.inputs[1].default_value = 1.6
nt2.links.new(at2.outputs["Fac"], mu2.inputs[0]); nt2.links.new(mu2.outputs[0], b2.inputs["Emission Strength"])
origin = Vector((0.25, 0.05, 0))
C.empty("MAP_Origin", mc, loc=origin, parent=MR, size=0.05)


def on_road(p):
    return abs(p.y - (0.15 + (p.x + 1) * 0.05)) < 0.05 or abs(p.x - (-0.2 + (p.y + 1) * 0.125)) < 0.045


def near_river(p):
    return any((p - Vector(q[:2] + (0,))).length < 0.1 for q in pts)


blocks = []
tries = 0
while len(blocks) < 140 and tries < 4000:
    tries += 1
    p = Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.85, 0.75), 0))
    if on_road(p) or near_river(p) or any((p - q).length < 0.075 for q in blocks):
        continue
    blocks.append(p)
for i, p in enumerate(blocks):
    w, d, h = rnd.uniform(0.035, 0.05), rnd.uniform(0.03, 0.045), rnd.uniform(0.025, 0.035)
    rz = rnd.uniform(-0.3, 0.3)
    hb = cube(f"MAP_House{i:03d}", mc, (w, d, h), (p.x, p.y, h / 2), hm, rot=(0, 0, rz), bev=0.003, parent=MR)
    roof = cube(f"MAP_HouseRoof{i:03d}", mc, (w + 0.008, d + 0.008, 0.008), (0, 0, h / 2 + 0.004), rm, bev=0.002, parent=hb)
    dist = (p - origin).length / 1.35
    hb["lit"] = 0.0
    for o_ in (hb, roof):
        o_["lit"] = 0.0
        C.drive(o_, '["lit"]', None, MR, "spread", expr=f"max(0.0, min(1.0, (var - {dist:.3f}) * 8.0))")
# message token: glowing chat bubble that can hop between houses
tk_m = C.principled("MAT_MapToken", (0.9, 0.9, 1.0), 0.3, emit=(0.55, 0.5, 1.0), emit_strength=2.5)
tk = C.fuse("MAP_Token", mc, [("ell", (0, 0, 0), (0.05, 0.012, 0.035)), ("ell", (-0.03, 0, -0.03), (0.012, 0.01, 0.014))], voxel=0.003, smooth_iter=6)
C.assign(tk, tk_m); tk.location = origin + Vector((0, 0, 0.12)); attach(tk, MR)
for i in range(3):
    dot = C.prim("sphere", f"MAP_TokenDot{i}", mc, radius=0.006, segments=12, ring_count=6, location=(-0.02 + i * 0.02, -0.013, 0))
    C.assign(dot, C.principled("MAT_MapTokenDot", (0.1, 0.1, 0.25), 0.4)); dot.parent = tk; dot.matrix_parent_inverse.identity()
lbl = C.text("MAP_Label", mc, "BANDUNG BARAT", size=0.07, loc=(-0.88, -0.92, 0.004), mat=C.principled("MAT_MapLabel", (0.8, 0.78, 0.7), 0.6), align="LEFT")
attach(lbl, MR)

for c in (pc, rc, mc):
    C.stats(c)
C.save(C.ASSETS / "PROP_pk.blend")
