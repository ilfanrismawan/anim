"""
build_ear_brain.py
Fase 2B — Asset Builder: Mekanisme Telinga (Cochlea), Otak Stylized (Prefrontal & Auditory),
dan Gelombang Suara 3D (White Noise Acak vs Pola Nama Emas)
Proyek: D:\Anim\video\panggilan-nama
Standar: Blender 5.2+ Eevee | 1080x1920 (9:16) | 60 FPS | AgX | USE_VOLUME_HAZE = False
Output:
  - D:\Anim\video\panggilan-nama\assets\ear_brain_mechanism.blend
  - D:\Anim\video\panggilan-nama\qa\tmp_ear_brain\qa_01..04.png
"""

import math
import os
import bpy
from mathutils import Vector

PROJECT_DIR = r"D:\Anim\video\panggilan-nama"
ASSETS_DIR = os.path.join(PROJECT_DIR, "assets")
QA_DIR = os.path.join(PROJECT_DIR, "qa", "tmp_ear_brain")
BLEND_OUT = os.path.join(ASSETS_DIR, "ear_brain_mechanism.blend")

FPS = 60
USE_VOLUME_HAZE = False


def f_at(sec: float) -> int:
    return max(1, int(round(sec * FPS)))


def ensure_dirs():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(QA_DIR, exist_ok=True)
    for fname in os.listdir(QA_DIR):
        if fname.lower().endswith(".png"):
            try:
                os.remove(os.path.join(QA_DIR, fname))
            except OSError:
                pass


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name: str, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_to_col(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_smooth(obj):
    if obj.type == "MESH" and obj.data:
        for poly in obj.data.polygons:
            poly.use_smooth = True


def add_subsurf(obj, levels=2):
    mod = obj.modifiers.new(name="Subsurf", type="SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    return mod


def make_organic_mat(
    name: str,
    base_color=(0.82, 0.54, 0.56, 1.0),
    roughness=0.58,
    sss_weight=0.18,
    bump_strength=0.14,
    noise_scale=16.0,
    emission_color=None,
    emission_strength=0.0,
    alpha=1.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (260, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss_weight
    if "Alpha" in bsdf.inputs and alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"

    if emission_color is not None:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    # AO Crevice shading for brain folds & clay feel
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.location = (-260, 220)
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.16
    ao.inputs["Color"].default_value = base_color

    dark_col = (base_color[0] * 0.48, base_color[1] * 0.48, base_color[2] * 0.48, 1.0)
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.location = (0, 200)
    mix_ao.inputs["A"].default_value = dark_col
    mix_ao.inputs["B"].default_value = base_color
    nt.links.new(ao.outputs["AO"], mix_ao.inputs["Factor"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Procedural Gyri/Clay Bump (Noise + Voronoi)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-680, -140)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-380, -80)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Distortion"].default_value = 1.6
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.location = (-380, -300)
    vor.feature = "SMOOTH_F1"
    vor.inputs["Scale"].default_value = noise_scale * 0.65
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    mix_b = nt.nodes.new("ShaderNodeMath")
    mix_b.operation = "MULTIPLY_ADD"
    mix_b.location = (-140, -160)
    mix_b.inputs[1].default_value = 0.55
    nt.links.new(noise.outputs["Fac"], mix_b.inputs[0])
    nt.links.new(vor.outputs["Distance"], mix_b.inputs[2])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.location = (40, -150)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(mix_b.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_curve_tube(name, points, col, mat, bevel_depth=0.012, bevel_res=6, cyclic=False):
    curve_data = bpy.data.curves.new(name=f"{name}_Data", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = bevel_depth
    curve_data.bevel_resolution = bevel_res
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new(type="POLY")
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    spline.use_cyclic_u = cyclic

    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    link_to_col(obj, col)
    return obj


def setup_render_and_world():
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 50
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.render.image_settings.file_format = "PNG"

    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 14
    if hasattr(scene.eevee, "use_gtao"):
        scene.eevee.use_gtao = True

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.1

    # Studio dark-navy science world (USE_VOLUME_HAZE = False)
    world = bpy.data.worlds.new("World_ScienceStudio")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.018, 0.026, 0.048, 1.0)
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def build_brain_asset(col, mats):
    """
    Stylized Clay/Organic Brain centered at (0, 0, 0).
    - Front (-Y) = Prefrontal Cortex (Logika) -> can be dimmed/turned off
    - Sides (+/-X, slightly back) = Auditory Cortex (Pendengaran) -> glows gold/cyan
    """
    root = bpy.data.objects.new("Asset_Brain_Root", None)
    root.location = (0.0, 0.0, 0.0)
    link_to_col(root, col)

    def make_lobe(name, loc, scale, mat, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1.0, location=loc, rotation=rot)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        set_smooth(obj)
        add_subsurf(obj, levels=1)
        obj.data.materials.append(mat)
        link_to_col(obj, col)
        obj.parent = root
        return obj

    # Left & Right Hemispheres (main clay brain lobes)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        # Main parietal/occipital bulk
        make_lobe(f"Brain_Hemi_Main_{side}", (sx * 0.145, 0.05, 0.03), (0.145, 0.255, 0.195), mats["brain_base"])
        # Temporal lower bulge
        make_lobe(f"Brain_Temporal_{side}", (sx * 0.205, 0.01, -0.055), (0.095, 0.165, 0.095), mats["brain_base"], rot=(0, 0, sx * 0.18))
        # Cerebellum at back-bottom
        make_lobe(f"Brain_Cerebellum_{side}", (sx * 0.105, 0.21, -0.135), (0.105, 0.095, 0.075), mats["brain_cerebellum"])

        # Stylized cortical folds (gyri ridges) for unmistakable brain silhouette
        for k in range(5):
            ang = -0.7 + k * 0.35
            pts = []
            for t in range(12):
                u = t / 11.0
                py = -0.18 + u * 0.42
                pz = 0.06 + math.sin(u * math.pi) * 0.145 - abs(ang) * 0.05
                px = sx * (0.08 + math.sin(u * math.pi) * (0.14 + 0.03 * math.cos(k * 1.4)))
                px += sx * 0.015 * math.sin(u * 12.0 + k)
                pts.append((px, py, pz))
            ridge = make_curve_tube(f"Brain_Gyrus_{side}_{k}", pts, col, mats["brain_base"], bevel_depth=0.022, bevel_res=5)
            ridge.parent = root

    # Brainstem
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.052, depth=0.24, location=(0.0, 0.08, -0.22), rotation=(math.radians(14), 0, 0))
    stem = bpy.context.active_object
    stem.name = "Brain_Stem"
    set_smooth(stem)
    stem.data.materials.append(mats["brain_cerebellum"])
    link_to_col(stem, col)
    stem.parent = root

    # Controllable Highlight Zone 1: PREFRONTAL CORTEX (Front -Y) -> Logika
    for side, sx in (("L", -1.0), ("R", 1.0)):
        make_lobe(
            f"Brain_Zone_Prefrontal_{side}",
            (sx * 0.115, -0.195, 0.015),
            (0.115, 0.115, 0.125),
            mats["zone_prefrontal"],
        )

    # Controllable Highlight Zone 2: AUDITORY CORTEX (Side +/-X) -> Pendengaran
    for side, sx in (("L", -1.0), ("R", 1.0)):
        make_lobe(
            f"Brain_Zone_Auditory_{side}",
            (sx * 0.255, 0.015, -0.025),
            (0.062, 0.115, 0.068),
            mats["zone_auditory"],
        )

    # Neural pathway tubes connecting Auditory Cortex -> Prefrontal & Memory Center
    for side, sx in (("L", -1.0), ("R", 1.0)):
        pts = [
            (sx * 0.25, 0.01, -0.02),
            (sx * 0.21, -0.06, 0.04),
            (sx * 0.16, -0.13, 0.04),
            (sx * 0.11, -0.19, 0.02),
        ]
        path = make_curve_tube(f"Neural_Link_{side}", pts, col, mats["neural_glow"], bevel_depth=0.008, bevel_res=4)
        path.parent = root

    return root


def build_ear_cochlea_asset(col, mats):
    """
    Cutaway Ear + Ear Canal + Spiral Cochlea + Auditory Nerve
    Positioned on Right side (+X = 0.55) aligned toward Brain's Auditory Cortex.
    """
    root = bpy.data.objects.new("Asset_Ear_Root", None)
    root.location = (0.58, 0.015, -0.025)
    link_to_col(root, col)

    # Stylized Outer Ear (Pinna) rim curve
    pinna_pts = []
    for i in range(20):
        t = i / 19.0
        ang = math.radians(-110 + t * 265)
        ry = 0.11 * math.cos(ang)
        rz = 0.16 * math.sin(ang)
        rx = 0.24 + 0.025 * math.sin(t * math.pi)
        pinna_pts.append((rx, ry, rz))
    pinna = make_curve_tube("Ear_Pinna_Rim", pinna_pts, col, mats["ear_clay"], bevel_depth=0.026, bevel_res=6)
    pinna.parent = root

    # Ear Canal (open cutaway tube along X axis)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=0.036, depth=0.22, location=(0.11, 0.0, 0.0), rotation=(0, math.radians(90), 0)
    )
    canal = bpy.context.active_object
    canal.name = "Ear_Canal"
    set_smooth(canal)
    canal.data.materials.append(mats["ear_canal"])
    link_to_col(canal, col)
    canal.parent = root

    # Eardrum (Tympanic Membrane) disc
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28, radius=0.042, depth=0.010, location=(0.0, 0.0, 0.0), rotation=(0, math.radians(78), 0)
    )
    drum = bpy.context.active_object
    drum.name = "Ear_Eardrum"
    set_smooth(drum)
    drum.data.materials.append(mats["cochlea_glow"])
    link_to_col(drum, col)
    drum.parent = root

    # Spiral Cochlea (2.5-turn snail shell built as 3D smooth Curve tube)
    cochlea_pts = []
    steps = 64
    for i in range(steps):
        t = i / (steps - 1)
        theta = t * (2.5 * 2.0 * math.pi)
        rad = 0.088 * (1.0 - 0.78 * t)
        cx = -0.10 - 0.055 * t
        cy = rad * math.cos(theta)
        cz = rad * math.sin(theta)
        cochlea_pts.append((cx, cy, cz))
    cochlea = make_curve_tube("Ear_Cochlea_Spiral", cochlea_pts, col, mats["cochlea_glow"], bevel_depth=0.016, bevel_res=6)
    cochlea.parent = root

    # Auditory Nerve bundle connecting Cochlea (-0.15 local) to Brain Auditory Cortex (-0.32 local)
    for k, off_z in enumerate((-0.018, 0.0, 0.018)):
        nerve_pts = [
            (-0.14, 0.0, off_z),
            (-0.22, 0.01 * (k - 1), off_z * 1.1),
            (-0.32, 0.0, off_z * 0.6),
        ]
        nerve = make_curve_tube(f"Ear_Auditory_Nerve_{k}", nerve_pts, col, mats["neural_glow"], bevel_depth=0.009, bevel_res=4)
        nerve.parent = root

    return root


def build_sound_waves(col, mats):
    """
    Two distinct 3D Sound Wave visualizers:
    1. Wave_WhiteNoise_Jagged (chaotic gray-blue jagged wave entering from fan/outside)
    2. Wave_NamePattern_Gold (smooth golden harmonic wave formed inside auditory cortex)
    """
    root = bpy.data.objects.new("Asset_SoundWaves_Root", None)
    root.location = (0.0, 0.0, 0.0)
    link_to_col(root, col)

    # 1. Jagged White Noise Wave (from X = 1.35 entering ear at X = 0.72)
    jagged_pts = []
    for i in range(42):
        t = i / 41.0
        px = 1.45 - t * 0.70
        # Deterministic pseudo-random chaotic spikes
        spike = (
            0.055 * math.sin(t * 37.0)
            + 0.035 * math.cos(t * 71.0)
            + 0.025 * math.sin(t * 113.0)
        )
        py = 0.015 * math.cos(t * 23.0)
        pz = -0.025 + spike
        jagged_pts.append((px, py, pz))
    w_jagged = make_curve_tube("Wave_WhiteNoise_Jagged", jagged_pts, col, mats["wave_noise"], bevel_depth=0.0085, bevel_res=5)
    w_jagged.parent = root

    # 2. Smooth Golden Name Wave (emanating cleanly around Brain Auditory Cortex)
    gold_pts = []
    for i in range(48):
        t = i / 47.0
        px = 0.44 - t * 0.30
        amp = 0.058 * math.sin(t * math.pi)
        pz = -0.025 + amp * math.sin(t * 6.0 * math.pi)
        py = -0.06 - 0.04 * math.sin(t * math.pi)
        gold_pts.append((px, py, pz))
    w_gold = make_curve_tube("Wave_NamePattern_Gold", gold_pts, col, mats["wave_gold"], bevel_depth=0.011, bevel_res=6)
    w_gold.parent = root

    # Floating Memory Spark Nodes around Auditory Cortex (for S16/S17 memory leak)
    spark_coords = [
        (0.28, -0.05, 0.08),
        (0.34, 0.04, 0.05),
        (0.30, -0.09, -0.08),
        (0.40, -0.02, 0.09),
        (0.36, 0.08, -0.06),
    ]
    for i, sc in enumerate(spark_coords):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.018, location=sc)
        sp = bpy.context.active_object
        sp.name = f"Memory_Spark_{i:02d}"
        set_smooth(sp)
        sp.data.materials.append(mats["wave_gold"])
        link_to_col(sp, col)
        sp.parent = root

    return root


def build_studio_lighting(col):
    # 1. Soft Key Light (front-left)
    key_d = bpy.data.lights.new("Light_Science_Key", type="AREA")
    key_d.energy = 65.0
    key_d.color = (0.92, 0.95, 1.0)
    key_d.size = 1.4
    key_o = bpy.data.objects.new("Light_Science_Key", key_d)
    key_o.location = (-1.1, -1.6, 1.1)
    key_o.rotation_euler = (Vector((0.15, 0.0, 0.0)) - key_o.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(key_o, col)

    # 2. Cool Rim Light (back-top for crisp silhouette separation)
    rim_d = bpy.data.lights.new("Light_Science_Rim", type="AREA")
    rim_d.energy = 85.0
    rim_d.color = (0.45, 0.72, 1.0)
    rim_d.size = 1.8
    rim_o = bpy.data.objects.new("Light_Science_Rim", rim_d)
    rim_o.location = (0.2, 1.8, 1.2)
    rim_o.rotation_euler = (Vector((0.15, 0.0, 0.0)) - rim_o.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(rim_o, col)

    # 3. Warm Under-Fill (anti-black-void)
    fill_d = bpy.data.lights.new("Light_Science_Fill", type="AREA")
    fill_d.energy = 22.0
    fill_d.color = (1.0, 0.78, 0.58)
    fill_d.size = 1.6
    fill_o = bpy.data.objects.new("Light_Science_Fill", fill_d)
    fill_o.location = (1.2, -1.2, -0.9)
    fill_o.rotation_euler = (Vector((0.25, 0.0, 0.0)) - fill_o.location).to_track_quat("-Z", "Y").to_euler()
    link_to_col(fill_o, col)


def render_qa_angles(col):
    cam_d = bpy.data.cameras.new("QA_Camera")
    cam_o = bpy.data.objects.new("QA_Camera", cam_d)
    link_to_col(cam_o, col)
    bpy.context.scene.camera = cam_o

    shots = [
        ("qa_01_brain_hero.png", (-0.65, -1.05, 0.35), (0.0, 0.0, -0.02), 45.0),
        ("qa_02_dual_zones.png", (0.72, -1.08, 0.25), (0.05, -0.02, -0.02), 45.0),
        ("qa_03_ear_cochlea.png", (0.58, -0.88, 0.14), (0.58, 0.0, -0.02), 50.0),
        ("qa_04_wave_transform.png", (0.52, -1.65, 0.22), (0.48, 0.0, -0.02), 42.0),
    ]

    for fname, loc, target, lens in shots:
        cam_d.lens = lens
        cam_o.location = Vector(loc)
        cam_o.rotation_euler = (Vector(target) - cam_o.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.render.filepath = os.path.join(QA_DIR, fname)
        bpy.ops.render.render(write_still=True)


def main():
    ensure_dirs()
    clear_scene()
    setup_render_and_world()

    col_brain = get_or_create_collection("Asset_Brain_Anatomy")
    col_ear = get_or_create_collection("Asset_Ear_Anatomy")
    col_waves = get_or_create_collection("Asset_SoundWaves")
    col_light = get_or_create_collection("Lighting_ScienceStudio")
    col_qa = get_or_create_collection("QA_Cameras")

    mats = {
        "brain_base": make_organic_mat("Mat_BrainBase", (0.76, 0.48, 0.52, 1.0), roughness=0.62, sss_weight=0.22, bump_strength=0.18, noise_scale=18.0),
        "brain_cerebellum": make_organic_mat("Mat_BrainCerebellum", (0.62, 0.38, 0.44, 1.0), roughness=0.66, sss_weight=0.18, bump_strength=0.22, noise_scale=24.0),
        "zone_prefrontal": make_organic_mat(
            "Mat_ZonePrefrontal",
            (0.28, 0.68, 0.98, 1.0),
            roughness=0.45,
            sss_weight=0.15,
            bump_strength=0.12,
            emission_color=(0.25, 0.72, 1.0, 1.0),
            emission_strength=1.8,
        ),
        "zone_auditory": make_organic_mat(
            "Mat_ZoneAuditory",
            (1.0, 0.72, 0.22, 1.0),
            roughness=0.42,
            sss_weight=0.15,
            bump_strength=0.12,
            emission_color=(1.0, 0.74, 0.20, 1.0),
            emission_strength=2.2,
        ),
        "ear_clay": make_organic_mat("Mat_EarClay", (0.85, 0.64, 0.52, 1.0), roughness=0.68, sss_weight=0.20, bump_strength=0.06, noise_scale=14.0),
        "ear_canal": make_organic_mat("Mat_EarCanal", (0.58, 0.32, 0.34, 1.0), roughness=0.60, sss_weight=0.15, bump_strength=0.08),
        "cochlea_glow": make_organic_mat(
            "Mat_CochleaGlow",
            (0.42, 0.88, 0.82, 1.0),
            roughness=0.38,
            bump_strength=0.05,
            emission_color=(0.30, 0.88, 0.84, 1.0),
            emission_strength=1.5,
        ),
        "neural_glow": make_organic_mat(
            "Mat_NeuralGlow",
            (0.55, 0.85, 1.0, 1.0),
            roughness=0.35,
            bump_strength=0.02,
            emission_color=(0.45, 0.82, 1.0, 1.0),
            emission_strength=1.7,
        ),
        "wave_noise": make_organic_mat(
            "Mat_WaveWhiteNoise",
            (0.70, 0.78, 0.90, 1.0),
            roughness=0.35,
            bump_strength=0.02,
            emission_color=(0.65, 0.78, 0.95, 1.0),
            emission_strength=1.6,
        ),
        "wave_gold": make_organic_mat(
            "Mat_WaveGold",
            (1.0, 0.82, 0.28, 1.0),
            roughness=0.30,
            bump_strength=0.02,
            emission_color=(1.0, 0.80, 0.24, 1.0),
            emission_strength=2.4,
        ),
    }

    build_brain_asset(col_brain, mats)
    build_ear_cochlea_asset(col_ear, mats)
    build_sound_waves(col_waves, mats)
    build_studio_lighting(col_light)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    render_qa_angles(col_qa)
    print(f"[OK] Saved: {BLEND_OUT}")
    print(f"[OK] QA renders saved in: {QA_DIR}")


if __name__ == "__main__":
    main()
