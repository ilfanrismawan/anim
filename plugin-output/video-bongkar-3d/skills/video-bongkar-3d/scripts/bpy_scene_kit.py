"""bpy_scene_kit — helper Blender (4.2 s/d 5.x) untuk video explainer 3D vertikal.

Pemakaian di script shot:
    import sys; sys.path.append("/path/ke/video-bongkar-3d/scripts")
    from bpy_scene_kit import *
    reset_scene("S01"); setup_render(frames=(1, 90), preview=True)
    add_sky(); add_sun()
    strata_block(size=(8, 6), layers=DEFAULT_STRATA)
    m = mannequin("Kamu", shirt=(0.55, 0.75, 0.95, 1)); m.location = (0, 0, 0)
    cam = add_camera(loc=(0, -9, 2.2), target=(0, 0, 0.6), lens=28)
    arrow_3d((1, -1, 0.2), (2.5, -1, 0.2))
    wall_calendar((-2, 2.9, 1.8), brand="NAMA BRAND", big="5", month="NOVEMBER 2026", day="KAMIS")
    render_frames("renders/shot_01/")

Demo cepat (render 1 frame):
    blender -b -P bpy_scene_kit.py -- --demo --out /tmp/demo --preview          # set kampung/penampang
    blender -b -P bpy_scene_kit.py -- --demo-iphone --out /tmp/demo --preview   # meja servis + layar dibongkar

Sesi Blender live (MCP Blender dari Codex/Claude Code): JANGAN panggil read_factory_settings.
reset_scene() otomatis hanya membuat Scene baru bila Blender tidak headless. Render panjang
pakai render_in_background() agar UI/MCP tidak timeout.
    (atau `python bpy_scene_kit.py --demo ...` bila modul bpy terpasang via pip)

Semua satuan dalam meter. Sumbu: X kanan, Y ke dalam layar (menjauhi kamera), Z atas.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

W, H, FPS = 1080, 1920, 30
RED = (0.84, 0.13, 0.10, 1.0)      # panah merah (sRGB)
WHITE = (0.95, 0.95, 0.95, 1.0)
SKIN = (0.62, 0.43, 0.30, 1.0)
SHIRT = (0.55, 0.74, 0.93, 1.0)
PANTS = (0.48, 0.42, 0.33, 1.0)

# (tebal_m, warna RGBA, nama, skala_noise)
DEFAULT_STRATA = [
    (0.10, (0.55, 0.42, 0.30, 1), "Pasir", 40.0),
    (0.45, (0.33, 0.22, 0.14, 1), "TanahAtas", 12.0),
    (0.80, (0.22, 0.20, 0.18, 1), "TanahPadat", 8.0),
    (0.60, (0.45, 0.20, 0.12, 1), "TanahMerah", 6.0),
]


# ---------------------------------------------------------------- scene/render
def is_live_session():
    """True bila dijalankan di Blender yang sedang terbuka (mis. lewat MCP Blender)."""
    return not bpy.app.background


def new_scene(name="Shot"):
    """Buat Scene baru yang kosong dan jadikan aktif. Aman untuk sesi live: tidak menghapus apa pun.
    Bila nama sudah ada, scene lama dipertahankan dan nama diberi akhiran angka oleh Blender."""
    sc = bpy.data.scenes.new(name)
    sc.unit_settings.system = "METRIC"
    win = getattr(bpy.context, "window", None)
    if win is not None:
        win.scene = sc
    else:
        for w in bpy.context.window_manager.windows:
            w.scene = sc
            break
    return sc


def reset_scene(name="Shot", force_factory=False):
    """Headless (blender -b): reset ke file kosong. Sesi live: TIDAK reset, hanya membuat Scene baru,
    agar pekerjaan user di Blender yang terbuka tidak hilang. force_factory hanya dipakai bila user meminta."""
    if is_live_session() and not force_factory:
        return new_scene(name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = name
    sc.unit_settings.system = "METRIC"
    return sc


def save_blend(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), copy=is_live_session())
    return os.path.abspath(path)


def render_in_background(blend_path, out_dir, scene=None, frames=None, blender_bin=None, wait=False):
    """Simpan & render di proses Blender terpisah (headless) agar sesi live/MCP tidak freeze/timeout.
    Mengembalikan objek Popen (atau returncode bila wait=True). Log ditulis ke out_dir/render.log."""
    import shutil
    import subprocess
    blend_path = save_blend(blend_path)
    os.makedirs(out_dir, exist_ok=True)
    exe = blender_bin or (bpy.app.binary_path if os.path.basename(bpy.app.binary_path or "").lower().startswith("blender") else None) \
        or shutil.which("blender") or "blender"
    cmd = [exe, "-b", blend_path]
    if scene:
        cmd += ["-S", scene]
    cmd += ["-o", os.path.join(os.path.abspath(out_dir), "####"), "-F", "PNG"]
    if frames:
        cmd += ["-s", str(frames[0]), "-e", str(frames[1])]
    cmd += ["-a"]
    log = open(os.path.join(out_dir, "render.log"), "w")
    p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
    return p.wait() if wait else p


def _set_engine(sc, engine):
    items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    if engine.upper().startswith("EEVEE"):
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in items else "BLENDER_EEVEE"
    else:
        sc.render.engine = "CYCLES"


def setup_render(frames=(1, 90), engine="EEVEE", preview=False, samples=None, exposure=-0.6):
    """Render 1080x1920 @30fps, AgX Medium High Contrast, motion blur, PNG 8-bit."""
    sc = bpy.context.scene
    _set_engine(sc, engine)
    r = sc.render
    r.resolution_x, r.resolution_y = W, H
    r.resolution_percentage = 50 if preview else 100
    r.fps, r.fps_base = FPS, 1.0
    sc.frame_start, sc.frame_end = frames
    r.use_motion_blur = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.film_transparent = False
    if sc.render.engine == "CYCLES":
        sc.cycles.samples = samples or (24 if preview else 128)
        sc.cycles.use_denoising = True
        try:
            sc.cycles.device = "GPU"
        except Exception:
            pass
    else:
        ee = sc.eevee
        if hasattr(ee, "taa_render_samples"):
            ee.taa_render_samples = samples or (16 if preview else 64)
        for attr in ("use_raytracing", "use_gtao", "use_shadows"):
            if hasattr(ee, attr):
                setattr(ee, attr, True)
    vs = sc.view_settings
    vs.exposure = exposure
    try:
        vs.view_transform = "AgX"
        for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
            try:
                vs.look = look
                break
            except TypeError:
                continue
    except TypeError:
        vs.view_transform = "Filmic"
    return sc


def render_frames(out_dir, still_frame=None):
    """Render animasi ke out_dir/####.png, atau satu frame bila still_frame diberikan."""
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene
    if still_frame is not None:
        sc.frame_set(still_frame)
        sc.render.filepath = os.path.join(out_dir, f"{still_frame:04d}.png")
        bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = os.path.join(out_dir, "####")
        bpy.ops.render.render(animation=True)


# ---------------------------------------------------------------- materials
def srgb(c):
    """Warna ditulis dalam sRGB (seperti color picker/hex) -> linear untuk Blender."""
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), c[3] if len(c) > 3 else 1.0)


def mat(name, color, rough=0.6, metal=0.0, noise_scale=None, emission=0.0, glass=0.0):
    """Principled material; color dalam sRGB. noise_scale memberi variasi (tanah/beton/kayu)."""
    color = srgb(color)
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if glass:
        key = "Transmission Weight" if "Transmission Weight" in bsdf.inputs else "Transmission"
        bsdf.inputs[key].default_value = glass
        bsdf.inputs["IOR"].default_value = 1.5
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "DITHERED"
        if hasattr(m, "use_raytrace_refraction"):
            m.use_raytrace_refraction = True
    if emission:
        key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        bsdf.inputs[key].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission
    if noise_scale:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = noise_scale
        noise.inputs["Detail"].default_value = 8.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        dark = tuple(c * 0.6 for c in color[:3]) + (1,)
        light = tuple(min(1, c * 1.35) for c in color[:3]) + (1,)
        ramp.color_ramp.elements[0].color = dark
        ramp.color_ramp.elements[1].color = light
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.25
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def assign(obj, material):
    obj.data.materials.clear()
    obj.data.materials.append(material)
    return obj


# ---------------------------------------------------------------- world/light
def add_sky(strength=1.0, sun_elev_deg=55, sun_rot_deg=35, hdri_path=None):
    """Langit siang. Pakai HDRI (Poly Haven) bila hdri_path diberi, jika tidak Sky Texture."""
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    if hdri_path and os.path.exists(hdri_path):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdri_path)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        sky = nt.nodes.new("ShaderNodeTexSky")
        types = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]
        for t in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
            if t in types:
                sky.sky_type = t
                break
        if hasattr(sky, "sun_elevation"):
            sky.sun_elevation = math.radians(sun_elev_deg)
            sky.sun_rotation = math.radians(sun_rot_deg)
        if hasattr(sky, "sun_disc"):
            sky.sun_disc = False
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength * 0.18
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def add_sun(energy=3.2, elev_deg=55, rot_deg=35, angle_deg=1.5):
    d = bpy.data.lights.new("Sun", "SUN")
    d.energy = energy
    d.angle = math.radians(angle_deg)
    o = bpy.data.objects.new("Sun", d)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - elev_deg), 0, math.radians(rot_deg))
    return o


# ---------------------------------------------------------------- camera
def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_camera(name="Cam", loc=(0, -8, 1.6), target=(0, 0, 1), lens=28, fstop=None,
               focus=None, make_active=True, clip_start=0.01):
    """Kamera vertikal. fstop (mis. 1.8) mengaktifkan DOF; focus = objek atau jarak (m).
    Untuk close-up iPhone skala nyata (cm), pakai clip_start=0.001."""
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = clip_start
    cd.sensor_fit = "VERTICAL"
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        if isinstance(focus, bpy.types.Object):
            cd.dof.focus_object = focus
        else:
            cd.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    if make_active:
        bpy.context.scene.camera = cam
    return cam


def cam_move(cam, f0, f1, loc0, loc1, target0=None, target1=None, ease="EASE_IN_OUT"):
    """Dolly/crane/orbit sederhana: keyframe lokasi (+ arah pandang) dari f0 ke f1."""
    for f, loc, tgt in ((f0, loc0, target0), (f1, loc1, target1)):
        cam.location = loc
        if tgt is not None:
            look_at(cam, tgt)
            cam.keyframe_insert("rotation_euler", frame=f)
        cam.keyframe_insert("location", frame=f)
    set_ease(cam, ease)


def set_ease(obj, ease="EASE_IN_OUT"):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    fcurves = getattr(ad.action, "fcurves", None)
    if fcurves is None:  # Blender 5 layered actions
        fcurves = []
        for layer in getattr(ad.action, "layers", []):
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcurves.extend(bag.fcurves)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.easing = "AUTO" if ease == "AUTO" else ease


# ---------------------------------------------------------------- primitives
def box(name, size, loc, material=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
    if material:
        assign(o, material)
    return o


def strata_block(size=(8.0, 6.0), layers=None, top_z=0.0, front_y=None, name="Strata"):
    """Lapisan tanah penampang (cutaway). Tepi depan rata = bidang potong yang dilihat kamera.
    size = (lebar X, kedalaman Y). Mengembalikan list objek lapisan dari atas ke bawah."""
    layers = layers or DEFAULT_STRATA
    sx, sy = size
    cy = 0.0 if front_y is None else front_y + sy / 2
    objs, z = [], top_z
    for i, (th, col, nm, ns) in enumerate(layers):
        o = box(f"{name}_{nm}", (sx, sy, th), (0, cy, z - th / 2),
                mat(f"M_{nm}", col, rough=0.95, noise_scale=ns))
        objs.append(o)
        z -= th
    return objs


def section_cut(target, cutter_size=(20, 20, 20), keep="BACK", plane_y=0.0, apply=False):
    """Belah objek dengan bidang Y=plane_y (Boolean Difference). keep='BACK' membuang bagian
    depan (menghadap kamera di -Y) sehingga interior terlihat seperti penampang."""
    sy = cutter_size[1]
    cy = plane_y - sy / 2 if keep == "BACK" else plane_y + sy / 2
    cutter = box(f"Cutter_{target.name}", cutter_size, (target.location.x, cy, target.location.z))
    cutter.display_type = "WIRE"
    cutter.hide_render = True
    m = target.modifiers.new("SectionCut", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = cutter
    m.solver = "EXACT"
    if apply:
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(cutter)
    return cutter


def arrow_3d(start, end, color=RED, radius=0.05, head_len=0.25, name="Arrow"):
    """Panah 3D solid (badan silinder + kepala kerucut), emisi ringan agar selalu terbaca."""
    s, e = Vector(start), Vector(end)
    d = e - s
    L = d.length
    body_len = max(0.01, L - head_len)
    m = mat(f"M_{name}", color, rough=0.4, emission=0.6)
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=body_len, vertices=24,
                                        location=s + d.normalized() * body_len / 2)
    body = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(radius1=radius * 2.6, depth=head_len, vertices=24,
                                    location=s + d.normalized() * (body_len + head_len / 2))
    head = bpy.context.active_object
    q = d.to_track_quat("Z", "Y")
    for o in (body, head):
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = q
        assign(o, m)
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = name
    return body


def text_3d(txt, loc, size=0.3, color=WHITE, extrude=0.005, rot=(90, 0, 0), name="Text",
            align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = txt
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    for fp in ("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
               os.path.expanduser("~/Library/Fonts/PlusJakartaSans-Bold.ttf"),
               "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(fp):
            cu.font = bpy.data.fonts.load(fp, check_existing=True)
            break
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    o.data.materials.append(mat(f"M_{name}", color, rough=0.5, emission=0.4))
    return o


def measure_line(x, y, z_top, z_bottom, label="10 m", color=WHITE, tick=0.25):
    """Garis ukur vertikal (bracket) + label, untuk adegan kedalaman/tinggi."""
    m = mat("M_Measure", color, rough=0.5, emission=0.5)
    h = z_top - z_bottom
    parts = [box("Measure_V", (0.03, 0.03, h), (x, y, z_bottom + h / 2), m),
             box("Measure_T", (tick, 0.03, 0.03), (x - tick / 2, y, z_top), m),
             box("Measure_B", (tick, 0.03, 0.03), (x - tick / 2, y, z_bottom), m)]
    parts.append(text_3d(label, (x + 0.15, y, z_top - 0.25), size=0.28, color=color,
                         name="Measure_Label", align="LEFT"))
    return parts


def wall_calendar(loc, brand="BRAND", big="1", month="NOVEMBER 2026", day="KAMIS",
                  header=(0.80, 0.18, 0.12, 1), rot_z=0.0):
    """Kalender sobek dinding (header warna brand + tanggal besar). Menghadap -Y."""
    rz = math.radians(rot_z)
    root = bpy.data.objects.new("Calendar", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rz)
    parts = [
        box("Cal_Back", (0.42, 0.02, 0.62), (0, 0, 0), mat("M_CalBack", (0.35, 0.22, 0.12, 1))),
        box("Cal_Header", (0.40, 0.03, 0.14), (0, -0.01, 0.22), mat("M_CalHead", header, 0.5)),
        box("Cal_Page", (0.36, 0.03, 0.42), (0, -0.012, -0.07), mat("M_CalPage", (0.97, 0.97, 0.95, 1), 0.8)),
        text_3d(brand, (0, -0.03, 0.22), size=0.06, name="Cal_Brand"),
        text_3d(month, (0, -0.03, 0.08), size=0.03, color=(0.1, 0.1, 0.1, 1), name="Cal_Month"),
        text_3d(day, (0, -0.03, 0.02), size=0.04, color=(0.1, 0.1, 0.1, 1), name="Cal_Day"),
        text_3d(big, (0, -0.03, -0.12), size=0.2, color=(0.05, 0.05, 0.05, 1), name="Cal_Big"),
    ]
    for p in parts:
        p.parent = root
    return root


def calendar_flip(page_obj, f0, frames=10):
    """Animasi lembar kalender tersobek: berputar ke atas lalu jatuh & menghilang."""
    page_obj.keyframe_insert("rotation_euler", frame=f0)
    page_obj.keyframe_insert("location", frame=f0)
    page_obj.rotation_euler.x += math.radians(-75)
    page_obj.rotation_euler.z += math.radians(25)
    page_obj.location.y -= 0.4
    page_obj.location.z -= 0.6
    page_obj.keyframe_insert("rotation_euler", frame=f0 + frames)
    page_obj.keyframe_insert("location", frame=f0 + frames)
    page_obj.hide_render = False
    page_obj.keyframe_insert("hide_render", frame=f0 + frames - 1)
    page_obj.hide_render = True
    page_obj.keyframe_insert("hide_render", frame=f0 + frames)


# ---------------------------------------------------------------- character
def mannequin(name="Kamu", shirt=SHIRT, pants=PANTS, skin=SKIN, hat=(0.92, 0.90, 0.84, 1),
              height=1.70):
    """Karakter manekin tersegmen dari primitive (placeholder / blocking).
    Untuk animasi kerja yang luwes, ganti dengan karakter ber-rig (Rigify/Mixamo) dengan
    proporsi & warna yang sama. Origin di telapak kaki; menghadap -Y (ke kamera)."""
    s = height / 1.70
    M = {k: mat(f"M_{name}_{k}", c, r) for k, c, r in
         (("skin", skin, 0.7), ("shirt", shirt, 0.8), ("pants", pants, 0.85),
          ("hat", hat, 0.9), ("sandal", (0.92, 0.92, 0.92, 1), 0.6))}
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)

    def seg(nm, size, loc, m, bev=0.02):
        o = box(f"{name}_{nm}", tuple(v * s for v in size), tuple(v * s for v in loc), M[m], bevel=bev * s)
        o.parent = root
        return o

    def ball(nm, r, loc, m, scale=(1, 1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * s, location=tuple(v * s for v in loc),
                                             segments=24, ring_count=12)
        o = bpy.context.active_object
        o.name = f"{name}_{nm}"
        o.scale = scale
        bpy.ops.object.shade_smooth()
        assign(o, M[m])
        o.parent = root
        return o

    for side, x in (("L", -0.1), ("R", 0.1)):
        seg(f"Sandal{side}", (0.11, 0.26, 0.02), (x, -0.03, 0.01), "sandal")
        seg(f"Shin{side}", (0.10, 0.11, 0.40), (x, 0, 0.24), "skin")
        seg(f"Thigh{side}", (0.15, 0.17, 0.30), (x, 0, 0.62), "pants")
        seg(f"UpperArm{side}", (0.10, 0.11, 0.28), (x * 2.35, 0, 1.20), "shirt")
        seg(f"Forearm{side}", (0.08, 0.09, 0.27), (x * 2.35, 0, 0.93), "skin")
        ball(f"Hand{side}", 0.05, (x * 2.35, 0, 0.77), "skin")
    seg("Hips", (0.36, 0.20, 0.16), (0, 0, 0.82), "pants")
    seg("Torso", (0.40, 0.22, 0.46), (0, 0, 1.12), "shirt", bev=0.05)
    seg("Neck", (0.08, 0.08, 0.08), (0, 0, 1.38), "skin")
    ball("Head", 0.12, (0, 0, 1.52), "skin", scale=(0.9, 0.95, 1.1))
    ball("Hat", 0.12, (0, 0, 1.62), "hat", scale=(1.0, 1.0, 0.55))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.2 * s, depth=0.015 * s, location=(0, 0, 1.6 * s))
    brim = bpy.context.active_object
    brim.name = f"{name}_HatBrim"
    assign(brim, M["hat"])
    brim.parent = root
    return root



# ---------------------------------------------------------------- iPhone / bengkel servis
# Skala nyata dalam meter (iPhone 6,1" ≈ 71,5 x 147,6 x 7,8 mm). Ponsel rebah, layar menghadap +Z.
# GENERIK: tanpa logo Apple/merek apa pun. Gunakan model dari Assets/ bila tersedia & lisensinya jelas.
PHONE_SIZE = (0.0715, 0.1476, 0.0078)

# (nama, tebal_m [dibesarkan agar terbaca], warna sRGB, metallic, roughness, emisi[, kaca 0-1])
DISPLAY_STACK = [
    ("KacaPelindung", 0.0011, (0.85, 0.92, 0.98, 1), 0.0, 0.03, 0.0, 0.95),
    ("LapisanSentuh", 0.0004, (0.60, 0.85, 0.80, 1), 0.3, 0.30, 0.0),
    ("Polarizer", 0.0004, (0.20, 0.22, 0.26, 1), 0.0, 0.25, 0.0),
    ("PanelOLED", 0.0006, (0.25, 0.35, 0.95, 1), 0.0, 0.40, 1.2),
    ("PelatBelakang", 0.0006, (0.70, 0.70, 0.72, 1), 1.0, 0.35, 0.0),
]


def rounded_slab(name, size, loc, material, radius=0.008, segments=10):
    """Balok bersudut membulat (badan ponsel, lapisan layar, baterai)."""
    o = box(name, size, loc, material)
    m = o.modifiers.new("Round", "BEVEL")
    m.width = min(radius, min(size[:2]) * 0.45)
    m.segments = segments
    m.limit_method = "ANGLE"
    o.modifiers.new("WN", "WEIGHTED_NORMAL") if hasattr(bpy.types, "WeightedNormalModifier") else None
    try:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth()
    except Exception:
        pass
    return o


def phone_body(name="Ponsel", frame_color=(0.55, 0.56, 0.58, 1), back_color=(0.18, 0.20, 0.24, 1),
               screen_on=False, screen_image=None, loc=(0, 0, 0)):
    """iPhone generik: rangka logam, kaca belakang, layar hitam (atau gambar layar), modul kamera.
    screen_image: path PNG/JPG tangkapan layar (mis. dari Assets/) untuk ditampilkan di layar."""
    sx, sy, sz = PHONE_SIZE
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    frame = rounded_slab(f"{name}_Rangka", (sx, sy, sz), (0, 0, sz / 2),
                         mat(f"M_{name}_Rangka", frame_color, rough=0.25, metal=1.0), radius=0.0095)
    scr_m = mat(f"M_{name}_Layar", (0.02, 0.02, 0.03, 1), rough=0.05)
    if screen_image and os.path.exists(screen_image):
        nt = scr_m.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(screen_image, check_existing=True)
        bsdf = nt.nodes["Principled BSDF"]
        key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        nt.links.new(tex.outputs["Color"], bsdf.inputs[key])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    elif screen_on:
        scr_m = mat(f"M_{name}_LayarNyala", (0.30, 0.45, 0.95, 1), rough=0.05, emission=1.5)
    screen = rounded_slab(f"{name}_Layar", (sx - 0.002, sy - 0.002, 0.0006), (0, 0, sz + 0.0002),
                          scr_m, radius=0.0085)
    back = rounded_slab(f"{name}_KacaBelakang", (sx - 0.0015, sy - 0.0015, 0.0005), (0, 0, -0.0001),
                        mat(f"M_{name}_Belakang", back_color, rough=0.15), radius=0.0088)
    # modul kamera di sisi belakang (z negatif), pojok kiri atas bila dilihat dari belakang
    bump = rounded_slab(f"{name}_ModulKamera", (0.03, 0.03, 0.0012), (sx / 2 - 0.02, sy / 2 - 0.02, -0.0008),
                        mat(f"M_{name}_Bump", back_color, rough=0.12), radius=0.007)
    lens_m = mat(f"M_{name}_Lensa", (0.03, 0.03, 0.05, 1), rough=0.02, metal=0.2)
    ring_m = mat(f"M_{name}_Cincin", frame_color, rough=0.2, metal=1.0)
    parts = [frame, screen, back, bump]
    for i, (dx, dy) in enumerate(((-0.0065, 0.0065), (-0.0065, -0.0065))):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0055, depth=0.0016, vertices=48,
                                            location=(sx / 2 - 0.02 + dx, sy / 2 - 0.02 + dy, -0.0018))
        ring = bpy.context.active_object
        ring.name = f"{name}_CincinLensa{i}"
        assign(ring, ring_m)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0042, depth=0.0005, vertices=48,
                                            location=(sx / 2 - 0.02 + dx, sy / 2 - 0.02 + dy, -0.0027))
        lens = bpy.context.active_object
        lens.name = f"{name}_Lensa{i}"
        assign(lens, lens_m)
        parts += [ring, lens]
    for p in parts:
        p.parent = root
    return root


def display_stack(layers=None, size=None, base_z=0.0, name="Layar"):
    """Tumpukan lapisan layar (rapat). Pakai explode_stack() untuk animasi 'dibongkar'."""
    layers = layers or DISPLAY_STACK
    sx, sy, _ = size or PHONE_SIZE
    objs, z = [], base_z
    for layer in reversed(layers):   # dari bawah ke atas
        nm, th, col, metal, rough, em = layer[:6]
        gl = layer[6] if len(layer) > 6 else 0.0
        o = rounded_slab(f"{name}_{nm}", (sx - 0.002, sy - 0.002, th), (0, 0, z + th / 2),
                         mat(f"M_{name}_{nm}", col, rough=rough, metal=metal, emission=em, glass=gl),
                         radius=0.0085)
        objs.append(o)
        z += th
    return list(reversed(objs))  # urutan atas -> bawah, sama seperti DISPLAY_STACK


def explode_stack(objs, f0, f1, gap=0.012, axis="Z", ease="EASE_IN_OUT"):
    """Animasi exploded view: lapisan merenggang dari f0 ke f1 (lapisan teratas bergerak paling jauh)."""
    idx = "XYZ".index(axis)
    n = len(objs)
    for i, o in enumerate(objs):
        o.keyframe_insert("location", frame=f0)
        o.location[idx] += gap * (n - 1 - i)
        o.keyframe_insert("location", frame=f1)
        set_ease(o, ease)


def battery_pack(loc=(0, 0, 0), size=(0.045, 0.095, 0.005), name="Baterai"):
    """Baterai pouch Li-ion generik (permukaan foil keperakan + konektor flex)."""
    body = rounded_slab(name, size, loc, mat(f"M_{name}", (0.78, 0.78, 0.80, 1), rough=0.35, metal=0.8),
                        radius=0.003, segments=6)
    flex = box(f"{name}_Flex", (0.008, 0.02, 0.0004), (loc[0] + size[0] / 2 - 0.006, loc[1] + size[1] / 2 + 0.008, loc[2]),
               mat("M_Flex", (0.85, 0.55, 0.15, 1), rough=0.4))
    flex.parent = body
    return body


def logic_board(loc=(0, 0, 0), size=(0.03, 0.09, 0.0012), name="PapanLogika"):
    """Papan logika generik: PCB gelap + beberapa chip & shield logam."""
    pcb = box(name, size, loc, mat("M_PCB", (0.10, 0.16, 0.14, 1), rough=0.5))
    chip_m = mat("M_Chip", (0.06, 0.06, 0.07, 1), rough=0.3)
    shield_m = mat("M_Shield", (0.75, 0.75, 0.78, 1), rough=0.3, metal=1.0)
    for i, (dx, dy, w, h, m) in enumerate(((0, 0.025, 0.014, 0.014, chip_m), (0, -0.005, 0.022, 0.018, shield_m),
                                           (0.006, -0.03, 0.01, 0.012, chip_m), (-0.007, -0.03, 0.008, 0.008, chip_m))):
        c = box(f"{name}_Komp{i}", (w, h, 0.0012), (loc[0] + dx, loc[1] + dy, loc[2] + size[2]), m)
        c.parent = pcb
    return pcb


def workbench(size=(0.8, 0.6), color=(0.16, 0.38, 0.52, 1), name="MatServis"):
    """Meja servis: alas anti-statis (default biru) di atas meja kayu. Alas berada di z=0."""
    top = box(f"{name}_Meja", (size[0] * 1.6, size[1] * 1.6, 0.03), (0, 0, -0.016),
              mat("M_MejaKayu", (0.45, 0.30, 0.18, 1), rough=0.6, noise_scale=6))
    pad = box(name, (size[0], size[1], 0.002), (0, 0, -0.001), mat("M_MatESD", color, rough=0.85, noise_scale=120))
    return pad


def studio_light(target=(0, 0, 0), dist=0.6, power=60, size=0.5):
    """Key light softbox + rim light untuk shot meja/makro."""
    out = []
    for nm, off, pw, col in (("Key", (-0.6, -0.8, 1.0), power, (1.0, 0.96, 0.9)),
                             ("Rim", (0.8, 0.9, 0.6), power * 0.6, (0.85, 0.92, 1.0))):
        d = bpy.data.lights.new(nm, "AREA")
        d.energy = pw
        d.size = size
        d.color = col
        o = bpy.data.objects.new(nm, d)
        bpy.context.scene.collection.objects.link(o)
        o.location = Vector(target) + Vector(off).normalized() * dist
        look_at(o, target)
        out.append(o)
    return out


# ---------------------------------------------------------------- demo
def _demo(out_dir, preview):
    reset_scene()
    setup_render(frames=(1, 1), preview=preview)
    add_sky()
    add_sun()
    strata_block(size=(7, 5), front_y=-1.5)
    floor = box("LantaiTanah", (7, 5, 0.06), (0, 1.0, 0.03), mat("M_Lantai", (0.62, 0.45, 0.32, 1), 0.95, noise_scale=30))
    wall = box("DindingBelakang", (7, 0.15, 2.8), (0, 3.4, 1.4), mat("M_Dinding", (0.80, 0.66, 0.50, 1), 0.9, noise_scale=4))
    wl = box("DindingKiri", (0.15, 5, 2.8), (-3.4, 1.0, 1.4), mat("M_Bata", (0.55, 0.25, 0.16, 1), 0.9, noise_scale=20))
    mannequin("Kamu").location = (0.2, 0.6, 0.06)
    mannequin("Tetangga", shirt=(0.3, 0.6, 0.35, 1)).location = (-1.8, 2.4, 0.06)
    arrow_3d((-2.2, -1.55, -0.3), (-0.8, -1.55, -0.3))
    measure_line(1.15, -1.55, 0.0, -1.35, label="1,3 m")
    wall_calendar((-1.0, 3.3, 1.8), brand="BRANDMU", big="5")
    add_camera(loc=(0.3, -7.0, 2.4), target=(0, 0.8, 0.2), lens=24)
    render_frames(out_dir, still_frame=1)


def _demo_iphone(out_dir, preview, frame=40):
    reset_scene("Demo_iPhone")
    setup_render(frames=(1, 48), preview=preview, exposure=-0.3)
    add_sky(strength=0.6)
    workbench()
    studio_light(target=(0, 0, 0.02), dist=0.7, power=40)
    ph = phone_body(loc=(-0.045, 0.02, 0))
    ph.rotation_euler = (0, 0, math.radians(-12))
    stack = display_stack(base_z=0.002)
    for o in stack:
        o.location.x += 0.04
    explode_stack(stack, 1, 40, gap=0.011)
    arrow_3d((0.085, -0.03, 0.03), (0.085, -0.03, 0.06), radius=0.0018, head_len=0.008, name="PanahNaik")
    add_camera(loc=(0.01, -0.36, 0.40), target=(0.0, 0.0, 0.015), lens=50, fstop=5.6,
               focus=stack[2], clip_start=0.001)
    render_frames(out_dir, still_frame=frame)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if "--demo" in argv:
        out = argv[argv.index("--out") + 1] if "--out" in argv else "/tmp/bongkar_demo"
        _demo(out, preview="--preview" in argv)
    if "--demo-iphone" in argv:
        out = argv[argv.index("--out") + 1] if "--out" in argv else "/tmp/bongkar_demo_iphone"
        _demo_iphone(out, preview="--preview" in argv)
