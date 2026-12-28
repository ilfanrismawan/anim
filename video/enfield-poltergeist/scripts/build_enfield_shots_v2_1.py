import bpy
import math
import os
import sys
import numpy as np
from mathutils import Vector, Euler

# ==============================================================================
# KONFIGURASI PROYEK ENFIELD POLTERGEIST V2.1 (15 SHOTS POLISHED, 82.0 DETIK)
# ==============================================================================
BASE_DIR = r"D:\Anim\video\enfield-poltergeist"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SHOTS_DIR = os.path.join(BASE_DIR, "shots_v2")
PREVIEWS_DIR = os.path.join(BASE_DIR, "previews_v2")
RENDERS_DIR = os.path.join(BASE_DIR, "renders_v2")

for d in (SHOTS_DIR, PREVIEWS_DIR, RENDERS_DIR):
    os.makedirs(d, exist_ok=True)

FPS = 30
RES_X = 1080
RES_Y = 1920

SHOT_SPECS = [
    ("S01",  3.0),
    ("S02A", 4.0),
    ("S02B", 6.0),
    ("S03",  6.0),
    ("S04A", 5.0),
    ("S04B", 6.0),
    ("S05A", 6.0),
    ("S05B", 7.0),
    ("S06A", 4.0),
    ("S06B", 5.0),
    ("S07A", 6.0),
    ("S07B", 6.0),
    ("S08A", 5.0),
    ("S08B", 6.0),
    ("S09",  7.0),
]


# ==============================================================================
# HELPER SCENE, VOLUMETRICS, CAMERA & LIGHTING
# ==============================================================================
def reset_scene(total_frames, bg_color=(0.015, 0.020, 0.030), bg_strength=0.45, exposure=0.15):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except Exception:
            pass

    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'

    try:
        scene.eevee.taa_render_samples = 48
        scene.eevee.use_raytracing = True
        scene.eevee.use_volumetric_shadows = True
        scene.eevee.volumetric_tile_size = '4'
    except Exception:
        pass

    world = bpy.data.worlds.new("World_Enfield_V2_1")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*bg_color, 1.0)
        bg.inputs["Strength"].default_value = bg_strength

    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
        scene.view_settings.exposure = exposure
    except Exception:
        pass

    return scene


def add_atmosphere_fog(size=(5.2, 5.2, 3.2), loc=(0, 0.5, 1.5), density=0.018, color=(0.72, 0.78, 0.88)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    fog = bpy.context.active_object
    fog.name = "FX_AtmosphereFog"
    fog.scale = size
    bpy.ops.object.transform_apply(scale=True)

    mat = bpy.data.materials.new("Mat_VolumetricFog")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = 0.52
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    fog.data.materials.append(mat)
    return fog


def append_asset(asset_filename, instance_tag=""):
    blend_path = os.path.join(ASSETS_DIR, f"{asset_filename}.blend")
    if not os.path.exists(blend_path):
        raise FileNotFoundError(f"Asset tidak ditemukan: {blend_path}")

    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)

    col_name = f"COL_{asset_filename}{instance_tag}"
    col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(col)

    root_empty = None
    objs_by_name = {}
    for obj in data_to.objects:
        if obj is not None:
            col.objects.link(obj)
            objs_by_name[obj.name] = obj
            if obj.type == 'EMPTY' and obj.name.startswith("ASSET_"):
                root_empty = obj

    return root_empty, objs_by_name


def create_camera(name="Cam_Main", lens=35.0, loc=(0, -2.0, 1.2), target=(0, 0, 0.8), fstop=2.8):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = fstop

    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = loc

    tgt = bpy.data.objects.new(f"{name}_Target", None)
    tgt.empty_display_size = 0.15
    tgt.location = target
    bpy.context.scene.collection.objects.link(tgt)

    con = cam_obj.constraints.new(type='TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'

    cam_data.dof.focus_object = tgt
    bpy.context.scene.camera = cam_obj
    return cam_obj, tgt


def add_light(name, light_type, energy, color, loc, rot=(0, 0, 0), size=0.6, spot_deg=48.0, spot_blend=0.45, track_target=None):
    ldata = bpy.data.lights.new(name=name, type=light_type)
    ldata.energy = energy
    ldata.color = color
    if light_type == 'AREA':
        ldata.size = size
    elif light_type == 'SPOT':
        ldata.spot_size = math.radians(spot_deg)
        ldata.spot_blend = spot_blend
        ldata.shadow_soft_size = 0.10
    elif light_type == 'POINT':
        ldata.shadow_soft_size = size

    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = loc
    lobj.rotation_euler = rot
    bpy.context.scene.collection.objects.link(lobj)

    if track_target is not None:
        con = lobj.constraints.new(type='TRACK_TO')
        con.target = track_target
        con.track_axis = 'TRACK_NEGATIVE_Z'
        con.up_axis = 'UP_Y'
    return lobj


def add_simple_tripod(loc, top_z=1.08):
    """Tripod hitam ramping untuk menopang kamera Daily Mirror di S06A."""
    mat = bpy.data.materials.new("Mat_TripodMetal")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.04, 0.045, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.35

    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.022, depth=0.08, location=(loc[0], loc[1], top_z - 0.04))
    head = bpy.context.active_object
    head.data.materials.append(mat)
    for ang in (30, 150, 270):
        rad = math.radians(ang)
        lx = loc[0] + math.sin(rad) * 0.22
        ly = loc[1] + math.cos(rad) * 0.22
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12, radius=0.009, depth=top_z + 0.06,
            location=(lx, ly, top_z * 0.5),
            rotation=(math.radians(-16) * math.cos(rad), math.radians(16) * math.sin(rad), 0)
        )
        leg = bpy.context.active_object
        leg.data.materials.append(mat)


def key_loc(obj, frame, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)


def key_rot(obj, frame, rot_deg):
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def iter_action_fcurves(action):
    if action is None:
        return
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    for fc in bag.fcurves:
                        yield fc
    elif hasattr(action, "fcurves"):
        for fc in action.fcurves:
            yield fc


def set_bezier_interpolation(id_block):
    anim = getattr(id_block, "animation_data", None)
    if anim and anim.action:
        for fc in iter_action_fcurves(anim.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'


# ==============================================================================
# BUILDER 15 SHOTS V2.1 (SEMUA BUG V2 SUDAH DIPERBAIKI)
# ==============================================================================
def build_S01(end_f):
    append_asset("room_bedroom_70s")
    dresser, _ = append_asset("chest_of_drawers")
    lamp, _ = append_asset("bedside_lamp")
    bed, _ = append_asset("vintage_bed")

    bed.location = (-1.45, 0.85, 0.0)
    lamp.location = (0.0, 0.0, 1.075)
    lamp.parent = dresser

    cam, tgt = create_camera(lens=35.0, loc=(-0.70, -0.55, 0.48), target=(0.05, 1.65, 0.58), fstop=2.4)
    add_atmosphere_fog(density=0.016)
    add_light("Moon_WinLeft", 'AREA', 48.0, (0.42, 0.62, 1.0), (-2.0, 0.75, 1.6), (math.radians(70), 0, math.radians(-85)), size=1.3)
    add_light("Lamp_WarmLocal", 'POINT', 22.0, (1.0, 0.72, 0.34), (0.0, 1.55, 1.48), size=0.18)
    add_light("Hall_RimRight", 'AREA', 26.0, (1.0, 0.78, 0.48), (1.9, 0.8, 1.5), (math.radians(72), 0, math.radians(82)), size=0.9)

    key_loc(dresser, 1, (-0.30, 1.85, 0.0))
    key_rot(dresser, 1, (0, 0, 0))
    key_loc(dresser, 10, (-0.30, 1.85, 0.0))
    key_loc(dresser, int(end_f * 0.70), (0.36, 1.55, 0.0))
    key_rot(dresser, int(end_f * 0.70), (0, 0, -9.5))
    key_loc(dresser, end_f, (0.44, 1.50, 0.0))
    key_rot(dresser, end_f, (0, 0, -11.0))

    key_loc(cam, 1, (-0.70, -0.55, 0.48))
    key_loc(cam, 15, (-0.67, -0.45, 0.51))
    key_loc(cam, 24, (-0.73, -0.35, 0.45))
    key_loc(cam, end_f, (-0.52, -0.20, 0.52))
    key_loc(tgt, 1, (-0.15, 1.75, 0.58))
    key_loc(tgt, end_f, (0.35, 1.52, 0.62))


def build_S02A(end_f):
    append_asset("enfield_house_exterior")
    add_atmosphere_fog(size=(16.0, 14.0, 9.0), loc=(0, 2.0, 4.0), density=0.015, color=(0.55, 0.68, 0.88))

    cam, tgt = create_camera(lens=34.0, loc=(-2.2, -4.8, 1.45), target=(0.35, 3.2, 3.15), fstop=3.2)
    add_light("Moon_Key", 'AREA', 240.0, (0.45, 0.62, 1.0), (5.5, -4.5, 8.5), (math.radians(48), 0, math.radians(38)), size=5.0)
    add_light("StreetLamp_Amber", 'SPOT', 380.0, (1.0, 0.68, 0.30), (-4.5, -1.8, 4.8), (math.radians(35), 0, math.radians(-30)), spot_deg=65.0, spot_blend=0.6)
    win_l = add_light("JanetWin_Spill", 'POINT', 65.0, (1.0, 0.74, 0.32), (1.2, 2.65, 3.95), size=0.4)

    key_loc(cam, 1, (-2.2, -4.8, 1.45))
    key_loc(cam, end_f, (-0.8, -2.6, 1.95))
    key_loc(tgt, 1, (0.2, 3.2, 2.95))
    key_loc(tgt, end_f, (0.95, 3.0, 3.85))

    for f, e in [(1, 65.0), (52, 65.0), (58, 15.0), (64, 72.0), (end_f, 65.0)]:
        if f <= end_f:
            win_l.data.energy = e
            win_l.data.keyframe_insert(data_path="energy", frame=f)


def build_S02B(end_f):
    # FIX V2.1: Framing lebih rapi agar siluet Janet di ranjang kiri masuk utuh & tidak terpotong
    append_asset("room_bedroom_70s")
    bed_l, _ = append_asset("vintage_bed", "_L")
    bed_r, _ = append_asset("vintage_bed", "_R")
    dresser, _ = append_asset("chest_of_drawers")
    lamp, _ = append_asset("bedside_lamp")
    girl, _ = append_asset("silhouette_girl_sitting")

    bed_l.location = (-1.12, 0.90, 0.0)
    bed_r.location = (1.12, 0.90, 0.0)
    dresser.location = (0.0, 1.88, 0.0)
    lamp.location = (0.0, 1.85, 1.075)
    girl.location = (-1.02, 1.15, 0.06)
    girl.rotation_euler = (0, 0, math.radians(-26))

    cam, tgt = create_camera(lens=26.0, loc=(-0.55, -1.55, 1.25), target=(-0.40, 1.10, 0.82), fstop=2.8)
    add_atmosphere_fog(density=0.015)

    bulb = add_light("Bedside_Bulb", 'POINT', 38.0, (1.0, 0.72, 0.34), (0.0, 1.70, 1.48), size=0.18)
    add_light("Moon_Window", 'AREA', 52.0, (0.42, 0.62, 1.0), (-2.05, 0.75, 1.6), (math.radians(72), 0, math.radians(-85)), size=1.3)
    add_light("Fill_Ambient", 'AREA', 12.0, (0.48, 0.54, 0.75), (0.0, -1.6, 2.0), (math.radians(60), 0, 0), size=2.2)

    key_loc(cam, 1, (-0.55, -1.55, 1.24))
    key_loc(cam, end_f, (0.45, -1.25, 1.18))
    key_loc(tgt, 1, (-0.58, 1.10, 0.85))
    key_loc(tgt, end_f, (0.68, 0.95, 0.62))

    for idx, f in enumerate(range(1, end_f + 1, 10)):
        dx = 0.032 if idx % 2 == 0 else -0.032
        rz = 1.8 if idx % 2 == 0 else -1.8
        key_loc(bed_r, f, (1.12 + dx, 0.90, 0.0))
        key_rot(bed_r, f, (0, 0, rz))

    for f, pwr in [(1, 38.0), (65, 38.0), (70, 5.0), (76, 36.0), (130, 36.0), (136, 4.0), (144, 38.0), (end_f, 34.0)]:
        if f <= end_f:
            bulb.data.energy = pwr
            bulb.data.keyframe_insert(data_path="energy", frame=f)


def build_S03(end_f):
    # FIX V2.1: Lampu lorong dipindah ke DALAM kusen pintu (X=2.08, tidak terhalang WallRight X=2.30!)
    # + celah cahaya hangat menyala di pintu sehingga berkas hangat menyapu lemari yang meluncur!
    append_asset("room_bedroom_70s")
    dresser, _ = append_asset("chest_of_drawers")
    bed, _ = append_asset("vintage_bed")
    bed.location = (-1.35, 0.85, 0.0)

    # Panel celah cahaya lorong hangat di kusen pintu kanan
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(2.16, 0.88, 1.04))
    slit = bpy.context.active_object
    slit.name = "FX_HallwaySlit"
    slit.scale = (0.04, 0.42, 1.98)
    bpy.ops.object.transform_apply(scale=True)
    smat = bpy.data.materials.new("Mat_HallwayGlow")
    smat.use_nodes = True
    bsdf = smat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.82, 0.50, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.76, 0.40, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 9.0
    slit.data.materials.append(smat)

    cam, tgt = create_camera(lens=32.0, loc=(0.35, -1.25, 1.08), target=(0.35, 1.30, 0.72), fstop=2.8)
    add_atmosphere_fog(density=0.024, color=(0.86, 0.80, 0.70))

    # Cahaya lorong hangat masuk terang & dramatis dari pintu kanan menuju lemari!
    add_light("Hallway_DoorBeam", 'SPOT', 260.0, (1.0, 0.76, 0.42), (2.06, 0.88, 1.38), spot_deg=62.0, spot_blend=0.55, track_target=dresser)
    add_light("Hallway_FloorSpill", 'POINT', 48.0, (1.0, 0.74, 0.38), (1.85, 0.85, 1.15), size=0.35)
    add_light("Moon_BackLeft", 'AREA', 45.0, (0.40, 0.60, 1.0), (-2.0, 0.75, 1.6), (math.radians(72), 0, math.radians(-85)), size=1.3)

    key_loc(dresser, 1, (-0.30, 1.82, 0.0))
    key_rot(dresser, 1, (0, 0, 0))
    key_loc(dresser, end_f, (0.82, 1.22, 0.0))
    key_rot(dresser, end_f, (0, 0, -24.0))

    key_loc(cam, 1, (0.28, -1.05, 1.04))
    key_loc(cam, end_f, (0.58, -1.62, 1.16))


def build_S04A(end_f):
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    clip, _ = append_asset("police_clipboard")
    flash, _ = append_asset("police_flashlight")

    desk.location = (0.0, 1.15, 0.0)
    clip.location = (-0.06, 1.10, 0.762)
    clip.rotation_euler = (0, 0, math.radians(10))
    flash.location = (0.20, 1.16, 0.762)
    flash.rotation_euler = (0, 0, math.radians(38))

    cam, tgt = create_camera(lens=48.0, loc=(-0.08, 0.62, 1.22), target=(0.0, 1.10, 0.78), fstop=2.2)
    add_atmosphere_fog(density=0.012)

    add_light("Desk_KeyWarm", 'SPOT', 85.0, (1.0, 0.84, 0.60), (-0.35, 0.75, 1.65), (math.radians(38), 0, math.radians(-22)), spot_deg=48.0, spot_blend=0.55)
    add_light("Blue_PoliceRim", 'AREA', 28.0, (0.35, 0.58, 1.0), (0.85, 1.35, 1.35), (math.radians(65), 0, math.radians(115)), size=1.0)

    key_loc(cam, 1, (-0.18, 0.68, 1.26))
    key_loc(cam, end_f, (0.10, 0.76, 1.12))


def build_S04B(end_f):
    # FIX V2.1: Matikan shadow casting di mesh police_flashlight agar sorot Police_Beam TIDAK PERNAH terhalang di frame 3-4!
    append_asset("room_living_70s")
    chair, _ = append_asset("wooden_chair")
    flashlight, fl_objs = append_asset("police_flashlight")

    for obj in fl_objs.values():
        if obj.type == 'MESH':
            try:
                obj.visible_shadow = False
            except Exception:
                pass

    chair_track = bpy.data.objects.new("Chair_BeamTarget", None)
    chair_track.location = (0.0, 0.0, 0.44)
    bpy.context.scene.collection.objects.link(chair_track)
    chair_track.parent = chair

    cam, tgt = create_camera(lens=30.0, loc=(-0.65, -1.25, 0.78), target=(0.0, 0.95, 0.45), fstop=2.8)
    add_atmosphere_fog(size=(5.4, 5.4, 3.0), loc=(0, 0.5, 1.4), density=0.024, color=(0.76, 0.80, 0.90))

    flashlight.location = (-0.42, -0.78, 0.54)
    con_fl = flashlight.constraints.new(type='TRACK_TO')
    con_fl.target = chair_track
    con_fl.track_axis = 'TRACK_NEGATIVE_Y'
    con_fl.up_axis = 'UP_Z'

    add_light("Police_Beam", 'SPOT', 360.0, (1.0, 0.94, 0.82), (-0.40, -0.58, 0.62), spot_deg=42.0, spot_blend=0.52, track_target=chair_track)
    add_light("Moon_LivWin", 'AREA', 52.0, (0.40, 0.58, 1.0), (2.25, 0.85, 1.65), (math.radians(72), 0, math.radians(88)), size=1.4)
    add_light("Liv_SoftFill", 'AREA', 24.0, (0.50, 0.54, 0.72), (-1.2, -1.6, 2.0), (math.radians(55), 0, math.radians(-25)), size=2.4)

    key_loc(chair, 1, (-0.72, 1.25, 0.02))
    key_rot(chair, 1, (0, 0, 18.0))
    key_loc(chair, 18, (-0.72, 1.25, 0.02))
    key_loc(chair, end_f - 12, (0.68, 0.72, 0.02))
    key_rot(chair, end_f - 12, (0, 0, -24.0))
    key_loc(chair, end_f, (0.76, 0.68, 0.02))

    key_loc(tgt, 1, (-0.55, 1.18, 0.44))
    key_loc(tgt, end_f, (0.62, 0.72, 0.44))


def build_S05A(end_f):
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    rec, rec_objs = append_asset("reel_to_reel_recorder")
    arch, _ = append_asset("archive_stack")

    desk.location = (0.0, 1.05, 0.0)
    rec.location = (-0.02, 1.00, 0.762)
    rec.rotation_euler = (0, 0, math.radians(6))
    arch.location = (0.38, 1.06, 0.762)

    cam, tgt = create_camera(lens=44.0, loc=(-0.22, 0.25, 1.18), target=(-0.02, 0.98, 0.88), fstop=2.4)
    add_atmosphere_fog(density=0.015)

    add_light("Desk_KeyWarm", 'SPOT', 110.0, (1.0, 0.78, 0.44), (-0.45, 0.45, 1.75), (math.radians(42), 0, math.radians(-22)), spot_deg=50.0, spot_blend=0.5)
    add_light("Window_CoolRim", 'AREA', 38.0, (0.42, 0.62, 1.0), (1.8, 1.1, 1.5), (math.radians(72), 0, math.radians(95)), size=1.4)

    pivots = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name and "Pivot" in name]
    for p in pivots:
        key_rot(p, 1, (0, 0, 0))
        key_rot(p, end_f, (0, 0, -900.0))

    needle = rec_objs.get("Recorder_VU_Needle")
    if needle:
        for idx, f in enumerate(range(1, end_f + 1, 6)):
            ang = (-28, 32, -12, 42, -5, 22)[idx % 6]
            key_rot(needle, f, (0, 0, ang))

    key_loc(cam, 1, (-0.28, 0.18, 1.24))
    key_loc(cam, end_f, (-0.06, 0.46, 1.08))


def build_S05B(end_f):
    # FIX V2.1: Putar kursi ke 4° (BUKAN 176°!) agar sandaran kayu di BELAKANG punggung Janet!
    # + Siluet Janet V2.1 yang menyatu utuh & back-lit chiaroscuro gelap dramatis!
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    rec, rec_objs = append_asset("reel_to_reel_recorder")
    chair, _ = append_asset("wooden_chair")
    girl, _ = append_asset("silhouette_girl_sitting")

    desk.location = (-0.25, -0.35, 0.0)
    rec.location = (-0.10, -0.32, 0.762)
    rec.rotation_euler = (0, 0, math.radians(170))
    chair.location = (0.14, 1.32, 0.02)
    chair.rotation_euler = (0, 0, math.radians(4))  # Sandaran di +Y (belakang punggung Janet!)
    girl.location = (0.14, 1.30, 0.02)
    girl.rotation_euler = (0, 0, math.radians(4))

    cam, tgt = create_camera(lens=42.0, loc=(-0.22, -0.92, 1.14), target=(0.14, 1.28, 0.90), fstop=2.2)
    add_atmosphere_fog(density=0.022, color=(0.68, 0.76, 0.90))

    # Chiaroscuro back-rim biru + warm side halus (tanpa front wash yang membuat datar)
    add_light("Chiaro_MoonRim", 'SPOT', 210.0, (0.42, 0.66, 1.0), (1.75, 1.85, 1.95), spot_deg=44.0, spot_blend=0.55, track_target=girl)
    add_light("Chiaro_WarmSide", 'SPOT', 75.0, (1.0, 0.70, 0.34), (-1.55, 1.15, 1.55), spot_deg=48.0, spot_blend=0.6, track_target=girl)
    add_light("Desk_SoftGlow", 'POINT', 12.0, (1.0, 0.76, 0.44), (-0.12, -0.34, 1.12), size=0.18)

    pivots = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name and "Pivot" in name]
    for p in pivots:
        key_rot(p, 1, (0, 0, 0))
        key_rot(p, end_f, (0, 0, -1080.0))

    key_loc(cam, 1, (-0.24, -0.95, 1.14))
    key_loc(cam, end_f, (0.02, -0.10, 1.05))


def build_S06A(end_f):
    # FIX V2.1: Putar retro_camera 162° (membidik ke arah RANJANG, bukan menghadap penonton!) + pasang tripod!
    append_asset("room_bedroom_70s")
    bed, _ = append_asset("vintage_bed")
    dresser, _ = append_asset("chest_of_drawers")
    cam_prop, _ = append_asset("retro_camera")

    bed.location = (0.35, 1.25, 0.0)
    bed.rotation_euler = (0, 0, math.radians(-14))
    dresser.location = (-1.15, 1.85, 0.0)

    cam_pos = (-0.30, -0.18, 1.08)
    cam_prop.location = cam_pos
    cam_prop.rotation_euler = (math.radians(-6), 0, math.radians(162))  # Lensa (-Y) kini mengarah ke +Y (ranjang!)
    add_simple_tripod(cam_pos, top_z=1.08)

    cam, tgt = create_camera(lens=34.0, loc=(-0.62, -0.78, 1.24), target=(0.15, 1.05, 0.82), fstop=2.8)
    add_atmosphere_fog(density=0.016)

    add_light("Room_MoonKey", 'AREA', 78.0, (0.45, 0.65, 1.0), (-2.0, 0.75, 1.65), (math.radians(70), 0, math.radians(-85)), size=1.4)
    add_light("Cam_RimWarm", 'SPOT', 55.0, (1.0, 0.80, 0.52), (0.65, -0.55, 1.68), spot_deg=45.0, spot_blend=0.5, track_target=cam_prop)
    add_light("Room_Fill", 'AREA', 20.0, (0.45, 0.52, 0.75), (0.4, -1.5, 1.9), (math.radians(55), 0, 0), size=2.0)

    key_loc(cam, 1, (-0.65, -0.82, 1.22))
    key_loc(cam, end_f, (-0.42, -0.52, 1.25))


def build_S06B(end_f):
    # FIX V2.1: Siluet Janet melayang V2.1 UTUH MENYATU + kilatan flash terkontrol 220W (NO white blowout!)
    append_asset("room_bedroom_70s")
    bed, _ = append_asset("vintage_bed")
    dresser, _ = append_asset("chest_of_drawers")
    lamp, _ = append_asset("bedside_lamp")
    girl_lev, _ = append_asset("silhouette_girl_levitating")

    bed.location = (0.10, 1.05, 0.0)
    bed.rotation_euler = (0, 0, math.radians(-10))
    dresser.location = (-1.25, 1.85, 0.0)
    lamp.location = (-1.25, 1.82, 1.075)

    cam, tgt = create_camera(lens=30.0, loc=(-0.35, -1.28, 1.05), target=(0.10, 1.02, 1.15), fstop=2.8)
    add_atmosphere_fog(density=0.020)

    add_light("Moon_BedKey", 'AREA', 65.0, (0.45, 0.65, 1.0), (-2.0, 0.75, 1.65), (math.radians(72), 0, math.radians(-85)), size=1.4)
    add_light("Lamp_BackWarm", 'POINT', 22.0, (1.0, 0.72, 0.35), (-1.25, 1.68, 1.48), size=0.18)
    # Flash kamera Daily Mirror tajam & dramatis tanpa membakar putih!
    flash = add_light("DailyMirror_Flash", 'SPOT', 0.0, (0.96, 0.98, 1.0), (-0.30, -1.10, 1.28), spot_deg=64.0, spot_blend=0.55, track_target=girl_lev)

    mid = int(end_f * 0.50)
    key_loc(girl_lev, 1, (0.08, 1.02, -0.10))
    key_rot(girl_lev, 1, (0, 0, -10))
    key_loc(girl_lev, mid, (0.08, 1.02, 0.28))
    key_rot(girl_lev, mid, (4.0, -4.0, -14))
    key_loc(girl_lev, end_f, (0.08, 1.02, 0.16))
    key_rot(girl_lev, end_f, (2.0, -2.0, -12))

    # Peak 220W = foto flash terang kontras tinggi (bayangan tajam di dinding, subjek tetap 100% terbaca!)
    for f, pwr in [(1, 0.0), (mid - 6, 0.0), (mid, 220.0), (mid + 5, 95.0), (mid + 14, 0.0), (end_f, 0.0)]:
        if 1 <= f <= end_f:
            flash.data.energy = pwr
            flash.data.keyframe_insert(data_path="energy", frame=f)

    key_loc(cam, 1, (-0.38, -1.35, 1.00))
    key_loc(cam, end_f, (-0.25, -1.05, 1.12))


def build_S07A(end_f):
    # FIX V2.1: Jarak kamera dijaga agar CCTV tidak terpotong di tepi + mood forensik lebih kontras
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    cctv, _ = append_asset("surveillance_camera")
    spoon, _ = append_asset("bent_spoon")
    clip, _ = append_asset("police_clipboard")

    desk.location = (0.35, 1.25, 0.0)
    spoon.location = (0.28, 1.12, 0.762)
    clip.location = (0.60, 1.18, 0.762)
    cctv.location = (-0.52, 0.25, 0.0)
    cctv.rotation_euler = (0, 0, math.radians(-142))

    cam, tgt = create_camera(lens=32.0, loc=(-1.05, -0.82, 1.32), target=(0.0, 0.85, 1.02), fstop=2.8)
    add_atmosphere_fog(density=0.018, color=(0.55, 0.74, 1.0))

    add_light("CSICOP_ColdKey", 'SPOT', 120.0, (0.65, 0.84, 1.0), (-0.75, 0.15, 2.25), spot_deg=54.0, spot_blend=0.55, track_target=desk)
    add_light("CSICOP_ColdRim", 'SPOT', 110.0, (0.48, 0.74, 1.0), (1.35, 1.55, 1.95), spot_deg=44.0, spot_blend=0.5, track_target=cctv)
    add_light("CSICOP_Fill", 'AREA', 14.0, (0.58, 0.74, 0.96), (0.0, -1.5, 1.8), (math.radians(60), 0, 0), size=2.0)

    key_loc(cam, 1, (-1.12, -0.85, 1.34))
    key_loc(cam, end_f, (-0.78, -0.68, 1.24))


def build_S07B(end_f):
    # FIX V2.1: Turunkan daya lampu macro secara drastis (75W->14W) agar TIDAK overexposed putih!
    # Kilau sendok perak bengkok tampil tajam di atas meja forensik biru gelap.
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    spoon, _ = append_asset("bent_spoon")
    clip, _ = append_asset("police_clipboard")

    desk.location = (0.0, 1.0, 0.0)
    spoon.location = (0.0, 0.92, 0.762)
    spoon.rotation_euler = (0, 0, math.radians(15))
    clip.location = (0.24, 1.05, 0.762)
    clip.rotation_euler = (0, 0, math.radians(-22))

    # Alas kain biru gelap di bawah sendok agar kontras logam perak makin tajam
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.92, 0.761))
    mat_pad = bpy.context.active_object
    mat_pad.scale = (0.34, 0.24, 0.002)
    bpy.ops.object.transform_apply(scale=True)
    pmat = bpy.data.materials.new("Mat_ForensicCloth")
    pmat.use_nodes = True
    bsdf = pmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.06, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    mat_pad.data.materials.append(pmat)

    cam, tgt = create_camera(lens=62.0, loc=(-0.05, 0.54, 0.86), target=(0.0, 0.92, 0.80), fstop=2.4)
    add_atmosphere_fog(density=0.010, color=(0.60, 0.78, 1.0))

    add_light("Macro_ColdKey", 'SPOT', 22.0, (0.72, 0.88, 1.0), (-0.42, 0.55, 1.32), spot_deg=40.0, spot_blend=0.55, track_target=spoon)
    add_light("Macro_SpecRim", 'AREA', 12.0, (0.85, 0.93, 1.0), (0.32, 1.32, 1.12), (math.radians(70), 0, math.radians(145)), size=0.45)
    add_light("Macro_Fill", 'AREA', 4.5, (0.48, 0.68, 0.96), (0.45, 0.52, 1.05), (math.radians(65), 0, math.radians(40)), size=0.7)

    key_loc(cam, 1, (-0.18, 0.58, 0.87))
    key_loc(cam, end_f, (0.14, 0.56, 0.89))


def build_S08A(end_f):
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    arch1, _ = append_asset("archive_stack", "_1")
    arch2, _ = append_asset("archive_stack", "_2")
    rec, _ = append_asset("reel_to_reel_recorder")

    desk.location = (0.0, 1.05, 0.0)
    arch1.location = (-0.18, 0.98, 0.762)
    arch1.rotation_euler = (0, 0, math.radians(8))
    arch2.location = (0.12, 1.12, 0.762)
    arch2.rotation_euler = (0, 0, math.radians(-18))
    rec.location = (0.42, 0.98, 0.762)
    rec.rotation_euler = (0, 0, math.radians(-26))

    cam, tgt = create_camera(lens=42.0, loc=(-0.22, 0.42, 1.24), target=(-0.06, 1.02, 0.82), fstop=2.4)
    add_atmosphere_fog(density=0.012)

    add_light("Arch_WarmKey", 'SPOT', 90.0, (1.0, 0.82, 0.56), (-0.15, 0.65, 1.75), (math.radians(34), 0, 0), spot_deg=52.0, spot_blend=0.55)
    add_light("Arch_CoolFill", 'AREA', 26.0, (0.50, 0.66, 0.95), (1.1, 1.0, 1.5), (math.radians(68), 0, math.radians(80)), size=1.2)

    key_loc(cam, 1, (-0.32, 0.44, 1.25))
    key_loc(cam, end_f, (0.16, 0.40, 1.18))
    key_loc(tgt, 1, (-0.18, 0.98, 0.82))
    key_loc(tgt, end_f, (0.12, 1.05, 0.82))


def build_S08B(end_f):
    # FIX V2.1: Naikkan cahaya bulan & soft fill +45% agar perapian, sofa, & kursi kosong terbaca jelas dan mistis
    append_asset("room_living_70s")
    chair, _ = append_asset("wooden_chair")
    chair.location = (0.25, 0.95, 0.02)
    chair.rotation_euler = (0, 0, math.radians(-28))

    cam, tgt = create_camera(lens=28.0, loc=(-0.65, -1.45, 1.25), target=(0.15, 1.25, 0.88), fstop=2.8)
    add_atmosphere_fog(size=(5.4, 5.4, 3.0), loc=(0, 0.5, 1.4), density=0.022, color=(0.65, 0.76, 0.92))

    add_light("Silent_MoonShaft", 'SPOT', 340.0, (0.46, 0.68, 1.0), (2.25, 0.85, 1.85), spot_deg=56.0, spot_blend=0.6, track_target=chair)
    add_light("Silent_WarmFill", 'AREA', 38.0, (1.0, 0.78, 0.48), (-1.9, -0.5, 1.65), (math.radians(65), 0, math.radians(-58)), size=1.5)
    add_light("Silent_TopAmbient", 'AREA', 16.0, (0.48, 0.58, 0.82), (0.0, 0.5, 2.55), (0, 0, 0), size=2.4)

    key_loc(cam, 1, (-0.75, -1.55, 1.28))
    key_loc(cam, end_f, (0.35, -0.85, 1.15))


def build_S09(end_f):
    # FIX V2.1: Redakan sedikit peak REC_GlowPoint (1.2W -> 0.65W) agar kilau merah tajam & elegan
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    rec, rec_objs = append_asset("reel_to_reel_recorder")
    arch, _ = append_asset("archive_stack")

    desk.location = (0.0, 1.15, 0.0)
    rec.location = (0.0, 1.08, 0.762)
    arch.location = (-0.42, 1.16, 0.762)

    cam, tgt = create_camera(lens=42.0, loc=(0.16, 0.62, 1.04), target=(0.14, 0.98, 0.92), fstop=2.2)
    add_atmosphere_fog(density=0.016)

    key_l = add_light("Ending_FadeKey", 'SPOT', 78.0, (1.0, 0.80, 0.50), (-0.35, 0.55, 1.75), (math.radians(46), 0, math.radians(-22)), spot_deg=48.0, spot_blend=0.55)
    rim_l = add_light("Ending_MoonRim", 'AREA', 26.0, (0.40, 0.58, 0.96), (1.6, 1.2, 1.6), (math.radians(70), 0, math.radians(95)), size=1.3)
    rec_pt = add_light("REC_GlowPoint", 'POINT', 0.65, (1.0, 0.04, 0.04), (0.145, 0.96, 0.94), size=0.04)

    stop_f = int(end_f * 0.42)
    pivots = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name and "Pivot" in name]
    for p in pivots:
        key_rot(p, 1, (0, 0, 0))
        key_rot(p, stop_f, (0, 0, -210.0))
        key_rot(p, end_f, (0, 0, -210.0))

    key_loc(cam, 1, (0.16, 0.62, 1.04))
    key_loc(cam, end_f, (0.0, -0.15, 1.22))
    key_loc(tgt, 1, (0.14, 0.98, 0.92))
    key_loc(tgt, end_f, (0.0, 1.08, 0.88))

    key_l.data.energy = 78.0
    key_l.data.keyframe_insert(data_path="energy", frame=1)
    key_l.data.energy = 6.0
    key_l.data.keyframe_insert(data_path="energy", frame=end_f)
    rim_l.data.energy = 26.0
    rim_l.data.keyframe_insert(data_path="energy", frame=1)
    rim_l.data.energy = 5.0
    rim_l.data.keyframe_insert(data_path="energy", frame=end_f)

    for f in range(1, end_f + 1, 15):
        pwr = 0.65 if (f // 15) % 2 == 0 else 0.06
        rec_pt.data.energy = pwr
        rec_pt.data.keyframe_insert(data_path="energy", frame=f)


SHOT_BUILDERS = {
    "S01":  build_S01,
    "S02A": build_S02A,
    "S02B": build_S02B,
    "S03":  build_S03,
    "S04A": build_S04A,
    "S04B": build_S04B,
    "S05A": build_S05A,
    "S05B": build_S05B,
    "S06A": build_S06A,
    "S06B": build_S06B,
    "S07A": build_S07A,
    "S07B": build_S07B,
    "S08A": build_S08A,
    "S08B": build_S08B,
    "S09":  build_S09,
}


# ==============================================================================
# PREVIEW STRIP (5 FRAME PER SHOT) + MASTER CONTACT SHEET V2.1
# ==============================================================================
def render_shot_strip(scene, shot_id, tile_w=270, tile_h=480):
    scene.render.resolution_x = tile_w
    scene.render.resolution_y = tile_h
    scene.render.resolution_percentage = 100

    f1 = scene.frame_start
    fe = scene.frame_end
    sample_frames = [
        f1,
        max(f1, int(fe * 0.25)),
        max(f1, int(fe * 0.50)),
        max(f1, int(fe * 0.75)),
        fe,
    ]

    strip = np.zeros((tile_h, tile_w * 5, 4), dtype=np.float32)
    tmp_path = os.path.join(PREVIEWS_DIR, f"_tmp_{shot_id}.png")

    for i, fnum in enumerate(sample_frames):
        scene.frame_set(fnum)
        scene.render.filepath = tmp_path
        bpy.ops.render.render(write_still=True)

        img = bpy.data.images.load(tmp_path, check_existing=False)
        px = np.array(img.pixels[:], dtype=np.float32).reshape((tile_h, tile_w, 4))
        strip[:, i * tile_w:(i + 1) * tile_w, :] = px
        bpy.data.images.remove(img)
        if i > 0:
            strip[:, i * tile_w - 2:i * tile_w + 2, :] = [0.12, 0.12, 0.14, 1.0]

    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    out_strip = os.path.join(PREVIEWS_DIR, f"preview_{shot_id}.png")
    s_img = bpy.data.images.new(f"Strip_{shot_id}", width=tile_w * 5, height=tile_h, alpha=True)
    s_img.pixels[:] = strip.ravel()
    s_img.filepath_raw = out_strip
    s_img.file_format = 'PNG'
    s_img.save()
    bpy.data.images.remove(s_img)

    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    return strip


def save_master_contact_sheet(strips, out_path):
    gap = 12
    h, w, _ = strips[0].shape
    n = len(strips)
    total_h = n * h + (n - 1) * gap
    master = np.full((total_h, w, 4), [0.06, 0.06, 0.08, 1.0], dtype=np.float32)

    for idx, st in enumerate(strips):
        row_from_bottom = (n - 1) - idx
        y0 = row_from_bottom * (h + gap)
        master[y0:y0 + h, :, :] = st

    m_img = bpy.data.images.new("Master_Contact_V2_1", width=w, height=total_h, alpha=True)
    m_img.pixels[:] = master.ravel()
    m_img.filepath_raw = out_path
    m_img.file_format = 'PNG'
    m_img.save()
    bpy.data.images.remove(m_img)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    do_previews = "--previews" in args

    all_strips = []
    for shot_id, dur_sec in SHOT_SPECS:
        total_frames = int(round(dur_sec * FPS))
        exp = -0.10 if shot_id == "S07B" else 0.15
        scene = reset_scene(total_frames, exposure=exp)
        SHOT_BUILDERS[shot_id](total_frames)

        for obj in bpy.data.objects:
            set_bezier_interpolation(obj)
            if obj.data:
                set_bezier_interpolation(obj.data)

        shot_path = os.path.join(SHOTS_DIR, f"shot_{shot_id}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=shot_path)
        print(f"[OK] Built V2.1 {shot_path} ({total_frames} frames / {dur_sec:.1f}s)")

        if do_previews:
            st = render_shot_strip(scene, shot_id)
            all_strips.append(st)
            print(f"[QA] Rendered V2.1 strip: preview_{shot_id}.png")

    if do_previews and all_strips:
        master_out = os.path.join(PREVIEWS_DIR, "contact_MASTER_V2_1.png")
        save_master_contact_sheet(all_strips, master_out)
        print(f"\n[DONE] Saved Master QC Sheet V2.1: {master_out}")


if __name__ == "__main__":
    main()
