"""Build props + FX + overlays for foto-bertiga -> assets/props_foto.blend (Blender 5.2+, Eevee, 60 fps).

Adapted from kuping-ngiung/scripts/build_props_and_ear.py (PROP_Phone chassis/screen + PNG UI written without PIL,
AO + noise clay materials) and extended with:
- PROP_Phone      : screen = PHOTO_IMAGE (swap in a rendered photo) under a UI_OVERLAY (camera | gallery PNG)
- PROP_Cat        : sitting orange clay cat (Head / Tail / 4 leg pivots)
- PROP_Guling     : upright pinstripe bolster + torus glasses + curved "KANG GULING" name tag (+ hidden peci)
- FX_Flash        : camera flash card + point light driven by FX_Flash_Root["flash"] (0..1)
- OVL_Diagram3    : 3 boxes with clay person icons, middle box red (S04 "bertilu = pasti aya nu di tengah")
- PROP_OldPhotoDiorama + PROP_OldPhoto : clay family (kakek seated centre) and the B/W print rendered from it
Embedded text `props_api.py`: reset(), phone_mode(m), set_phone_photo(path), guling_peci(on), set_flash(v)
Run:  blender -b --python scripts/build_props_foto.py
"""
import math
import pathlib
import subprocess
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fb_clay as C  # noqa: E402
import build_characters as BC  # noqa: E402

R = math.radians
TEX = C.TEX_DIR

PROPS_API = '''import bpy

def phone_mode(mode="camera"):
    """camera -> viewfinder UI, gallery -> gallery UI over the photo."""
    m = bpy.data.materials["PROP_Phone_Screen"]
    ui = m.node_tree.nodes["UI_OVERLAY"]
    ui.image = bpy.data.images["ui_camera.png" if mode == "camera" else "ui_gallery.png"]

def set_phone_photo(path):
    m = bpy.data.materials["PROP_Phone_Screen"]
    m.node_tree.nodes["PHOTO_IMAGE"].image = bpy.data.images.load(path, check_existing=True)

def guling_peci(on=True):
    for ob in bpy.data.objects:
        if ob.get("fx") == "peci":
            ob.hide_render = not on
            ob.hide_viewport = not on

def set_flash(value, frame=None):
    root = bpy.data.objects["FX_Flash_Root"]
    root["flash"] = float(value)
    if frame is not None:
        root.keyframe_insert('["flash"]', frame=frame)

def reset():
    phone_mode("camera")
    guling_peci(False)
    set_flash(1.0)
'''


def new_col(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


# ---------------------------------------------------------------- UI pngs (no PIL)
def write_ui_pngs():
    W, H = 390, 827

    def cam_px(x, y):
        if y < 70:
            return (0, 0, 0, 200)
        if y > H - 170:
            d = math.hypot(x - W / 2, y - (H - 85))
            if 30 <= d <= 38:
                return (255, 255, 255, 255)
            if d < 27:
                return (245, 245, 245, 255)
            if abs(y - (H - 150)) < 9 and abs(x - W / 2) < 40 and ((x // 6) % 2 == 0):
                return (255, 210, 60, 255)
            return (0, 0, 0, 205)
        if abs(x - W / 3) < 1.2 or abs(x - 2 * W / 3) < 1.2 or abs(y - (70 + (H - 240) / 3)) < 1.2 or abs(y - (70 + 2 * (H - 240) / 3)) < 1.2:
            return (255, 255, 255, 110)
        if math.hypot(x - 40, y - 35) < 9:
            return (255, 210, 60, 255)
        return (0, 0, 0, 0)

    def gal_px(x, y):
        if y < 70:
            if abs((y - 35) - abs(x - 30) * 0.9) < 3 and 18 < x < 32:
                return (255, 255, 255, 255)
            return (250, 250, 250, 235) if False else (20, 20, 22, 230)
        if y > H - 150:
            # thumbnail strip
            if H - 135 < y < H - 75:
                k = (x - 8) // 62
                if (x - 8) % 62 < 56 and 0 <= k < 6:
                    shade = 110 + 22 * (k % 3)
                    if k == 2:
                        return (255, 255, 255, 255) if ((x - 8) % 62 < 3 or (x - 8) % 62 > 52 or y < H - 132 or y > H - 78) else (200, 170, 120, 255)
                    return (shade, shade - 10, shade - 25, 255)
            if abs(y - (H - 35)) < 10 and abs(x - W / 2) < 10:
                return (255, 255, 255, 255)
            return (20, 20, 22, 235)
        return (0, 0, 0, 0)

    def photo_px(x, y):
        # placeholder photo: warm wall, window, 3 clay heads (builders swap in the real render)
        r, g, b = 220 - y // 8, 196 - y // 9, 150 - y // 10
        if 120 < x < 270 and 180 < y < 400:
            r, g, b = (150, 175, 160) if not (abs(x - 195) < 4 or abs(y - 290) < 4) else (120, 80, 45)
        for cx, col in ((95, (225, 160, 40)), (195, (200, 60, 50)), (295, (60, 150, 100))):
            if math.hypot(x - cx, y - 400) < 48:
                r, g, b = 230, 190, 160
            elif abs(x - cx) < 52 and 450 < y < 760:
                r, g, b = col
        return (max(0, r), max(0, g), max(0, b), 255)

    C.write_png(TEX / "ui_camera.png", W, H, cam_px)
    C.write_png(TEX / "ui_gallery.png", W, H, gal_px)
    C.write_png(TEX / "phone_photo_placeholder.png", W, H, photo_px)


# ---------------------------------------------------------------- phone
def build_phone():
    col = new_col("PROP_Phone")
    root = C.empty("PROP_Phone_Root", (0, 0, 1.0), None, col, 0.1)
    m_body = C.make_clay_mat("Phone_Body", (0.10, 0.11, 0.13), 0.3, 0.0, 0.01)
    m_lens = C.make_glossy_mat("Phone_Lens", (0.01, 0.01, 0.015), 0.03)
    body = C.box("Phone_Chassis", (0, 0, 0), (0.078, 0.009, 0.160), m_body, col, root, bevel=0.006)
    body.modifiers["Bevel"].segments = 4
    C.box("Phone_Button", (0.041, 0, 0.03), (0.004, 0.004, 0.02), m_body, col, root, bevel=0.0015)
    C.box("Phone_CamBump", (-0.022, 0.006, 0.055), (0.03, 0.004, 0.04), m_body, col, root, bevel=0.003)
    for i, z in enumerate((0.066, 0.046)):
        C.cylinder(f"Phone_CamLens_{i}", (-0.022, 0.009, z), (R(90), 0, 0), 0.0075, 0.004, m_lens, root, col, bevel=0.0)
    C.sphere("Phone_FlashLED", (-0.008, 0.0085, 0.066), (0.003, 0.002, 0.003), C.make_emit_mat("Phone_LED", (1, 0.95, 0.85), 2.0), root, col, 0)

    m = bpy.data.materials.new("PROP_Phone_Screen")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    photo = nt.nodes.new("ShaderNodeTexImage")
    photo.name = photo.label = "PHOTO_IMAGE"
    photo.image = bpy.data.images.load(str(TEX / "phone_photo_placeholder.png"))
    ui = nt.nodes.new("ShaderNodeTexImage")
    ui.name = ui.label = "UI_OVERLAY"
    ui.image = bpy.data.images.load(str(TEX / "ui_camera.png"))
    bpy.data.images.load(str(TEX / "ui_gallery.png")).use_fake_user = True
    ui.image.use_fake_user = True
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(photo.outputs["Color"], mix.inputs["A"])
    nt.links.new(ui.outputs["Color"], mix.inputs["B"])
    nt.links.new(ui.outputs["Alpha"], mix.inputs["Factor"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "SCREEN_EMISSION"
    em.inputs["Strength"].default_value = 1.2
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.08
    gl.inputs["Color"].default_value = (0.04, 0.04, 0.04, 1)
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(mix.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], add.inputs[0])
    nt.links.new(gl.outputs["BSDF"], add.inputs[1])
    nt.links.new(add.outputs["Shader"], out.inputs["Surface"])
    C.plane("Phone_Screen", (0, -0.0047, 0), (0.070, 0.148), m, col, root, rot=(R(90), 0, 0))
    root["note"] = "screen faces -Y; screen material PROP_Phone_Screen nodes PHOTO_IMAGE / UI_OVERLAY"


# ---------------------------------------------------------------- cat
def build_cat():
    col = new_col("PROP_Cat")
    root = C.empty("PROP_Cat_Root", (0, 0, 0), None, col, 0.2, "CIRCLE")
    fur = C.make_clay_mat("Cat_Fur", (0.95, 0.42, 0.08), 0.72, 0.05, 0.05)
    stripe = C.make_clay_mat("Cat_Stripe", (0.62, 0.22, 0.03), 0.72, 0.02, 0.05)
    white = C.make_clay_mat("Cat_White", (0.95, 0.92, 0.86), 0.72, 0.05, 0.04)
    pink = C.make_clay_mat("Cat_Pink", (0.92, 0.50, 0.52), 0.6, 0.05)
    eye = C.make_glossy_mat("Cat_Eye", (0.02, 0.02, 0.02), 0.04)
    S = C.sphere
    S("Cat_Body", (0, 0.03, 0.14), (0.10, 0.13, 0.13), fur, root, col, rot=(R(-20), 0, 0))
    S("Cat_Chest", (0, -0.06, 0.15), (0.07, 0.04, 0.08), white, root, col)
    for i, z in enumerate((0.21, 0.16, 0.11)):  # flat stripes hugging the back (no fins)
        S(f"Cat_BackStripe_{i}", (0, 0.105 + 0.02 * i, z), (0.07, 0.05, 0.012), stripe, root, col, 1, rot=(R(-35 + 12 * i), 0, 0))
    for sd, sx in (("L", 0.05), ("R", -0.05)):
        lp = C.empty(f"Cat_LegFront_{sd}", (sx, -0.06, 0.13), root, col, 0.03)
        C.capsule(f"Cat_FrontLeg_{sd}", (0, 0, -0.06), (0, 0, 0), 0.025, 0.13, fur, lp, col)
        S(f"Cat_FrontPaw_{sd}", (0, -0.015, -0.12), (0.03, 0.04, 0.02), white, lp, col, 1)
        lb = C.empty(f"Cat_LegBack_{sd}", (sx * 1.5, 0.06, 0.08), root, col, 0.03)
        S(f"Cat_Haunch_{sd}", (0, 0, 0), (0.045, 0.08, 0.06), fur, lb, col)
        S(f"Cat_BackPaw_{sd}", (0, -0.06, -0.06), (0.03, 0.045, 0.02), white, lb, col, 1)
    hp = C.empty("Cat_Head", (0, -0.05, 0.29), root, col, 0.05)
    S("Cat_HeadMesh", (0, 0, 0.04), (0.085, 0.075, 0.07), fur, hp, col)
    S("Cat_Muzzle", (0, -0.062, 0.02), (0.04, 0.022, 0.025), white, hp, col, 1)
    S("Cat_Nose", (0, -0.083, 0.032), (0.01, 0.006, 0.007), pink, hp, col, 1)
    for sd, sx, sg in (("L", 0.045, 1), ("R", -0.045, -1)):
        C.cone(f"Cat_Ear_{sd}", (sx, 0.0, 0.105), (0, R(18 * sg), 0), 0.03, 0.004, 0.06, fur, hp, col, 16)
        C.cone(f"Cat_EarIn_{sd}", (sx * 0.98, -0.012, 0.10), (0, R(18 * sg), 0), 0.018, 0.003, 0.04, pink, hp, col, 12)
        S(f"Cat_Eye_{sd}", (0.032 * sg, -0.062, 0.055), (0.012, 0.008, 0.016), eye, hp, col, 1)
        for k, ang in enumerate((-8, 8)):
            C.cylinder(f"Cat_Whisker_{sd}{k}", (0.07 * sg, -0.065, 0.025 + 0.004 * k), (0, R(90), R(ang * sg)), 0.0015, 0.06,
                       white, hp, col, bevel=0.0, verts=6)
    # tail: tapered bevelled curve curling up along the right side (parented to the Cat_Tail pivot)
    tp = C.empty("Cat_Tail", (-0.04, 0.15, 0.04), root, col, 0.04)
    cu = bpy.data.curves.new("Cat_TailCurve", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.022
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    pts = [(0, 0, 0), (-0.06, 0.02, 0.0), (-0.12, -0.04, 0.02), (-0.14, -0.13, 0.08), (-0.12, -0.18, 0.16)]
    radii = [1.0, 0.95, 0.85, 0.75, 0.6]
    sp.bezier_points.add(len(pts) - 1)
    for bp, co, rr in zip(sp.bezier_points, pts, radii):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = rr
    tail = bpy.data.objects.new("Cat_TailMesh", cu)
    cu.materials.append(fur)
    col.objects.link(tail)
    tail.parent = tp
    C.sphere("Cat_TailTip", (-0.12, -0.18, 0.16), (0.016, 0.016, 0.02), stripe, tp, col, 1)
    root["note"] = "sitting cat ~0.36 m tall, faces -Y. Pivots: Cat_Head, Cat_Tail, Cat_LegFront_L/R, Cat_LegBack_L/R"


# ---------------------------------------------------------------- guling
def wrap_on_cylinder(obj, radius, y_front):
    """Bend a flat (XZ) mesh lying at y ~ y_front around a vertical cylinder of `radius` centred at the origin."""
    me = obj.data
    for v in me.vertices:
        d = v.co.y - y_front          # >0 goes inward
        th = v.co.x / radius
        rr = radius - d
        v.co.x = rr * math.sin(th)
        v.co.y = -rr * math.cos(th)


def build_guling():
    col = new_col("PROP_Guling")
    root = C.empty("PROP_Guling_Root", (0, 0, 0), None, col, 0.25, "CIRCLE")
    cover = C.make_surface_mat("Guling_Cover", (0.94, 0.93, 0.90), 0.85, "stripe", (0.35, 0.50, 0.80), scale=1.4)
    tie = C.make_clay_mat("Guling_Tie", (0.35, 0.50, 0.80), 0.7, 0.0)
    frame = C.make_clay_mat("Guling_GlassesFrame", (0.06, 0.05, 0.05), 0.35, 0.0, 0.01)
    lens = bpy.data.materials.new("Guling_GlassesLens")
    lens.use_nodes = True
    lb = lens.node_tree.nodes["Principled BSDF"]
    lb.inputs["Base Color"].default_value = (0.8, 0.9, 1.0, 1)
    lb.inputs["Roughness"].default_value = 0.03
    lb.inputs["Alpha"].default_value = 0.25
    C.set_blended(lens)
    paper = C.make_clay_mat("Guling_TagPaper", (0.97, 0.96, 0.90), 0.75, 0.0, 0.01)
    ink = C.make_clay_mat("Guling_TagInk", (0.75, 0.08, 0.08), 0.6, 0.0, 0.0)
    peci_m = C.make_clay_mat("Clay_Peci", (0.02, 0.02, 0.022), 0.85, 0.0, 0.04)

    RAD, H = 0.13, 1.02
    prof = [(0.0, 0.0), (0.06, 0.006), (0.10, 0.025), (0.118, 0.05), (0.105, 0.075), (0.125, 0.11), (RAD, 0.2),
            (RAD, 0.82), (0.125, 0.91), (0.105, 0.945), (0.118, 0.97), (0.10, 0.995), (0.06, 1.014), (0.0, H)]
    body = C.lathe("Guling_Body", prof, cover, root, col, 48, 1.0, 0.0, 2)
    for nm, z in (("Bot", 0.075), ("Top", 0.945)):
        C.torus(f"Guling_Tie_{nm}", (0, 0, z), (0, 0, 0), 0.105, 0.012, tie, root, col, 40, 10)
        for k, ang in enumerate((-25, 25)):
            C.sphere(f"Guling_TieBow_{nm}_{k}", (0.03 * (1 if k else -1), -0.115, z), (0.03, 0.012, 0.018), tie, root, col, 1,
                     rot=(0, R(ang), 0))

    # glasses (torus lenses, bridge, temples wrapping to the sides)
    gz, gy = 0.80, -RAD - 0.012
    for sd, sx in (("L", 0.062), ("R", -0.062)):
        C.torus(f"Guling_GlassRim_{sd}", (sx, gy, gz), (R(90), 0, 0), 0.050, 0.0075, frame, root, col, 40, 10)
        lz = C.cylinder(f"Guling_GlassLens_{sd}", (sx, gy, gz), (R(90), 0, 0), 0.048, 0.003, lens, root, col, bevel=0.0)
        tp = C.cylinder(f"Guling_GlassTemple_{sd}", (math.copysign(RAD + 0.006, sx), -0.04, gz + 0.01), (R(90), 0, 0),
                        0.0055, 0.15, frame, root, col, bevel=0.0, verts=10)
        C.sphere(f"Guling_GlassHinge_{sd}", (math.copysign(0.113, sx), gy + 0.008, gz + 0.008), (0.012, 0.012, 0.008), frame, root, col, 1)
    C.cylinder("Guling_GlassBridge", (0, gy - 0.002, gz + 0.012), (0, R(90), 0), 0.006, 0.03, frame, root, col, bevel=0.0, verts=10)

    # curved name tag "KANG / GULING"
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=2, size=1.0, location=(0, 0, 0), rotation=(R(90), 0, 0))
    tag_ob = bpy.context.active_object
    tag_ob.scale = (0.21, 0.125, 1)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for v in tag_ob.data.vertices:
        v.co.y = -RAD - 0.004
        v.co.z += 0.56
    wrap_on_cylinder(tag_ob, RAD + 0.004, -RAD - 0.004)
    tag_ob.name = "Guling_NameTag"
    tag_ob.data.materials.append(paper)
    so = tag_ob.modifiers.new("Solid", "SOLIDIFY")
    so.thickness = 0.003
    so.offset = 1.0
    C.link_to(tag_ob, col)
    tag_ob.parent = root
    for li, (word, z) in enumerate((("KANG", 0.59), ("GULING", 0.535))):
        t = C.text_obj(f"Guling_TagText_{li}", word, (0, -RAD - 0.010, z), (R(90), 0, 0), 0.046, ink, col, None, extrude=0.0015)
        bpy.context.view_layer.objects.active = t
        for o in bpy.context.selected_objects:
            o.select_set(False)
        t.select_set(True)
        bpy.ops.object.convert(target="MESH")
        t = bpy.context.active_object
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        wrap_on_cylinder(t, RAD + 0.010, -RAD - 0.010)
        t.parent = root
    # peci for S14 (hidden by default; props_api.guling_peci(True))
    peci = C.cylinder("Guling_Peci", (0, 0.0, 0.985), (R(-4), 0, 0), 1.0, 1.0, peci_m, root, col, bevel=0.01, verts=48)
    peci.scale = (0.125, 0.12, 0.085)
    peci["fx"] = "peci"
    peci.hide_render = peci.hide_viewport = True
    root["note"] = "upright guling 1.02 m, faces -Y, glasses at z 0.80, name tag z 0.56; Guling_Peci obj['fx']='peci'"


# ---------------------------------------------------------------- flash
def build_flash():
    col = new_col("FX_Flash")
    root = C.empty("FX_Flash_Root", (0, 0, 1.0), None, col, 0.2, "SPHERE")
    root["flash"] = 1.0
    m = bpy.data.materials.new("FX_Flash_White")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(em.outputs["Emission"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    C.set_blended(m)
    card = C.plane("FX_Flash_Card", (0, 0, 0), (1.2, 2.2), m, col, root, rot=(R(90), 0, 0))
    ld = bpy.data.lights.new("FX_Flash_Light", "POINT")
    ld.color = (1.0, 0.98, 0.95)
    ld.shadow_soft_size = 0.05
    lo = bpy.data.objects.new("FX_Flash_Light", ld)
    col.objects.link(lo)
    lo.parent = root
    lo.location = (0, -0.3, 0)

    def drive(idb, path, expr):
        fc = idb.driver_add(path)
        drv = fc.driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "f"
        var.targets[0].id = root
        var.targets[0].data_path = '["flash"]'
        drv.expression = expr

    drive(mx.inputs["Fac"], "default_value", "min(1.0, f)")
    drive(em.inputs["Strength"], "default_value", "f * 12.0")
    drive(ld, "energy", "f * 1500.0")
    root["note"] = ("parent FX_Flash_Root to the shot camera ~0.3 m in front (card faces -Y; rotate to face camera); "
                    "animate root['flash'] 0 -> 1 -> 0 over ~6-10 frames; card alpha, emission and light follow by driver")


# ---------------------------------------------------------------- 3-box diagram overlay
def build_diagram():
    col = new_col("OVL_Diagram3")
    root = C.empty("OVL_Diagram3_Root", (0, 0, 1.0), None, col, 0.3)
    m_white = C.make_emit_mat("OVL_White", (1, 1, 1), 2.5)
    m_red = C.make_emit_mat("OVL_Red", (1.0, 0.08, 0.06), 3.0)
    m_redfill = C.make_emit_mat("OVL_RedFill", (0.9, 0.05, 0.05), 1.2, alpha=0.55)
    m_icon = C.make_clay_mat("OVL_IconClay", (0.95, 0.92, 0.88), 0.6, 0.02, 0.01)
    m_icon_red = C.make_clay_mat("OVL_IconRed", (0.95, 0.25, 0.2), 0.6, 0.02, 0.01)
    W, H, T = 0.52, 0.72, 0.035
    for i, x in enumerate((-0.62, 0.0, 0.62)):
        mid = i == 1
        mf = m_red if mid else m_white
        grp = C.empty(f"OVL_Box_{i}", (x, 0, 0), root, col, 0.1)
        for nm, loc, sc in (("T", (0, 0, H / 2), (W + T, T, T)), ("B", (0, 0, -H / 2), (W + T, T, T)),
                            ("L", (-W / 2, 0, 0), (T, T, H)), ("R", (W / 2, 0, 0), (T, T, H))):
            C.box(f"OVL_Box_{i}_{nm}", loc, sc, mf, col, grp, bevel=0.008)
        if mid:
            C.plane("OVL_Box_1_Fill", (0, 0.02, 0), (W, H), m_redfill, col, grp, rot=(R(90), 0, 0))
        mi = m_icon_red if mid else m_icon
        C.sphere(f"OVL_Icon_{i}_Head", (0, -0.03, 0.12), (0.085, 0.07, 0.085), mi, grp, col)
        C.sphere(f"OVL_Icon_{i}_Body", (0, -0.03, -0.12), (0.13, 0.07, 0.15), mi, grp, col)
    root["note"] = "faces -Y, 1.8 m wide. Middle box (OVL_Box_1, material OVL_Red/OVL_RedFill) is the 'di tengah' slot"


# ---------------------------------------------------------------- old family photo
# ---------------------------------------------------------------- banana (S22)
def build_pisang():
    col = new_col("PROP_Pisang")
    root = C.empty("PROP_Pisang_Root", (0, 0, 0), None, col, 0.1)
    peel = C.make_clay_mat("Pisang_Peel", (0.98, 0.78, 0.10), 0.55, 0.04, 0.03)
    tip = C.make_clay_mat("Pisang_Tip", (0.30, 0.20, 0.08), 0.7, 0.0)
    cu = bpy.data.curves.new("Pisang_Curve", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.024
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    pts = [(-0.10, 0, 0.035), (-0.05, 0, 0.008), (0.0, 0, 0.0), (0.05, 0, 0.008), (0.10, 0, 0.04)]
    rad = [0.25, 0.85, 1.0, 0.85, 0.35]
    sp.bezier_points.add(len(pts) - 1)
    for bp, co, r in zip(sp.bezier_points, pts, rad):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = r
    ob = bpy.data.objects.new("Pisang_Body", cu)
    cu.materials.append(peel)
    col.objects.link(ob)
    ob.parent = root
    C.cylinder("Pisang_Stem", (0.106, 0, 0.047), (0, R(60), 0), 0.008, 0.035, tip, root, col, bevel=0.0, verts=10)
    C.sphere("Pisang_TipEnd", (-0.103, 0, 0.037), (0.008, 0.008, 0.008), tip, root, col, 1)
    root["note"] = "banana 0.24 m along X, curved up at both ends; parent PROP_Pisang_Root to a hand/arm"


# ---------------------------------------------------------------- clay map SE/E Asia (S17)
def ll(lon, lat):
    return ((lon - 120.0) * 0.05, (lat - 20.0) * 0.05)


LANDS = {
    "Mainland": [(95, 28), (97, 16), (98, 8), (100, 6), (103, 1.5), (104, 1.3), (103.5, 4), (103, 10), (105, 8.6), (106.5, 9.5),
                 (109, 11.5), (109, 15), (106.5, 18), (106, 20.5), (108, 21.5), (110, 21), (111, 21.5), (114, 22.3), (117, 23.5),
                 (119.5, 26), (121.5, 30), (121, 32), (120, 34.5), (119, 35), (122, 37), (121.5, 39), (121.2, 40.8), (124, 40),
                 (125, 38), (126.5, 37.5), (126.5, 34.5), (129, 35), (129.5, 37), (128, 39), (130, 42.5), (131, 45), (135, 48),
                 (140, 50), (140, 52), (92, 52), (92, 28)],
    "Honshu": [(130.9, 34), (132, 35.5), (135, 35.7), (136, 37), (137, 37.5), (139, 38), (140, 40), (141.5, 41.3), (142, 39.5),
               (141, 37), (140.8, 35.7), (140, 35), (139, 34.8), (137, 34.5), (135.5, 33.5), (134, 34.3), (132, 33.8)],
    "Kyushu": [(129.7, 33.5), (131, 34), (132, 33), (131.3, 31.3), (130.2, 31.2)],
    "Shikoku": [(132.5, 33.3), (134.6, 34.2), (134.3, 33.3), (133, 32.8)],
    "Hokkaido": [(140, 41.5), (141, 43), (141.5, 45.4), (143, 44.3), (145.5, 43.4), (144, 42.9), (141.5, 42.6)],
    "Taiwan": [(120.2, 23), (121, 25.2), (122, 25), (121, 22)],
    "Hainan": [(108.6, 19), (110.5, 20), (111, 19.5), (109.6, 18.2)],
    "Luzon": [(120, 18.5), (122.2, 18.5), (122, 16), (124, 13), (121.5, 13.8), (120.5, 15)],
    "Mindanao": [(122, 7.5), (124, 9), (126.5, 9), (126.2, 6.5), (125, 5.8), (123, 6.7)],
    "Borneo": [(109, 1.8), (110, 0), (110.5, -3), (114, -4), (116.5, -2), (117.5, 1), (119, 5), (117, 7), (115, 5), (113, 3.2), (111, 2)],
    "Sumatra": [(95.3, 5.6), (98, 4), (104, -2), (106, -5.8), (104.5, -5.9), (101, -2.5), (98.5, 1), (95.3, 4.5)],
    "Java": [(105.2, -6.8), (106, -6), (111, -6.5), (114.5, -7.6), (114.4, -8.5), (108, -7.8)],
    "Sulawesi": [(119.5, -5.5), (120.5, 0.5), (122, 1), (124.5, 1.5), (121.5, 0), (123, -2), (121.5, -4.5), (120.5, -2), (120.5, -5.5)],
}


def build_map():
    import bmesh
    col = new_col("PROP_MapAsia")
    root = C.empty("PROP_MapAsia_Root", (0, 0, 0), None, col, 0.3)
    m_sea = C.make_clay_mat("Map_Sea", (0.30, 0.55, 0.78), 0.6, 0.0, 0.03)
    m_land = C.make_clay_mat("Map_Land", (0.62, 0.78, 0.45), 0.7, 0.03, 0.05)
    m_vn = C.make_clay_mat("Map_LandVietnam", (0.95, 0.75, 0.30), 0.7, 0.03, 0.05)
    m_jp = C.make_clay_mat("Map_LandJepang", (0.95, 0.75, 0.30), 0.7, 0.03, 0.05)
    m_text = C.make_clay_mat("Map_LabelText", (0.98, 0.98, 0.96), 0.5, 0.0, 0.0)
    m_pin = C.make_clay_mat("Map_PinRed", (0.85, 0.10, 0.10), 0.4, 0.0, 0.01)
    C.box("Map_Sea", (0, 0.05, -0.02), (3.0, 3.4, 0.04), m_sea, col, root, bevel=0.02)
    C.box("Map_Frame", (0, 0.05, -0.045), (3.12, 3.52, 0.03), C.make_clay_mat("Map_Frame", (0.45, 0.28, 0.14), 0.6), col, root, bevel=0.01)
    for name, pts in LANDS.items():
        me = bpy.data.meshes.new(f"Map_{name}")
        bm = bmesh.new()
        vs = [bm.verts.new((*ll(*p), 0.0)) for p in pts]
        es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=es)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            if f.normal.z < 0:
                f.normal_flip()
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(f"Map_{name}", me)
        col.objects.link(ob)
        ob.parent = root
        me.materials.append(m_land)
        so = ob.modifiers.new("Solid", "SOLIDIFY")
        so.thickness = 0.035
        so.offset = 1.0
        bev = ob.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.008
        bev.segments = 2
    # highlight blobs over Vietnam + Japan so the lit country reads as a region (materials keyed by shot builder)
    vn = [(102.2, 22.5), (104, 23), (106.5, 22.8), (108, 21.5), (106.5, 18.6), (108.5, 15.8), (109.3, 12), (107.5, 10.5),
          (105, 8.7), (104.6, 10.4), (106.2, 11.2), (107.6, 14.5), (105.6, 16.5), (104.5, 18.8), (103.5, 20.5), (102.2, 21)]
    for name, pts, mat, z in (("Map_HL_Vietnam", vn, m_vn, 0.037), ("Map_HL_Jepang", LANDS["Honshu"], m_jp, 0.037)):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        vs = [bm.verts.new((*ll(*p), z)) for p in pts]
        es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=True, edges=es)
        for f in bm.faces:
            if f.normal.z < 0:
                f.normal_flip()
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        ob.parent = root
        me.materials.append(mat)
        so = ob.modifiers.new("Solid", "SOLIDIFY")
        so.thickness = 0.006
        so.offset = 1.0
    # pins + label pills (pill materials MAP_Label_VN / MAP_Label_JP are emissive: key Emission Strength to blink)
    for key, lon, lat, word, lx in (("VN", 106.0, 16.0, "VIETNAM", -0.22), ("JP", 138.5, 36.5, "JEPANG", 0.0)):
        x, y = ll(lon, lat)
        pin = C.empty(f"Map_Pin_{key}", (x, y, 0.04), root, col, 0.05)
        C.cylinder(f"Map_PinStick_{key}", (0, 0, 0.08), (0, 0, 0), 0.008, 0.16, m_pin, pin, col, bevel=0.0, verts=10)
        C.sphere(f"Map_PinHead_{key}", (0, 0, 0.17), (0.035, 0.035, 0.035), m_pin, pin, col, 2)
        lab = C.empty(f"Map_Label_{key}", (lx, 0.0, 0.34), pin, col, 0.05)
        lab.rotation_euler = (R(-40), 0, 0)
        pill_m = C.make_emit_mat(f"MAP_Label_{key}", (0.92, 0.18, 0.12), 0.25)
        w = 0.085 * len(word) + 0.08
        C.box(f"Map_LabelPill_{key}", (0, 0.012, 0), (w, 0.02, 0.16), pill_m, col, lab, bevel=0.03)
        C.text_obj(f"Map_LabelText_{key}", word, (0, -0.004, 0), (R(90), 0, 0), 0.12, m_text, col, lab, extrude=0.006)
    q = C.text_obj("Map_Question", "?", (0.45, 0.10, 0.45), (R(65), 0, 0), 0.5, C.make_clay_mat("Map_QMark", (0.98, 0.95, 0.85), 0.5),
                   col, root, extrude=0.03)
    root["note"] = ("map in XY (z up), 1 unit = 20 deg; pins Map_Pin_VN/JP; blink by keying MAP_Label_VN/JP node 'Emission' "
                    "Strength (0.25 off, 4 on) and Map_LandVietnam/Jepang colours; Map_Question '?' for S17")


def build_old_photo():
    dio = new_col("PROP_OldPhotoDiorama")
    m_curtain = C.make_surface_mat("Old_Backdrop", (0.45, 0.42, 0.38), 0.9, "fabric", scale=0.5)
    m_floor = C.make_surface_mat("Old_Floor", (0.40, 0.33, 0.26), 0.7, "wood")
    m_chair = C.make_surface_mat("Old_Chair", (0.30, 0.18, 0.10), 0.5, "wood")
    m_plant = C.make_clay_mat("Old_Plant", (0.25, 0.35, 0.22), 0.7)
    C.APPLY_BOX_SCALE = True
    C.box("Old_Backdrop", (0, 1.0, 1.4), (4.0, 0.05, 2.8), m_curtain, dio, bevel=0.0)
    for i in range(9):
        C.cylinder(f"Old_BackdropFold_{i}", (-1.8 + i * 0.45, 0.96, 1.4), (0, 0, 0), 0.06, 2.8, m_curtain, None, dio, bevel=0.0, verts=16)
    C.box("Old_Floor", (0, 0, -0.02), (4.0, 3.0, 0.04), m_floor, dio, bevel=0.0)
    C.box("Old_Chair_Seat", (0, 0.04, 0.42), (0.56, 0.50, 0.06), m_chair, dio, bevel=0.01)
    C.box("Old_Chair_Back", (0, 0.29, 0.85), (0.56, 0.06, 0.80), m_chair, dio, bevel=0.01)
    for i, (x, y) in enumerate(((-0.25, -0.19), (0.25, -0.19), (-0.25, 0.27), (0.25, 0.27))):
        C.box(f"Old_Chair_Leg_{i}", (x, y, 0.20), (0.05, 0.05, 0.40), m_chair, dio, bevel=0.005)
    C.box("Old_Chair_ArmL", (0.30, 0.04, 0.62), (0.06, 0.48, 0.05), m_chair, dio, bevel=0.01)
    C.box("Old_Chair_ArmR", (-0.30, 0.04, 0.62), (0.06, 0.48, 0.05), m_chair, dio, bevel=0.01)
    C.APPLY_BOX_SCALE = False
    C.cylinder("Old_PlantPot", (1.45, 0.6, 0.25), (0, 0, 0), 0.15, 0.5, m_chair, None, dio, bevel=0.01)
    for i in range(6):
        a = i * math.pi / 3
        C.sphere(f"Old_PlantLeaf_{i}", (1.45 + 0.1 * math.cos(a), 0.6 + 0.1 * math.sin(a), 0.75), (0.06, 0.06, 0.25), m_plant, None, dio, 2,
                 rot=(R(20) * math.sin(a), R(-20) * math.cos(a), 0))

    cast = {"KAKEK": ((0, 0.0, 0), "sit"), "FAM_BAPAK": ((-0.55, 0.55, 0), "idle"), "FAM_IBU": ((0.55, 0.55, 0), "idle"),
            "FAM_ANAK1": ((-0.95, 0.15, 0), "idle"), "FAM_ANAK2": ((0.95, 0.15, 0), "idle")}
    for P, (loc, pose) in cast.items():
        root = BC.build_character(P)
        root.location = loc
        BC.apply_pose(P, pose)
        src = bpy.data.collections[BC.SPECS[P]["col"]]
        bpy.context.scene.collection.children.unlink(src)
        dio.children.link(src)
    BC.set_expression("KAKEK", "neutral")
    # stiff formal pose for the standing family: hands down; bapak hand on kakek's chair
    bpy.data.objects["FAM_BAPAK_Shoulder_L"].rotation_euler = (R(-25), 0, R(-8))
    bpy.data.objects["FAM_BAPAK_Elbow_L"].rotation_euler = (R(-30), 0, 0)

    # camera + B/W render of the diorama -> texture for the print
    cd = bpy.data.cameras.new("CAM_OldPhoto")
    cd.lens = 42
    cam = bpy.data.objects.new("CAM_OldPhoto", cd)
    dio.objects.link(cam)
    cam.location = (0, -4.4, 1.05)
    cam.rotation_euler = (R(88), 0, 0)
    lights = []
    for nm, loc, en, sz in (("Old_Key", (-1.5, -3.0, 3.0), 500, 2.5), ("Old_Fill", (2.0, -2.5, 2.0), 180, 3.0)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = en
        ld.size = sz
        lo = bpy.data.objects.new(nm, ld)
        dio.objects.link(lo)
        lo.location = loc
        from mathutils import Vector
        lo.rotation_euler = (Vector((0, 0.3, 1.0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        lights.append(lo)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Old_World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.3
    sc.world = w
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1200, 900
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = 32
    hidden = [c for c in bpy.data.collections if c.name in ("PROP_Phone", "PROP_Cat", "PROP_Guling", "FX_Flash", "OVL_Diagram3", "PROP_Pisang", "PROP_MapAsia")]
    for c in hidden:
        c.hide_render = True
    raw = TEX / "old_photo_raw.png"
    sc.render.filepath = str(raw)
    bpy.ops.render.render(write_still=True)
    for c in hidden:
        c.hide_render = False
    bw = TEX / "old_photo_bw.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-vf",
                    "hue=s=0,eq=contrast=1.15:brightness=0.02,vignette=PI/4.5,noise=alls=10:allf=u", str(bw)], check=True)

    # the print: aged paper card with a white border, sepia-tinted B/W image
    pc = new_col("PROP_OldPhoto")
    root = C.empty("PROP_OldPhoto_Root", (0, 0, 1.0), None, pc, 0.2)
    m_card = C.make_clay_mat("Old_PaperCard", (0.88, 0.82, 0.68), 0.85, 0.0, 0.02)
    m_img = C.make_image_mat("Old_PhotoImage", bw, 0.0, "OLD_PHOTO_IMAGE", sepia=True)
    C.box("OldPhoto_Card", (0, 0.003, 0), (0.48, 0.004, 0.37), m_card, pc, root, bevel=0.002)
    C.plane("OldPhoto_Image", (0, -0.0001, 0.008), (0.42, 0.315), m_img, pc, root, rot=(R(90), 0, 0))
    root["note"] = "48x37 cm print facing -Y; image = assets/tex/old_photo_bw.png (sepia multiply in material)"
    dio_root = bpy.data.objects["KAKEK_Root"]
    dio_root["note"] = "PROP_OldPhotoDiorama: kakek seated centre (pose 'sit'), family standing; CAM_OldPhoto frames it"


def main():
    C.clear_scene()
    write_ui_pngs()
    build_phone()
    build_cat()
    build_guling()
    build_flash()
    build_diagram()
    build_pisang()
    build_map()
    build_old_photo()
    # lay props out side by side so the file reads clearly when opened
    offs = {"PROP_Phone_Root": (-3.0, 0, 1.0), "PROP_Cat_Root": (-2.2, 0, 0), "PROP_Guling_Root": (-1.4, 0, 0),
            "FX_Flash_Root": (-4.5, 0, 1.0), "OVL_Diagram3_Root": (-6.5, 0, 1.0), "PROP_OldPhoto_Root": (3.0, 0, 1.0),
            "PROP_Pisang_Root": (-0.8, 0, 1.0), "PROP_MapAsia_Root": (6.5, 0, 0)}
    for n, loc in offs.items():
        bpy.data.objects[n].location = loc
    txt = bpy.data.texts.new("props_api.py")
    txt.write(PROPS_API)
    txt.use_module = True
    ns = {}
    exec(PROPS_API, ns)
    ns["reset"]()
    C.save_blend(C.ASSETS_DIR / "props_foto.blend")


if __name__ == "__main__":
    main()
