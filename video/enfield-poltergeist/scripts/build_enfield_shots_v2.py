import bpy
import math
import os
import sys
import numpy as np
from mathutils import Vector, Euler

# ==============================================================================
# KONFIGURASI PROYEK ENFIELD POLTERGEIST V2 (15 SHOTS CINEMATIC, TOTAL 82.0 DETIK)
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

# Total durasi tepat 82.0 detik (1:1 cocok dengan enfield_poltergeist_kata_per_kata-v2.srt)
SHOT_SPECS = [
    ("S01",  3.0),  # 00:00 - 00:03 | Hook: Lemari berat terseret sendiri di kamar 70-an
    ("S02A", 4.0),  # 00:03 - 00:07 | BARU: Eksterior 284 Green Street Enfield malam berkabut
    ("S02B", 6.0),  # 00:07 - 00:13 | Interior kamar anak: 2 ranjang, ranjang goyang, lampu kedip, siluet anak
    ("S03",  6.0),  # 00:13 - 00:19 | Sisipan Arab + cahaya lorong dari pintu terbuka, lemari halangi pintu
    ("S04A", 5.0),  # 00:19 - 00:24 | BARU: Laporan tertulis resmi Polwan Carolyn Heeps + senter
    ("S04B", 6.0),  # 00:24 - 00:30 | Ruang tamu 70-an penuh: kursi kayu geser >1m, senter terkunci mengikuti kursi
    ("S05A", 6.0),  # 00:30 - 00:36 | Meja kerja SPR: Recorder spokes berputar, VU meter kuning goyang, mic
    ("S05B", 7.0),  # 00:36 - 00:43 | BARU: Suara "Bill Wilkins" - over-the-mic ke siluet Janet duduk kaku
    ("S06A", 4.0),  # 00:43 - 00:47 | Fotografer Daily Mirror: OTS kamera retro membidik kamar tidur
    ("S06B", 5.0),  # 00:47 - 00:52 | UPGRADE: Siluet Janet MELAYANG di atas ranjang + kilatan flash Daily Mirror
    ("S07A", 6.0),  # 00:52 - 00:58 | BARU: Tim skeptis CSICOP - lighting dingin + kamera pengintai tripod
    ("S07B", 6.0),  # 00:58 - 01:04 | UPGRADE: Macro profil samping sendok perak bengkok tajam (terbaca jelas!)
    ("S08A", 5.0),  # 01:04 - 01:09 | Pengakuan 2%: Dolly arsip koran ber-headline, foto B&W & kaset SPR
    ("S08B", 6.0),  # 01:09 - 01:15 | BARU: 98% di luar kendali - ruang tamu Enfield kosong sunyi & mistis
    ("S09",  7.0),  # 01:15 - 01:22 | Ending Loop: Zoom out recorder melambat/berhenti + lampu REC berkedip
]


# ==============================================================================
# HELPER SCENE, POLISHING (VOLUMETRIC FOG, AGX, DOF, TRACKING LIGHTS)
# ==============================================================================
def reset_scene(total_frames, bg_color=(0.015, 0.020, 0.030), bg_strength=0.45):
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

    # EEVEE Polish settings (kompatibel Blender 5.2)
    try:
        scene.eevee.taa_render_samples = 48
        scene.eevee.use_raytracing = True
        scene.eevee.use_volumetric_shadows = True
        scene.eevee.volumetric_tile_size = '4'
    except Exception:
        pass

    world = bpy.data.worlds.new("World_Enfield_V2")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (*bg_color, 1.0)
        bg.inputs["Strength"].default_value = bg_strength

    # Color management sinematik
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
        scene.view_settings.exposure = 0.15
    except Exception:
        pass

    return scene


def add_atmosphere_fog(size=(5.2, 5.2, 3.2), loc=(0, 0.5, 1.5), density=0.018, color=(0.72, 0.78, 0.88)):
    """Box Volumetric Haze lokal agar cahaya senter, jendela, dan pintu punya efek light shaft sinematik."""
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
        raise FileNotFoundError(f"Asset V2 tidak ditemukan: {blend_path}")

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
# BUILDER 15 SHOTS CINEMATIC (S01 - S09)
# ==============================================================================
def build_S01(end_f):
    # Hook 0-3s: Close-up rendah kamar tidur 70-an (karpet, jendela, bingkai foto), lemari geser mendadak
    append_asset("room_bedroom_70s")
    dresser, _ = append_asset("chest_of_drawers")
    lamp, _ = append_asset("bedside_lamp")
    bed, _ = append_asset("vintage_bed")

    bed.location = (-1.45, 0.85, 0.0)
    lamp.location = (0.0, 0.0, 1.075)
    lamp.parent = dresser  # Lampu ikut bergeser di atas lemari!

    cam, tgt = create_camera(lens=35.0, loc=(-0.70, -0.55, 0.48), target=(0.05, 1.65, 0.58), fstop=2.4)
    add_atmosphere_fog(density=0.016)
    # Moonlight biru dari jendela kiri + hangat dari lampu meja + fill lorong kanan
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

    # Micro camera shake & push-in
    key_loc(cam, 1, (-0.70, -0.55, 0.48))
    key_loc(cam, 15, (-0.67, -0.45, 0.51))
    key_loc(cam, 24, (-0.73, -0.35, 0.45))
    key_loc(cam, end_f, (-0.52, -0.20, 0.52))
    key_loc(tgt, 1, (-0.15, 1.75, 0.58))
    key_loc(tgt, end_f, (0.35, 1.52, 0.62))


def build_S02A(end_f):
    # SCENE BARU (00:03-00:07): Eksterior rumah bata 284 Green Street, Enfield malam berkabut
    append_asset("enfield_house_exterior")
    add_atmosphere_fog(size=(16.0, 14.0, 9.0), loc=(0, 2.0, 4.0), density=0.015, color=(0.55, 0.68, 0.88))

    cam, tgt = create_camera(lens=34.0, loc=(-2.2, -4.8, 1.45), target=(0.35, 3.2, 3.15), fstop=3.2)
    # Moonlight dingin menyapu fasad bata + lampu jalan oranye hangat di kiri + cahaya dari jendela Janet
    add_light("Moon_Key", 'AREA', 240.0, (0.45, 0.62, 1.0), (5.5, -4.5, 8.5), (math.radians(48), 0, math.radians(38)), size=5.0)
    add_light("StreetLamp_Amber", 'SPOT', 380.0, (1.0, 0.68, 0.30), (-4.5, -1.8, 4.8), (math.radians(35), 0, math.radians(-30)), spot_deg=65.0, spot_blend=0.6)
    win_l = add_light("JanetWin_Spill", 'POINT', 65.0, (1.0, 0.74, 0.32), (1.2, 2.65, 3.95), size=0.4)

    # Push-in perlahan menuju jendela lantai 2 yang menyala
    key_loc(cam, 1, (-2.2, -4.8, 1.45))
    key_loc(cam, end_f, (-0.8, -2.6, 1.95))
    key_loc(tgt, 1, (0.2, 3.2, 2.95))
    key_loc(tgt, end_f, (0.95, 3.0, 3.85))

    # Jendela sedikit berkedip mistis
    for f, e in [(1, 65.0), (52, 65.0), (58, 15.0), (64, 72.0), (end_f, 65.0)]:
        if f <= end_f:
            win_l.data.energy = e
            win_l.data.keyframe_insert(data_path="energy", frame=f)


def build_S02B(end_f):
    # (00:07-00:13) Interior kamar tidur: 2 ranjang, siluet anak duduk ketakutan, ranjang kanan bergetar
    append_asset("room_bedroom_70s")
    bed_l, _ = append_asset("vintage_bed", "_L")
    bed_r, _ = append_asset("vintage_bed", "_R")
    dresser, _ = append_asset("chest_of_drawers")
    lamp, _ = append_asset("bedside_lamp")
    girl, _ = append_asset("silhouette_girl_sitting")

    bed_l.location = (-1.18, 0.90, 0.0)
    bed_r.location = (1.12, 0.90, 0.0)
    dresser.location = (0.0, 1.88, 0.0)
    lamp.location = (0.0, 1.85, 1.075)
    girl.location = (-1.12, 1.25, 0.05)
    girl.rotation_euler = (0, 0, math.radians(-22))

    cam, tgt = create_camera(lens=28.0, loc=(-0.85, -1.35, 1.25), target=(0.15, 1.10, 0.78), fstop=2.8)
    add_atmosphere_fog(density=0.015)

    bulb = add_light("Bedside_Bulb", 'POINT', 42.0, (1.0, 0.72, 0.34), (0.0, 1.70, 1.48), size=0.18)
    add_light("Moon_Window", 'AREA', 55.0, (0.42, 0.62, 1.0), (-2.05, 0.75, 1.6), (math.radians(72), 0, math.radians(-85)), size=1.3)
    add_light("Fill_Ambient", 'AREA', 16.0, (0.48, 0.54, 0.75), (0.0, -1.6, 2.0), (math.radians(60), 0, 0), size=2.2)

    # Pan sinematik dari siluet anak di ranjang kiri ke ranjang kanan yang bergetar
    key_loc(cam, 1, (-0.85, -1.35, 1.22))
    key_loc(cam, end_f, (0.45, -1.15, 1.18))
    key_loc(tgt, 1, (-0.55, 1.15, 0.85))
    key_loc(tgt, end_f, (0.65, 0.95, 0.62))

    # Ranjang kanan bergetar/goyang ringan!
    for idx, f in enumerate(range(1, end_f + 1, 10)):
        dx = 0.03 if idx % 2 == 0 else -0.03
        rz = 1.8 if idx % 2 == 0 else -1.8
        key_loc(bed_r, f, (1.12 + dx, 0.90, 0.0))
        key_rot(bed_r, f, (0, 0, rz))

    # Lampu meja berkedip
    for f, pwr in [(1, 42.0), (65, 42.0), (70, 6.0), (76, 40.0), (130, 40.0), (136, 4.0), (144, 42.0), (end_f, 38.0)]:
        if f <= end_f:
            bulb.data.energy = pwr
            bulb.data.keyframe_insert(data_path="energy", frame=f)


def build_S03(end_f):
    # (00:13-00:19) Sisipan Arab + cahaya lorong menyelinap lewat pintu, lemari meluncur halangi jalan
    append_asset("room_bedroom_70s")
    dresser, _ = append_asset("chest_of_drawers")
    bed, _ = append_asset("vintage_bed")
    bed.location = (-1.35, 0.85, 0.0)

    cam, tgt = create_camera(lens=34.0, loc=(0.55, -1.25, 1.12), target=(0.25, 1.35, 0.72), fstop=2.8)
    add_atmosphere_fog(density=0.024, color=(0.82, 0.78, 0.70))

    # Cahaya lorong hangat masuk melalui pintu kanan + moonlight dari jendela kiri (NO harsh black void!)
    add_light("Hallway_DoorSpill", 'AREA', 165.0, (1.0, 0.76, 0.42), (2.45, 0.95, 1.35), (math.radians(82), 0, math.radians(88)), size=1.1)
    add_light("Moon_BackLeft", 'AREA', 42.0, (0.40, 0.60, 1.0), (-2.0, 0.75, 1.6), (math.radians(72), 0, math.radians(-85)), size=1.3)
    add_light("Room_SoftFill", 'AREA', 15.0, (0.45, 0.50, 0.68), (0.0, -1.8, 1.8), (math.radians(65), 0, 0), size=2.4)

    key_loc(dresser, 1, (-0.35, 1.82, 0.0))
    key_rot(dresser, 1, (0, 0, 0))
    key_loc(dresser, end_f, (0.85, 1.25, 0.0))
    key_rot(dresser, end_f, (0, 0, -24.0))

    key_loc(cam, 1, (0.45, -1.05, 1.08))
    key_loc(cam, end_f, (0.72, -1.65, 1.18))


def build_S04A(end_f):
    # SCENE BARU (00:19-00:24): Close-up pernyataan tertulis resmi Polwan Carolyn Heeps + senter polisi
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
    # (00:24-00:30) Ruang tamu 70-an LENGKAP: Kursi kayu meluncur >1m, senter polisi TERKUNCI mengikuti kursi!
    append_asset("room_living_70s")
    chair, _ = append_asset("wooden_chair")
    flashlight, _ = append_asset("police_flashlight")

    # Letakkan kursi di atas karpet ruang tamu di depan perapian
    chair_track = bpy.data.objects.new("Chair_BeamTarget", None)
    chair_track.location = (0.0, 0.0, 0.42)
    bpy.context.scene.collection.objects.link(chair_track)
    chair_track.parent = chair

    cam, tgt = create_camera(lens=30.0, loc=(-0.65, -1.25, 0.78), target=(0.0, 0.95, 0.45), fstop=2.8)
    add_atmosphere_fog(size=(5.4, 5.4, 3.0), loc=(0, 0.5, 1.4), density=0.025, color=(0.76, 0.80, 0.90))

    # Senter terlihat di sudut kiri bawah foreground + sorot lampu TRACK_TO langsung ke kursi!
    flashlight.location = (-0.42, -0.78, 0.56)
    con_fl = flashlight.constraints.new(type='TRACK_TO')
    con_fl.target = chair_track
    con_fl.track_axis = 'TRACK_NEGATIVE_Y'
    con_fl.up_axis = 'UP_Z'

    add_light("Police_Beam", 'SPOT', 340.0, (1.0, 0.94, 0.82), (-0.38, -0.62, 0.58), spot_deg=42.0, spot_blend=0.55, track_target=chair_track)
    # Moonlight & fill lembut agar perapian, sofa, karpet, tirai tetap terbaca sinematik (NO black void!)
    add_light("Moon_LivWin", 'AREA', 48.0, (0.40, 0.58, 1.0), (2.25, 0.85, 1.65), (math.radians(72), 0, math.radians(88)), size=1.4)
    add_light("Liv_SoftFill", 'AREA', 22.0, (0.50, 0.54, 0.72), (-1.2, -1.6, 2.0), (math.radians(55), 0, math.radians(-25)), size=2.4)

    # Kursi meluncur jelas >1.2 meter di atas karpet
    key_loc(chair, 1, (-0.72, 1.25, 0.02))
    key_rot(chair, 1, (0, 0, 18.0))
    key_loc(chair, 18, (-0.72, 1.25, 0.02))
    key_loc(chair, end_f - 12, (0.68, 0.72, 0.02))
    key_rot(chair, end_f - 12, (0, 0, -24.0))
    key_loc(chair, end_f, (0.76, 0.68, 0.02))

    # Kamera ikut tracking mulus mengikuti kursi
    key_loc(tgt, 1, (-0.55, 1.18, 0.44))
    key_loc(tgt, end_f, (0.62, 0.72, 0.44))


def build_S05A(end_f):
    # (00:30-00:36) Investigasi SPR 18 bulan: Meja kerja, recorder spokes berputar jelas, VU meter goyang, mic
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

    # Putar kedua pivot reel yang berjari-jari (putaran terlihat super jelas!)
    pivots = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name and "Pivot" in name]
    for p in pivots:
        key_rot(p, 1, (0, 0, 0))
        key_rot(p, end_f, (0, 0, -900.0))

    # Jarum VU meter bergoyang liar merespons suara!
    needle = rec_objs.get("Recorder_VU_Needle")
    if needle:
        for idx, f in enumerate(range(1, end_f + 1, 6)):
            ang = (-28, 32, -12, 42, -5, 22)[idx % 6]
            key_rot(needle, f, (0, 0, ang))

    key_loc(cam, 1, (-0.28, 0.18, 1.24))
    key_loc(cam, end_f, (-0.06, 0.46, 1.08))


def build_S05B(end_f):
    # SCENE BARU (00:36-00:43): Suara "Bill Wilkins" - Over-the-mic ke siluet Janet duduk kaku di ruang tamu
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    rec, rec_objs = append_asset("reel_to_reel_recorder")
    chair, _ = append_asset("wooden_chair")
    girl, _ = append_asset("silhouette_girl_sitting")

    desk.location = (-0.25, -0.35, 0.0)
    rec.location = (-0.10, -0.32, 0.762)
    rec.rotation_euler = (0, 0, math.radians(170))
    chair.location = (0.15, 1.35, 0.02)
    chair.rotation_euler = (0, 0, math.radians(176))
    girl.location = (0.15, 1.32, 0.02)

    cam, tgt = create_camera(lens=40.0, loc=(-0.22, -0.95, 1.12), target=(0.14, 1.28, 0.92), fstop=2.2)
    add_atmosphere_fog(density=0.022, color=(0.68, 0.76, 0.90))

    # Chiaroscuro dramatis: rim biru dingin dari jendela + lampu meja kuning lembut dari samping
    add_light("Chiaro_MoonRim", 'SPOT', 190.0, (0.45, 0.66, 1.0), (1.75, 1.65, 1.85), spot_deg=48.0, spot_blend=0.55, track_target=girl)
    add_light("Chiaro_WarmSide", 'AREA', 42.0, (1.0, 0.72, 0.36), (-1.4, 0.65, 1.45), (math.radians(72), 0, math.radians(-58)), size=1.0)
    add_light("Desk_Fill", 'POINT', 14.0, (1.0, 0.76, 0.45), (-0.15, -0.35, 1.15), size=0.2)

    pivots = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name and "Pivot" in name]
    for p in pivots:
        key_rot(p, 1, (0, 0, 0))
        key_rot(p, end_f, (0, 0, -1080.0))

    # Push-in perlahan ke siluet Janet yang duduk kaku
    key_loc(cam, 1, (-0.24, -0.98, 1.12))
    key_loc(cam, end_f, (-0.02, -0.15, 1.06))


def build_S06A(end_f):
    # (00:43-00:47) Fotografer Daily Mirror: OTS kamera retro membidik kamar tidur diterangi moonlight (NO pitch black!)
    append_asset("room_bedroom_70s")
    bed, _ = append_asset("vintage_bed")
    dresser, _ = append_asset("chest_of_drawers")
    cam_prop, _ = append_asset("retro_camera")

    bed.location = (0.45, 1.15, 0.0)
    bed.rotation_euler = (0, 0, math.radians(-16))
    dresser.location = (-1.15, 1.85, 0.0)

    cam_prop.location = (-0.25, -0.25, 1.08)
    cam_prop.rotation_euler = (math.radians(6), 0, math.radians(-22))

    cam, tgt = create_camera(lens=35.0, loc=(-0.55, -0.82, 1.22), target=(0.15, 0.95, 0.88), fstop=2.8)
    add_atmosphere_fog(density=0.016)

    # Pencahayaan kamar jelas terbaca: moonlight jendela + practical rim pada bodi kamera
    add_light("Room_MoonKey", 'AREA', 75.0, (0.45, 0.65, 1.0), (-2.0, 0.75, 1.65), (math.radians(70), 0, math.radians(-85)), size=1.4)
    add_light("Cam_RimWarm", 'SPOT', 60.0, (1.0, 0.82, 0.56), (0.55, -0.65, 1.65), spot_deg=45.0, spot_blend=0.5, track_target=cam_prop)
    add_light("Room_Fill", 'AREA', 22.0, (0.45, 0.52, 0.75), (0.4, -1.5, 1.9), (math.radians(55), 0, 0), size=2.0)

    # Kamera SLR sedikit naik membidik
    key_loc(cam_prop, 1, (-0.28, -0.28, 1.02))
    key_loc(cam_prop, end_f, (-0.22, -0.22, 1.12))
    key_loc(cam, 1, (-0.58, -0.85, 1.20))
    key_loc(cam, end_f, (-0.42, -0.62, 1.24))


def build_S06B(end_f):
    # UPGRADE TOTAL (00:47-00:52): Siluet Janet MELAYANG di atas ranjang + Kilatan Flash Daily Mirror + INNAMMAA SYUDUDU!
    append_asset("room_bedroom_70s")
    bed, _ = append_asset("vintage_bed")
    dresser, _ = append_asset("chest_of_drawers")
    lamp, _ = append_asset("bedside_lamp")
    girl_lev, _ = append_asset("silhouette_girl_levitating")

    bed.location = (0.10, 1.05, 0.0)
    bed.rotation_euler = (0, 0, math.radians(-10))
    dresser.location = (-1.25, 1.85, 0.0)
    lamp.location = (-1.25, 1.82, 1.075)

    cam, tgt = create_camera(lens=30.0, loc=(-0.35, -1.25, 1.05), target=(0.10, 1.02, 1.15), fstop=2.8)
    add_atmosphere_fog(density=0.020)

    # Pencahayaan dasar kamar tetap jelas (moonlight + lampu meja redup)
    add_light("Moon_BedKey", 'AREA', 70.0, (0.45, 0.65, 1.0), (-2.0, 0.75, 1.65), (math.radians(72), 0, math.radians(-85)), size=1.4)
    add_light("Lamp_BackWarm", 'POINT', 26.0, (1.0, 0.72, 0.35), (-1.25, 1.68, 1.48), size=0.18)
    # Flash Kamera Daily Mirror menyala tepat di 50% shot (tertangkap jelas di contact sheet!)
    flash = add_light("DailyMirror_Flash", 'AREA', 0.0, (1.0, 0.98, 0.96), (-0.25, -0.95, 1.25), (math.radians(82), 0, 0), size=0.9)

    mid = int(end_f * 0.50)
    # Siluet Janet melayang naik di atas ranjang!
    key_loc(girl_lev, 1, (0.08, 1.02, -0.05))
    key_rot(girl_lev, 1, (0, 0, -10))
    key_loc(girl_lev, mid, (0.08, 1.02, 0.38))
    key_rot(girl_lev, mid, (4.0, -5.0, -14))
    key_loc(girl_lev, end_f, (0.08, 1.02, 0.25))
    key_rot(girl_lev, end_f, (2.0, -2.0, -12))

    # Kilatan flash lebar & dramatis (terang di sekitar frame tengah)
    for f, pwr in [(1, 10.0), (mid - 8, 10.0), (mid, 950.0), (mid + 6, 420.0), (mid + 18, 20.0), (end_f, 15.0)]:
        if 1 <= f <= end_f:
            flash.data.energy = pwr
            flash.data.keyframe_insert(data_path="energy", frame=f)

    # Kamera sedikit push-in & tilt naik mengikuti tubuh yang melayang
    key_loc(cam, 1, (-0.38, -1.32, 1.00))
    key_loc(cam, end_f, (-0.25, -1.02, 1.12))


def build_S07A(end_f):
    # SCENE BARU (00:52-00:58): Tim Skeptis CSICOP - Lighting biru dingin + kamera pengintai tripod
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    cctv, _ = append_asset("surveillance_camera")
    spoon, _ = append_asset("bent_spoon")
    clip, _ = append_asset("police_clipboard")

    desk.location = (0.35, 1.25, 0.0)
    spoon.location = (0.30, 1.15, 0.762)
    clip.location = (0.62, 1.20, 0.762)
    cctv.location = (-0.55, 0.15, 0.0)
    cctv.rotation_euler = (0, 0, math.radians(-145))

    cam, tgt = create_camera(lens=35.0, loc=(-0.95, -0.55, 1.28), target=(0.05, 0.85, 1.02), fstop=2.8)
    add_atmosphere_fog(density=0.015, color=(0.65, 0.80, 1.0))

    # Lighting dingin forensik CSICOP (biru/putih netral klinis)
    add_light("CSICOP_ColdKey", 'AREA', 110.0, (0.72, 0.88, 1.0), (-0.8, 0.2, 2.2), (math.radians(38), 0, math.radians(-30)), size=1.4)
    add_light("CSICOP_ColdRim", 'SPOT', 140.0, (0.55, 0.78, 1.0), (1.4, 1.6, 1.9), spot_deg=45.0, spot_blend=0.5, track_target=cctv)
    add_light("CSICOP_Fill", 'AREA', 30.0, (0.68, 0.82, 1.0), (0.0, -1.4, 1.8), (math.radians(60), 0, 0), size=2.0)

    key_loc(cam, 1, (-1.05, -0.55, 1.32))
    key_loc(cam, end_f, (-0.58, -0.45, 1.20))


def build_S07B(end_f):
    # UPGRADE TOTAL (00:58-01:04): Macro profil samping 45° sendok perak bengkok tajam (TERBACA JELAS!)
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    spoon, _ = append_asset("bent_spoon")
    clip, _ = append_asset("police_clipboard")

    desk.location = (0.0, 1.0, 0.0)
    spoon.location = (0.0, 0.92, 0.762)
    spoon.rotation_euler = (0, 0, math.radians(15))
    clip.location = (0.24, 1.05, 0.762)
    clip.rotation_euler = (0, 0, math.radians(-22))

    # Kamera sudut rendah (profil samping) agar gagang panjang + tekukan 62° + kepala cekung sendok terlihat jelas!
    cam, tgt = create_camera(lens=65.0, loc=(-0.05, 0.56, 0.85), target=(0.0, 0.92, 0.80), fstop=2.4)
    add_atmosphere_fog(density=0.010, color=(0.72, 0.86, 1.0))

    add_light("Macro_ColdKey", 'AREA', 75.0, (0.80, 0.92, 1.0), (-0.45, 0.55, 1.35), (math.radians(48), 0, math.radians(-35)), size=0.6)
    add_light("Macro_SpecRim", 'AREA', 55.0, (0.92, 0.96, 1.0), (0.35, 1.35, 1.15), (math.radians(70), 0, math.radians(145)), size=0.5)
    add_light("Macro_Fill", 'AREA', 24.0, (0.60, 0.76, 1.0), (0.45, 0.50, 1.05), (math.radians(65), 0, math.radians(40)), size=0.8)

    # Orbit halus 3/4 profil
    key_loc(cam, 1, (-0.18, 0.60, 0.86))
    key_loc(cam, end_f, (0.14, 0.58, 0.89))


def build_S08A(end_f):
    # (01:04-01:09) Pengakuan 2%: Close-up arsip koran ber-headline, foto B&W & kaset audio SPR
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

    add_light("Arch_WarmKey", 'SPOT', 95.0, (1.0, 0.82, 0.56), (-0.15, 0.65, 1.75), (math.radians(34), 0, 0), spot_deg=52.0, spot_blend=0.55)
    add_light("Arch_CoolFill", 'AREA', 28.0, (0.50, 0.66, 0.95), (1.1, 1.0, 1.5), (math.radians(68), 0, math.radians(80)), size=1.2)

    key_loc(cam, 1, (-0.32, 0.44, 1.25))
    key_loc(cam, end_f, (0.16, 0.40, 1.18))
    key_loc(tgt, 1, (-0.18, 0.98, 0.82))
    key_loc(tgt, end_f, (0.12, 1.05, 0.82))


def build_S08B(end_f):
    # SCENE BARU (01:09-01:15): 98% di luar kendali - Ruang tamu Enfield kosong sunyi & mistis
    append_asset("room_living_70s")
    chair, _ = append_asset("wooden_chair")
    chair.location = (0.25, 0.95, 0.02)
    chair.rotation_euler = (0, 0, math.radians(-28))

    cam, tgt = create_camera(lens=28.0, loc=(-0.65, -1.45, 1.25), target=(0.15, 1.25, 0.88), fstop=2.8)
    add_atmosphere_fog(size=(5.4, 5.4, 3.0), loc=(0, 0.5, 1.4), density=0.024, color=(0.65, 0.76, 0.92))

    # Cahaya bulan masuk lewat jendela kanan + sedikit cahaya hangat redup dari sisi kiri
    add_light("Silent_MoonShaft", 'SPOT', 220.0, (0.44, 0.65, 1.0), (2.45, 0.85, 1.85), (math.radians(68), 0, math.radians(86)), spot_deg=54.0, spot_blend=0.6)
    add_light("Silent_WarmFill", 'AREA', 24.0, (1.0, 0.76, 0.46), (-2.0, -0.5, 1.65), (math.radians(65), 0, math.radians(-60)), size=1.4)

    # Dolly lembut menyusuri ruang tamu kosong
    key_loc(cam, 1, (-0.75, -1.55, 1.28))
    key_loc(cam, end_f, (0.35, -0.85, 1.15))


def build_S09(end_f):
    # (01:15-01:22) Ending Loop: Zoom out dari recorder di meja kerja, reel melambat berhenti, REC LED berkedip bersih
    append_asset("room_living_70s")
    desk, _ = append_asset("writing_desk_70s")
    rec, rec_objs = append_asset("reel_to_reel_recorder")
    arch, _ = append_asset("archive_stack")

    desk.location = (0.0, 1.15, 0.0)
    rec.location = (0.0, 1.08, 0.762)
    arch.location = (-0.42, 1.16, 0.762)

    cam, tgt = create_camera(lens=42.0, loc=(0.16, 0.62, 1.04), target=(0.14, 0.98, 0.92), fstop=2.2)
    add_atmosphere_fog(density=0.016)

    key_l = add_light("Ending_FadeKey", 'SPOT', 80.0, (1.0, 0.80, 0.50), (-0.35, 0.55, 1.75), (math.radians(46), 0, math.radians(-22)), spot_deg=48.0, spot_blend=0.55)
    rim_l = add_light("Ending_MoonRim", 'AREA', 26.0, (0.40, 0.58, 0.96), (1.6, 1.2, 1.6), (math.radians(70), 0, math.radians(95)), size=1.3)
    rec_pt = add_light("REC_GlowPoint", 'POINT', 0.9, (1.0, 0.04, 0.04), (0.145, 0.96, 0.94), size=0.04)

    # Reel berjari-jari melambat lalu berhenti total di 40% durasi
    stop_f = int(end_f * 0.42)
    pivots = [o for name, o in rec_objs.items() if "Recorder_Reel_" in name and "Pivot" in name]
    for p in pivots:
        key_rot(p, 1, (0, 0, 0))
        key_rot(p, stop_f, (0, 0, -210.0))
        key_rot(p, end_f, (0, 0, -210.0))

    # Zoom out perlahan
    key_loc(cam, 1, (0.16, 0.62, 1.04))
    key_loc(cam, end_f, (0.0, -0.15, 1.22))
    key_loc(tgt, 1, (0.14, 0.98, 0.92))
    key_loc(tgt, end_f, (0.0, 1.08, 0.88))

    # Lampu ruangan meredup halus (tetap elegan, tidak blown-out)
    key_l.data.energy = 80.0
    key_l.data.keyframe_insert(data_path="energy", frame=1)
    key_l.data.energy = 6.0
    key_l.data.keyframe_insert(data_path="energy", frame=end_f)
    rim_l.data.energy = 26.0
    rim_l.data.keyframe_insert(data_path="energy", frame=1)
    rim_l.data.energy = 5.0
    rim_l.data.keyframe_insert(data_path="energy", frame=end_f)

    # Lampu REC merah berkedip terkontrol (0.1 - 1.2 W agar tidak overexposed)
    for f in range(1, end_f + 1, 15):
        pwr = 1.2 if (f // 15) % 2 == 0 else 0.08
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
# PREVIEW STRIP (5 FRAME PER SHOT) + MASTER CONTACT SHEET (SEMUA 15 SHOTS)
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
        max(f1, int(fe * 0.50)),  # tepat mengenai peak flash S06B!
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

    # Simpan strip individu per shot
    out_strip = os.path.join(PREVIEWS_DIR, f"preview_{shot_id}.png")
    s_img = bpy.data.images.new(f"Strip_{shot_id}", width=tile_w * 5, height=tile_h, alpha=True)
    s_img.pixels[:] = strip.ravel()
    s_img.filepath_raw = out_strip
    s_img.file_format = 'PNG'
    s_img.save()
    bpy.data.images.remove(s_img)

    # Kembalikan resolusi full 1080x1920
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    return strip


def save_master_contact_sheet(strips, out_path):
    """Gabungkan semua 15 strip menjadi 1 gambar Master QC (atas = S01, bawah = S09)."""
    gap = 12
    h, w, _ = strips[0].shape
    n = len(strips)
    total_h = n * h + (n - 1) * gap
    master = np.full((total_h, w, 4), [0.06, 0.06, 0.08, 1.0], dtype=np.float32)

    # Blender Y-up: baris paling atas (S01) berada di indeks Y terbesar
    for idx, st in enumerate(strips):
        row_from_bottom = (n - 1) - idx
        y0 = row_from_bottom * (h + gap)
        master[y0:y0 + h, :, :] = st

    m_img = bpy.data.images.new("Master_Contact_V2", width=w, height=total_h, alpha=True)
    m_img.pixels[:] = master.ravel()
    m_img.filepath_raw = out_path
    m_img.file_format = 'PNG'
    m_img.save()
    bpy.data.images.remove(m_img)


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================
def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    do_previews = "--previews" in args

    all_strips = []
    for shot_id, dur_sec in SHOT_SPECS:
        total_frames = int(round(dur_sec * FPS))
        scene = reset_scene(total_frames)
        SHOT_BUILDERS[shot_id](total_frames)

        for obj in bpy.data.objects:
            set_bezier_interpolation(obj)
            if obj.data:
                set_bezier_interpolation(obj.data)

        shot_path = os.path.join(SHOTS_DIR, f"shot_{shot_id}.blend")
        bpy.ops.wm.save_as_mainfile(filepath=shot_path)
        print(f"[OK] Built {shot_path} ({total_frames} frames / {dur_sec:.1f}s)")

        if do_previews:
            st = render_shot_strip(scene, shot_id)
            all_strips.append(st)
            print(f"[QA] Rendered 5-frame strip: preview_{shot_id}.png")

    if do_previews and all_strips:
        master_out = os.path.join(PREVIEWS_DIR, "contact_MASTER_V2.png")
        save_master_contact_sheet(all_strips, master_out)
        print(f"\n[DONE] Saved Master QC Sheet: {master_out}")


if __name__ == "__main__":
    main()
