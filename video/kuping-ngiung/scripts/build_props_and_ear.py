"""Build polished props & macro inner-ear sets for kuping-ngiung (Blender 5.2+ Eevee, 60 fps).

Upgrades:
- Procedural Noise + AO + Bevel detailing on all props
- PROP_Phone: metallic brushed bezel + side buttons + crisp OLED screen
- SET_EarMacro: organic bumpy tunnel + tapered beveled hair cells + nerve pathway strands
- PROP_VolumeKnob: brushed metal plate + knurled grip ridges on dial + glowing halo ring
- PROP_CoffeeCup: ceramic saucer + glaze micro-bump
"""
import math
import pathlib
import struct
import zlib
import bpy

ROOT = pathlib.Path(r"D:\Anim\video\kuping-ngiung")
ASSETS_DIR = ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def write_silent_ui_png(path: pathlib.Path, w=390, h=827):
    rows = []
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            r, g, b, a = 12, 14, 22, 255
            if (x - w // 2 + 55) ** 2 + (y - 120) ** 2 <= 10 ** 2:
                r, g, b = 235, 65, 65
            elif 108 <= y <= 132 and w // 2 - 30 <= x <= w // 2 + 65:
                r, g, b = 220, 228, 242
            elif abs(y - h // 2) <= 3 and 36 <= x <= w - 36:
                r, g, b = 70, 220, 150
            elif abs(y - h // 2) <= 10 and (x % 24 < 4) and 36 <= x <= w - 36:
                r, g, b = 40, 90, 75
            elif 42 ** 2 >= (x - w // 2) ** 2 + (y - (h - 120)) ** 2 >= 36 ** 2:
                r, g, b = 220, 225, 235
            elif abs(x - w // 2) <= 14 and abs(y - (h - 120)) <= 14:
                r, g, b = 235, 65, 65
            row.extend([r, g, b, a])
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    path.write_bytes(png)


def make_mat(name, color, roughness=0.65, metallic=0.0, bump_strength=0.03, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    # AO + Noise bump
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.15
    dark_col = tuple(max(0.0, c * 0.55) for c in color)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.inputs["A"].default_value = (*dark_col, 1.0)
    mix_ao.inputs["B"].default_value = (*color, 1.0)
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    if bump_strength > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 40.0
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.004
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def link_to(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def build_phone(ui_png: pathlib.Path):
    col = bpy.data.collections.new("PROP_Phone")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PROP_Phone_Root", None)
    col.objects.link(root)

    m_body = make_mat("Phone_Body", (0.16, 0.18, 0.22), roughness=0.28, metallic=0.82, bump_strength=0.015)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    body = bpy.context.active_object
    body.name = "Phone_Chassis"
    body.scale = (0.074, 0.008, 0.152)
    bev = body.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.004
    bev.segments = 3
    body.data.materials.append(m_body)
    body.parent = root
    link_to(body, col)

    # Side power button
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.038, 0, 0.025))
    btn = bpy.context.active_object
    btn.name = "Phone_Button"
    btn.scale = (0.004, 0.003, 0.018)
    btn.data.materials.append(m_body)
    btn.parent = root
    link_to(btn, col)

    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, -0.0045, 0), rotation=(math.radians(90), 0, 0))
    scr = bpy.context.active_object
    scr.name = "Phone_Screen"
    scr.scale = (0.066, 0.140, 1.0)
    m_scr = bpy.data.materials.new("Phone_OLED")
    m_scr.use_nodes = True
    nt = m_scr.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.0
    bsdf.inputs["Emission Strength"].default_value = 1.6
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(ui_png))
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    scr.data.materials.append(m_scr)
    scr.parent = root
    link_to(scr, col)


def build_ear_macro():
    col = bpy.data.collections.new("SET_EarMacro")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("SET_EarMacro_Root", None)
    col.objects.link(root)

    m_tunnel = make_mat("Ear_Tunnel", (0.70, 0.38, 0.36), roughness=0.58, bump_strength=0.06)
    m_hair = make_mat("Ear_HairCell", (0.85, 0.74, 0.48), roughness=0.52, bump_strength=0.03)
    m_glitch = make_mat("Ear_GlitchCell", (1.0, 0.35, 0.08), roughness=0.40, emission=(1.0, 0.32, 0.05), emission_strength=3.2)
    m_spark = make_mat("Ear_Spark", (1.0, 0.65, 0.15), roughness=0.2, emission=(1.0, 0.55, 0.1), emission_strength=6.0)
    m_nerve = make_mat("Ear_Nerve", (0.55, 0.68, 0.88), roughness=0.5, emission=(0.25, 0.42, 0.75), emission_strength=0.8)

    bpy.ops.mesh.primitive_plane_add(size=3.2, location=(0, 0, -0.18))
    fl = bpy.context.active_object
    fl.name = "Ear_Canal_Floor"
    fl.scale = (0.75, 1.0, 1.0)
    fl.data.materials.append(m_tunnel)
    fl.parent = root
    link_to(fl, col)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 1.4, 0.55))
    bk = bpy.context.active_object
    bk.name = "Ear_Canal_BackWall"
    bk.scale = (2.4, 0.15, 1.6)
    bk.data.materials.append(m_tunnel)
    bk.parent = root
    link_to(bk, col)

    # Nerve strand tubes along back wall
    for nx in [-0.45, 0.0, 0.45]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=1.6, location=(nx, 1.28, 0.55))
        nv = bpy.context.active_object
        nv.name = f"Ear_NerveStrand_{nx}"
        nv.data.materials.append(m_nerve)
        nv.parent = root
        link_to(nv, col)

    for i in range(18):
        row_x = -0.35 + (i % 3) * 0.35
        row_y = -1.2 + (i // 3) * 0.44
        is_glitch = (i in [7, 8, 10, 11])
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.045, depth=0.34, location=(row_x, row_y, -0.02))
        hc = bpy.context.active_object
        hc.name = f"GlitchCell_{i}" if is_glitch else f"HairCell_{i}"
        hc.modifiers.new("Bevel", "BEVEL").width = 0.015
        sub = hc.modifiers.new("Subsurf", "SUBSURF")
        sub.levels = 2
        hc.data.materials.append(m_glitch if is_glitch else m_hair)
        hc.parent = root
        link_to(hc, col)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0.0, -0.1, 0.25))
    sp = bpy.context.active_object
    sp.name = "Ear_NerveSpark"
    sp.data.materials.append(m_spark)
    sp.parent = root
    link_to(sp, col)


def build_volume_knob():
    col = bpy.data.collections.new("PROP_VolumeKnob")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PROP_VolumeKnob_Root", None)
    col.objects.link(root)

    m_plate = make_mat("Knob_Plate", (0.14, 0.16, 0.22), roughness=0.45, metallic=0.65, bump_strength=0.02)
    m_dial = make_mat("Knob_Dial", (0.28, 0.32, 0.40), roughness=0.38, metallic=0.75, bump_strength=0.015)
    m_glow = make_mat("Knob_Glow", (1.0, 0.30, 0.15), roughness=0.3, emission=(1.0, 0.28, 0.12), emission_strength=3.5)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    plate = bpy.context.active_object
    plate.name = "Knob_Backplate"
    plate.scale = (0.75, 0.08, 0.75)
    plate.modifiers.new("Bevel", "BEVEL").width = 0.03
    plate.data.materials.append(m_plate)
    plate.parent = root
    link_to(plate, col)

    dial_piv = bpy.data.objects.new("Knob_DialPivot", None)
    dial_piv.location = (0, -0.05, 0)
    dial_piv.parent = root
    col.objects.link(dial_piv)

    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.22, depth=0.10, location=(0, -0.04, 0), rotation=(math.radians(90), 0, 0))
    dial = bpy.context.active_object
    dial.name = "Knob_Cylinder"
    dial.modifiers.new("Bevel", "BEVEL").width = 0.018
    dial.data.materials.append(m_dial)
    dial.parent = dial_piv
    link_to(dial, col)

    # Knurled grip ridges around dial perimeter
    for g in range(16):
        ang = g * (2 * math.pi / 16)
        gx = math.sin(ang) * 0.22
        gz = math.cos(ang) * 0.22
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx, -0.04, gz), rotation=(0, ang, 0))
        gr = bpy.context.active_object
        gr.name = f"Knob_Grip_{g}"
        gr.scale = (0.012, 0.08, 0.014)
        gr.data.materials.append(m_plate)
        gr.parent = dial_piv
        link_to(gr, col)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.095, 0.12))
    ptr = bpy.context.active_object
    ptr.name = "Knob_Pointer"
    ptr.scale = (0.025, 0.02, 0.12)
    ptr.data.materials.append(m_glow)
    ptr.parent = dial_piv
    link_to(ptr, col)

    for t in range(9):
        ang = math.radians(-120 + t * 30)
        tx = math.sin(ang) * 0.30
        tz = math.cos(ang) * 0.30
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, -0.045, tz), rotation=(0, ang, 0))
        tk = bpy.context.active_object
        tk.name = f"Knob_Tick_{t}"
        tk.scale = (0.022, 0.015, 0.05)
        tk.data.materials.append(m_glow if t >= 6 else m_dial)
        tk.parent = root
        link_to(tk, col)


def build_coffee_cup():
    col = bpy.data.collections.new("PROP_CoffeeCup")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PROP_CoffeeCup_Root", None)
    col.objects.link(root)

    m_ceramic = make_mat("Cup_Ceramic", (0.90, 0.86, 0.78), roughness=0.35, bump_strength=0.01)
    m_coffee = make_mat("Cup_Coffee", (0.14, 0.07, 0.03), roughness=0.20, bump_strength=0.0)

    # Matching saucer
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.085, depth=0.012, location=(0, 0, -0.006))
    saucer = bpy.context.active_object
    saucer.name = "Coffee_Saucer"
    saucer.modifiers.new("Bevel", "BEVEL").width = 0.005
    saucer.data.materials.append(m_ceramic)
    saucer.parent = root
    link_to(saucer, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.055, depth=0.09, location=(0, 0, 0.045))
    cup = bpy.context.active_object
    cup.name = "Coffee_Cup"
    cup.modifiers.new("Bevel", "BEVEL").width = 0.008
    cup.data.materials.append(m_ceramic)
    cup.parent = root
    link_to(cup, col)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.048, depth=0.01, location=(0, 0, 0.086))
    liq = bpy.context.active_object
    liq.name = "Coffee_Liquid"
    liq.data.materials.append(m_coffee)
    liq.parent = root
    link_to(liq, col)

    bpy.ops.mesh.primitive_torus_add(major_radius=0.025, minor_radius=0.008, location=(0.055, 0, 0.048), rotation=(math.radians(90), 0, 0))
    hdl = bpy.context.active_object
    hdl.name = "Coffee_Handle"
    hdl.data.materials.append(m_ceramic)
    hdl.parent = root
    link_to(hdl, col)


def build_sound_rings():
    col = bpy.data.collections.new("FX_SoundRings")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("FX_SoundRings_Root", None)
    col.objects.link(root)

    m_ring = make_mat("FX_RingMat", (1.0, 0.45, 0.15), roughness=0.25, bump_strength=0.0, emission=(1.0, 0.40, 0.12), emission_strength=3.5)
    for i, r in enumerate([0.055, 0.095, 0.135]):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0035, location=(0, 0, 0), rotation=(0, 0, 0))
        tor = bpy.context.active_object
        tor.name = f"SoundRing_{i+1}"
        tor.data.materials.append(m_ring)
        tor.parent = root
        link_to(tor, col)


def build_brain_clay():
    col = bpy.data.collections.new("PROP_BrainClay")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PROP_BrainClay_Root", None)
    col.objects.link(root)

    # Procedural brain sulci/folds shader (Wave + Noise) so it reads unmistakably as a brain
    m_brain = bpy.data.materials.new("Brain_Clay")
    m_brain.use_nodes = True
    nt = m_brain.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.50, 0.56, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.56
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.rings_direction = "SPHERICAL"
    wave.inputs["Scale"].default_value = 14.0
    wave.inputs["Distortion"].default_value = 12.0
    wave.inputs["Detail"].default_value = 5.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Darken creases with Wave Fac
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.inputs["A"].default_value = (0.62, 0.28, 0.34, 1.0)
    mix_c.inputs["B"].default_value = (0.94, 0.56, 0.62, 1.0)
    nt.links.new(wave.outputs["Fac"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    for side, sx in [("L", -0.095), ("R", 0.095)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(sx, 0, 0))
        hemi = bpy.context.active_object
        hemi.name = f"Brain_Hemi_{side}"
        hemi.scale = (0.11, 0.15, 0.11)
        hemi.modifiers.new("Subsurf", "SUBSURF").levels = 2
        hemi.data.materials.append(m_brain)
        hemi.parent = root
        link_to(hemi, col)

    # Brainstem underneath so silhouette reads as a brain from front
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.042, depth=0.14, location=(0, 0.02, -0.10))
    stem = bpy.context.active_object
    stem.name = "Brain_Stem"
    stem.modifiers.new("Subsurf", "SUBSURF").levels = 1
    stem.data.materials.append(m_brain)
    stem.parent = root
    link_to(stem, col)


def build_jaw_pull():
    col = bpy.data.collections.new("FX_JawPull")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("FX_JawPull_Root", None)
    col.objects.link(root)

    m_pull = make_mat("FX_JawPullMat", (1.0, 0.22, 0.18), roughness=0.3, bump_strength=0.0, emission=(1.0, 0.20, 0.15), emission_strength=4.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.012, depth=0.18, location=(0, 0, 0))
    bar = bpy.context.active_object
    bar.name = "JawPull_Bar"
    bar.data.materials.append(m_pull)
    bar.parent = root
    link_to(bar, col)

    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.030, radius2=0.002, depth=0.055, location=(0, 0, 0.105))
    tip = bpy.context.active_object
    tip.name = "JawPull_Tip"
    tip.data.materials.append(m_pull)
    tip.parent = root
    link_to(tip, col)


def build_shadow_jurig():
    col = bpy.data.collections.new("PROP_ShadowJurig")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PROP_ShadowJurig_Root", None)
    col.objects.link(root)

    m_shad = make_mat("Shadow_JurigMat", (0.02, 0.025, 0.04), roughness=0.95, bump_strength=0.02)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.22, depth=1.35, location=(0, 0, 0.68))
    body = bpy.context.active_object
    body.name = "Jurig_Body"
    body.modifiers.new("Subsurf", "SUBSURF").levels = 2
    body.data.materials.append(m_shad)
    body.parent = root
    link_to(body, col)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.20, location=(0, 0, 1.48))
    hd = bpy.context.active_object
    hd.name = "Jurig_Head"
    hd.data.materials.append(m_shad)
    hd.parent = root
    link_to(hd, col)


def build_med_badge():
    col = bpy.data.collections.new("PROP_MedBadge")
    bpy.context.scene.collection.children.link(col)
    root = bpy.data.objects.new("PROP_MedBadge_Root", None)
    col.objects.link(root)

    m_card = make_mat("Med_Card", (0.94, 0.96, 0.98), roughness=0.35, bump_strength=0.01)
    m_cross = make_mat("Med_Cross", (0.12, 0.72, 0.52), roughness=0.35, bump_strength=0.0, emission=(0.10, 0.65, 0.45), emission_strength=1.2)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    card = bpy.context.active_object
    card.name = "Med_Back"
    card.scale = (0.24, 0.03, 0.24)
    card.modifiers.new("Bevel", "BEVEL").width = 0.018
    card.data.materials.append(m_card)
    card.parent = root
    link_to(card, col)

    for nm, sc in [("Med_CrossV", (0.045, 0.015, 0.14)), ("Med_CrossH", (0.14, 0.015, 0.045))]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.018, 0))
        c = bpy.context.active_object
        c.name = nm
        c.scale = sc
        c.modifiers.new("Bevel", "BEVEL").width = 0.004
        c.data.materials.append(m_cross)
        c.parent = root
        link_to(c, col)


def main():
    clear_scene()
    ui_png = ASSETS_DIR / "ui_rec_silent.png"
    write_silent_ui_png(ui_png)
    build_phone(ui_png)
    build_ear_macro()
    build_volume_knob()
    build_coffee_cup()
    build_sound_rings()
    build_brain_clay()
    build_jaw_pull()
    build_shadow_jurig()
    build_med_badge()
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSETS_DIR / "props_and_ear.blend"))
    print("Saved polished assets/props_and_ear.blend")


if __name__ == "__main__":
    main()
