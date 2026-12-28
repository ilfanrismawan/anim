"""Render 540x960 Eevee QA previews for all pocong-folklore master assets (non-destructive).
Usage: blender -b -P scripts/preview_assets.py
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import pc_common as C

deg = math.radians
OUT = C.PREVIEWS
OUT.mkdir(parents=True, exist_ok=True)


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "PNG"
    return sc


def append_coll(blend_name, coll_name):
    path = str(C.ASSETS / blend_name)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
    c = dst.collections[0]
    bpy.context.scene.collection.children.link(c)
    return c


def set_world(blend_name, world_name):
    with bpy.data.libraries.load(str(C.ASSETS / blend_name), link=False) as (src, dst):
        dst.worlds = [w for w in src.worlds if w == world_name]
    if dst.worlds:
        bpy.context.scene.world = dst.worlds[0]


def add_studio_lights(sc, energy=260.0):
    w = bpy.data.worlds.new("QA_World")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.14, 0.15, 0.18, 1.0)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    for nm, loc, rot, en, col in (
        ("QA_Key", (2.2, -2.8, 3.0), (deg(52), 0, deg(35)), energy, (1.0, 0.96, 0.92)),
        ("QA_Fill", (-2.6, -2.0, 2.0), (deg(65), 0, deg(-55)), energy * 0.45, (0.75, 0.85, 1.0)),
    ):
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = en
        ld.size = 2.5
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        sc.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = rot


def render_cam(sc, filename, loc, target, lens=40):
    if "QA_Cam" not in bpy.data.objects:
        cd = bpy.data.cameras.new("QA_Cam")
        cam = bpy.data.objects.new("QA_Cam", cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam = bpy.data.objects["QA_Cam"]
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.01
    bpy.context.view_layer.update()
    sc.render.filepath = str(OUT / filename)
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath)


# 1) Pocong silhouette + Wedon + Actor X-ray
sc = setup_scene()
add_studio_lights(sc)
append_coll("ASSET_pocong_figures.blend", "CHR_pocong_silhouette")
append_coll("ASSET_pocong_figures.blend", "CHR_wedon_folklore")
append_coll("ASSET_pocong_figures.blend", "CHR_actor_pocong")
bpy.data.objects["POC_Root"].location = (-0.85, 0, 0)
bpy.data.objects["WED_Root"].location = (0.0, 0, 0)
bpy.data.objects["ACT_Root"].location = (0.85, 0, 0)
render_cam(sc, "01_figures_lineup.png", (0.0, -3.6, 1.0), (0.0, 0.0, 0.92), lens=38)

bpy.data.objects["ACT_Root"]["xray_alpha"] = 0.22
bpy.data.objects["ACT_Root"]["step_try"] = 0.85
render_cam(sc, "02_actor_xray_ankles.png", (1.35, -1.35, 0.36), (0.85, 0.0, 0.24), lens=55)

# 2) Mannequin & Cloth Rig (Open flat, Exploded, Untied, Folded Stool)
sc = setup_scene()
add_studio_lights(sc, energy=320.0)
append_coll("ASSET_mannequin_cloth_rig.blend", "SET_clean_study_stage")
append_coll("ASSET_mannequin_cloth_rig.blend", "ASSET_mannequin_cloth_rig")
mr = bpy.data.objects["MAN_Root"]
mr["wrap_open"] = 1.0
sc.frame_set(1)
render_cam(sc, "03_mannequin_open.png", (0.0, -0.35, 2.35), (0.0, 0.05, 0.1), lens=35)

mr["wrap_open"] = 0.0
mr["explode"] = 0.95
sc.frame_set(1)
render_cam(sc, "04_mannequin_exploded.png", (1.35, -1.25, 1.05), (0.0, 0.15, 0.25), lens=42)

# Untied on earthen bed
sc = setup_scene()
add_studio_lights(sc, energy=260.0)
append_coll("ASSET_mannequin_cloth_rig.blend", "STG_EarthBed")
append_coll("ASSET_mannequin_cloth_rig.blend", "ASSET_mannequin_cloth_rig")
mr = bpy.data.objects["MAN_Root"]
mr["untie"] = 0.95
sc.frame_set(1)
render_cam(sc, "05_mannequin_untied.png", (0.0, -0.4, 1.15), (0.0, 0.25, 0.15), lens=45)

# Folded stool alone
sc = setup_scene()
add_studio_lights(sc, energy=280.0)
append_coll("ASSET_mannequin_cloth_rig.blend", "PROP_FoldedStool")
sc.frame_set(1)
render_cam(sc, "06_folded_stool.png", (0.65, -0.95, 0.78), (0.0, 0.0, 0.50), lens=45)

# 3) Village Night + Pocong
sc = setup_scene()
append_coll("SET_indonesia_village_night.blend", "SET_indonesia_village_night")
set_world("SET_indonesia_village_night.blend", "WORLD_VillageNight")
append_coll("ASSET_pocong_figures.blend", "CHR_pocong_silhouette")
bpy.data.objects["POC_Root"].location = (0.0, 4.2, 0.0)
render_cam(sc, "07_village_night.png", (-0.3, -2.5, 1.25), (0.1, 4.2, 0.95), lens=30)

# 4) Wedon Folklore Stage
sc = setup_scene()
append_coll("SET_folklore_wedon_stage.blend", "SET_folklore_wedon_stage")
set_world("SET_folklore_wedon_stage.blend", "WORLD_FolkloreWedon")
append_coll("ASSET_pocong_figures.blend", "CHR_wedon_folklore")
bpy.data.objects["WED_Root"].location = (0.2, 2.2, 0.0)
render_cam(sc, "08_wedon_stage.png", (1.4, -0.6, 0.95), (0.2, 2.2, 0.85), lens=35)

# 5) Film Studio & Cinema Theater
sc = setup_scene()
add_studio_lights(sc, energy=40.0)
append_coll("SET_film_studio_cinema.blend", "SET_film_studio_cinema")
append_coll("SET_film_studio_cinema.blend", "SET_cinema_theater")
append_coll("ASSET_pocong_figures.blend", "CHR_actor_pocong")
bpy.data.objects["ACT_Root"].location = (0.0, 0.6, 0.0)
render_cam(sc, "09_film_studio.png", (2.8, -3.4, 2.3), (0.0, -0.3, 0.9), lens=28)
render_cam(sc, "10_cinema_theater.png", (-0.4, 20.1, 1.85), (0.0, 28.6, 2.25), lens=32)
