import os
import math
import bpy

PROJECT_DIR = r"D:\Anim\video\hypnic-jerk"
MECH_BLEND = os.path.join(PROJECT_DIR, "assets", "mechanism_library.blend")
SHOT_OUT = os.path.join(PROJECT_DIR, "shots", "shot_S08.blend")
QA_TMP_DIR = os.path.join(PROJECT_DIR, "qa", "tmp")
FPS = 60
TOTAL_F = 342

def f_at(sec):
    return max(1, int(round(sec * FPS)))

def set_input_safe(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return

def make_clay_mat(name, color, roughness=0.72, bump_str=0.03):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 32.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat

def add_area_light(name, loc, rot_deg, energy, size, color):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    if hasattr(lo, "visible_camera"): lo.visible_camera = False
    if hasattr(lo, "visible_glossy"): lo.visible_glossy = False
    bpy.context.scene.collection.objects.link(lo)

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = TOTAL_F
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = engine; break
        except TypeError:
            continue
    scene.eevee.taa_render_samples = 24
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.08

    world = bpy.data.worlds.new("World_S08")
    scene.world = world
    if world.node_tree is None: world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.025, 0.012, 0.018, 1.0)
    bg.inputs["Strength"].default_value = 0.30
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    with bpy.data.libraries.load(MECH_BLEND, link=False) as (df, dt):
        dt.collections = ["Mech_Heart_Clay"]
    scene.collection.children.link(dt.collections[0])

    col_chest = bpy.data.collections.new("Stage_Chest_Interior")
    scene.collection.children.link(col_chest)

    mat_bg = make_clay_mat("Mat_Chest_Bg", (0.14, 0.04, 0.06), roughness=0.80, bump_str=0.03)
    mat_rib = make_clay_mat("Mat_Chest_Rib", (0.76, 0.70, 0.64), roughness=0.68, bump_str=0.03)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.8, 0.8))
    w = bpy.context.active_object; w.name = "Chest_BackWall"; w.scale = (5.0, 0.1, 4.5); w.data.materials.append(mat_bg); col_chest.objects.link(w)

    # Rusuk diposisikan di BELAKANG jantung (Y = +0.95) agar membingkai tanpa menutupi depan jantung
    for i, rz in enumerate((0.25, 0.55, 0.85, 1.15, 1.45)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.88, minor_radius=0.034, location=(0.0, 0.95, rz))
        rb = bpy.context.active_object; rb.name = f"Chest_Rib_{i}"
        rb.scale = (1.15, 0.65, 1.0)
        rb.data.materials.append(mat_rib); col_chest.objects.link(rb)

    heart = bpy.data.objects["Heart_Root"]
    heart.location = (0.0, -0.15, 0.08)
    base_sc = 1.45
    heart.scale = (base_sc, base_sc, base_sc)

    beat_times = [0.40, 0.95, 1.65, 2.55, 3.70, 5.05]
    heart.keyframe_insert("scale", frame=1)
    for bt in beat_times:
        heart.scale = (base_sc, base_sc, base_sc)
        heart.keyframe_insert("scale", frame=max(2, f_at(bt - 0.12)))
        heart.scale = (base_sc * 1.13, base_sc * 1.13, base_sc * 1.11)
        heart.keyframe_insert("scale", frame=f_at(bt))
        heart.scale = (base_sc, base_sc, base_sc)
        heart.keyframe_insert("scale", frame=min(TOTAL_F, f_at(bt + 0.18)))

    add_area_light("S08_Key_Warm", (-1.2, -2.0, 1.7), (65, 0, -28), 72.0, 1.3, (1.0, 0.86, 0.82))
    add_area_light("S08_Rim_Cool", (1.3, 0.8, 1.5), (118, 0, 48), 90.0, 1.1, (0.45, 0.65, 1.0))

    cam_d = bpy.data.cameras.new("Cam_S08")
    cam_d.lens = 38.0
    cam = bpy.data.objects.new("Cam_S08", cam_d)
    cam.location = (0.14, -2.35, 0.92)
    scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new("Cam_S08_Target", None)
    tgt.location = (0.0, -0.15, 0.84)
    scene.collection.objects.link(tgt)
    trk = cam.constraints.new("TRACK_TO")
    trk.target = tgt; trk.track_axis = "TRACK_NEGATIVE_Z"; trk.up_axis = "UP_Y"
    scene.camera = cam

    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.10, -1.95, 0.88)
    cam.keyframe_insert("location", frame=TOTAL_F)

    bpy.ops.wm.save_as_mainfile(filepath=SHOT_OUT)

    scene.eevee.taa_render_samples = 8
    scene.render.resolution_percentage = 35
    for idx, p in enumerate([0.0, 0.25, 0.50, 0.75, 1.0]):
        fr = max(1, min(TOTAL_F, int(round(1 + p * (TOTAL_F - 1)))))
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(QA_TMP_DIR, f"S08_{idx}.png")
        bpy.ops.render.render(write_still=True)
    print("[OK] S08 polished!")

if __name__ == "__main__":
    main()
