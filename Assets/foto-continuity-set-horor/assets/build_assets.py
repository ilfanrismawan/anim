import bpy
import math
import os
from mathutils import Vector

ROOT = r"D:\Anim\video\foto-continuity-set-horor"
ASSET_DIR = os.path.join(ROOT, "assets")
PREVIEW_DIR = os.path.join(ROOT, "previews")
os.makedirs(ASSET_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0


def reset_scene(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for item in list(datablocks):
            if item.users == 0:
                datablocks.remove(item)
    scene = bpy.context.scene
    scene.name = name
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.render.fps_base = 1.0
    scene.eevee.taa_render_samples = 8
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    return scene


def material(name, color, roughness=0.72, metallic=0.0, clay=False):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if clay:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 24.0
        noise.inputs["Detail"].default_value = 2.0
        noise.inputs["Roughness"].default_value = 0.68
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12
        bump.inputs["Distance"].default_value = 0.018
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.035
    return m


def assign(obj, mat):
    if mat:
        obj.data.materials.append(mat)
    return obj


def uv(name, loc, scale, mat, parent=None, segments=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in obj.data.polygons:
        p.use_smooth = True
    assign(obj, mat)
    if parent:
        obj.parent = parent
    return obj


def cube(name, loc, scale, mat, bevel=0.04, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new("Soft rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    assign(obj, mat)
    if parent:
        obj.parent = parent
    return obj


def cylinder(name, loc, radius, depth, mat, parent=None, vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    mod = obj.modifiers.new("Edge bevel", "BEVEL")
    mod.width = min(radius * 0.12, 0.025)
    mod.segments = 2
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    assign(obj, mat)
    if parent:
        obj.parent = parent
    return obj


def swept_clothing_limb(name, centers, radii, mat, parent, sides=16):
    """One continuous tapered garment mesh with a gently curved centerline."""
    verts=[]
    faces=[]
    for (cx,cy,cz),radius in zip(centers,radii):
        for j in range(sides):
            angle=(2.0*math.pi*j)/sides
            verts.append((cx+math.cos(angle)*radius,cy+math.sin(angle)*radius*0.78,cz))
    for ring in range(len(centers)-1):
        a=ring*sides
        b=(ring+1)*sides
        for j in range(sides):
            j2=(j+1)%sides
            faces.append((a+j,a+j2,b+j2,b+j))
    faces.append(tuple(reversed(tuple(range(sides)))))
    last=(len(centers)-1)*sides
    faces.append(tuple(last+j for j in range(sides)))
    mesh=bpy.data.meshes.new(name+"_Mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    assign(obj,mat)
    for poly in mesh.polygons:
        poly.use_smooth=True
    sub=obj.modifiers.new("Soft tailored surface","SUBSURF")
    sub.levels=2
    sub.render_levels=2
    return obj


def tailored_torso(name, x, y, profile, mat, parent, sides=16):
    """Soft fitted torso: tapered waist, fuller chest, sloping shoulders."""
    verts=[]
    faces=[]
    exponent=2.2  # soft oval cross section, neither box-shaped nor spherical
    for z,half_width,half_depth in profile:
        for j in range(sides):
            a=(2.0*math.pi*j)/sides
            ca,sa=math.cos(a),math.sin(a)
            px=math.copysign(abs(ca)**(2.0/exponent),ca)*half_width
            py=math.copysign(abs(sa)**(2.0/exponent),sa)*half_depth
            verts.append((x+px,y+py,z))
    for ring in range(len(profile)-1):
        a=ring*sides
        b=(ring+1)*sides
        for j in range(sides):
            j2=(j+1)%sides
            faces.append((a+j,a+j2,b+j2,b+j))
    faces.append(tuple(reversed(tuple(range(sides)))))
    last=(len(profile)-1)*sides
    faces.append(tuple(last+j for j in range(sides)))
    mesh=bpy.data.meshes.new(name+"_Mesh")
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent=parent
    assign(obj,mat)
    for poly in mesh.polygons:
        poly.use_smooth=True
    sub=obj.modifiers.new("Smooth tailored silhouette","SUBSURF")
    sub.levels=2
    sub.render_levels=2
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area_light(name, loc, target, energy, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    aim(obj, target)
    return obj


def camera_at(name, loc, target, lens=45):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_end = 100
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    aim(obj, target)
    bpy.context.scene.camera = obj
    return obj


def clay_character(name, x, role):
    root = bpy.data.objects.new(name + "_ROOT", None)
    bpy.context.collection.objects.link(root)
    # Keep the root at the origin; child coordinates carry the lineup offset.
    root.location = (0, 0, 0)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.18

    skin = material(name + "_clay_skin", (0.52, 0.31, 0.22), 0.68, clay=True)
    hair = material(name + "_clay_hair", (0.075, 0.045, 0.032), 0.76, clay=True)
    eye = material(name + "_glossy_eyes", (0.009, 0.006, 0.005), 0.2)
    brow = material(name + "_brows", (0.07, 0.04, 0.03), 0.72, clay=True)
    shoe = material(name + "_shoes", (0.045, 0.05, 0.055), 0.78, clay=True)
    if role == "actor":
        cloth = material(name + "_wardrobe", (0.13, 0.16, 0.22), 0.75, clay=True)
        pants = material(name + "_pants", (0.055, 0.068, 0.09), 0.79, clay=True)
        accent = material(name + "_scarf", (0.22, 0.075, 0.06), 0.76, clay=True)
    else:
        cloth = material(name + "_wardrobe", (0.11, 0.22, 0.19), 0.74, clay=True)
        pants = material(name + "_pants", (0.16, 0.13, 0.09), 0.79, clay=True)
        accent = material(name + "_vest_trim", (0.42, 0.29, 0.12), 0.72, clay=True)

    # Organic tailored torso: shoulders narrow into the neck, chest broadens,
    # and the waist tapers smoothly into the trousers; no box or ball torso.
    tailored_torso(name+"_Torso_Jacket",x,0,[
        (0.665,0.205,0.130),
        (0.725,0.242,0.151),
        (0.805,0.262,0.166),
        (0.925,0.255,0.162),
        (1.075,0.322,0.184),
        (1.185,0.312,0.179),
        (1.285,0.282,0.160),
        (1.385,0.188,0.132),
    ],cloth,root)
    neck=cylinder(name + "_Neck", (x, -0.005, 1.455), 0.092, 0.17, skin, root, 20)
    neck.modifiers[0].width=0.025
    uv(name + "_Head", (x, -0.005, 1.68), (0.265, 0.23, 0.29), skin, root, 32, 20)
    # Hair cap and back volume.
    uv(name + "_HairCap", (x, 0.025, 1.83), (0.27, 0.235, 0.18), hair, root, 32, 20)
    uv(name + "_HairBack", (x, 0.13, 1.66), (0.235, 0.16, 0.28), hair, root)
    # Face points toward -Y; eyes, brows and nose remain minimal and expressive.
    for side, label in [(-1, "L"), (1, "R")]:
        ex = x + side * 0.093
        uv(name + "_Eye_" + label, (ex, -0.217, 1.705), (0.043, 0.027, 0.053), eye, root, 20, 12)
        brow_obj = uv(name + "_Brow_" + label, (ex, -0.217, 1.79), (0.060, 0.027, 0.019), brow, root, 16, 10)
        brow_obj.rotation_euler[1] = side * math.radians(-7)
    uv(name + "_Nose", (x, -0.252, 1.64), (0.046, 0.06, 0.054), skin, root, 18, 12)
    mouth_curve = bpy.data.curves.new(name + "_Mouth_Curve", "CURVE")
    mouth_curve.dimensions = "3D"
    mouth_curve.bevel_depth = 0.008
    mouth_curve.bevel_resolution = 2
    mouth_spline = mouth_curve.splines.new("POLY")
    mouth_spline.points.add(2)
    for point, co in zip(mouth_spline.points, [
        (x-0.065, -0.225, 1.565, 1),
        (x,       -0.237, 1.555, 1),
        (x+0.065, -0.225, 1.565, 1),
    ]):
        point.co = co
    mouth_obj = bpy.data.objects.new(name + "_Mouth", mouth_curve)
    bpy.context.collection.objects.link(mouth_obj)
    mouth_obj.parent = root
    mouth_obj.data.materials.append(brow)
    # Narrow scarf/vest detail sits on top of the tailored garment.
    cube(name + "_FrontAccent", (x, -0.218, 1.15), (0.13, 0.035, 0.40), accent, 0.045, root)
    # Each sleeve is one continuous tapered mesh: no ball-shaped shoulders or elbows.
    for side, label in [(-1, "L"), (1, "R")]:
        shoulder=(x+side*0.27,-0.005,1.34)
        elbow=(x+side*0.405,-0.03,1.02)
        wrist=(x+side*0.37,-0.105,0.745)
        swept_clothing_limb(name+"_Sleeve_"+label,[shoulder,elbow,wrist],[0.125,0.092,0.064],cloth,root)
        cube(name + "_Hand_" + label, (wrist[0], -0.13, 0.68), (0.105, 0.085, 0.14), skin, 0.035, root)
        attach = bpy.data.objects.new(name + "_attach_hand_" + label, None)
        bpy.context.collection.objects.link(attach)
        attach.location = (wrist[0], -0.20, wrist[2]-0.08)
        attach.parent = root
        attach.empty_display_type = "SPHERE"
        attach.empty_display_size = 0.045
    # One continuous trouser leg per side; hips/knees no longer read as round joints.
    for side, label in [(-1, "L"), (1, "R")]:
        lx = x + side * 0.15
        swept_clothing_limb(name+"_Trouser_"+label,[(lx,0.01,0.71),(lx,0.015,0.38),(lx,-0.005,0.105)],[0.145,0.108,0.078],pants,root)
        uv(name + "_Shoe_" + label, (lx, -0.075, 0.045), (0.13, 0.22, 0.075), shoe, root)
    if role == "crew":
        # Diegetic wardrobe clipboard accessory, held at the side.
        board = cube(name + "_Clipboard", (x+0.43, -0.25, 0.74), (0.22, 0.035, 0.30), material(name+"_clipboard_mat",(0.20,0.13,0.085),0.72), 0.018, root)
        cube(name + "_ClipboardClip", (x+0.43, -0.273, 0.885), (0.09, 0.012, 0.035), material(name+"_clip_metal",(0.33,0.35,0.37),0.35,0.55), 0.006, root)
    return root


def save_and_render(path, preview, percentage=35, preview_size=None):
    scene = bpy.context.scene
    # Save each reusable project with the channel's portrait canvas and 60 fps.
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.filepath = preview
    bpy.ops.wm.save_as_mainfile(filepath=path)
    if preview_size:
        scene.render.resolution_x, scene.render.resolution_y = preview_size
    scene.render.resolution_percentage = percentage
    bpy.ops.render.render(write_still=True)


def build_characters():
    scene = reset_scene("ANONYMIZED_CLAY_CHARACTER_LIBRARY")
    floor = material("Preview_Backdrop", (0.065, 0.078, 0.095), 0.85)
    cube("Preview_Ground", (0, 0, -0.12), (8, 4, 0.2), floor, 0.02)
    actor = clay_character("CHR_Actor_Anonymous", -0.72, "actor")
    crew = clay_character("CHR_Wardrobe_Crew", 0.72, "crew")
    actor["role"] = "anonymous fictional actor; not modeled after a real person"
    crew["role"] = "generic wardrobe crew"
    area_light("Key_Softbox", (-2.6, -3.8, 4.0), (0, 0, 1), 460, (1.0, 0.77, 0.62), 3.0)
    area_light("Cool_Rim", (2.4, 1.0, 3.1), (0, 0, 1), 520, (0.35, 0.56, 1.0), 2.5)
    area_light("Front_Fill", (0.0, -4.2, 2.0), (0, 0, 1), 115, (0.78, 0.84, 1.0), 3.0)
    camera_at("Character_Lineup_Camera", (0.0, -7.0, 2.25), (0, 0, 1.02), 52)
    world = bpy.data.worlds.new("Studio_World") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value = (0.018,0.022,0.032,1)
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.25
    path = os.path.join(ASSET_DIR, "characters_library.blend")
    preview = os.path.join(PREVIEW_DIR, "character_lineup.png")
    save_and_render(path, preview, 100, preview_size=(1280, 720))


def build_film_set():
    scene = reset_scene("FILM_SET_CEMETERY_CONTINUITY")
    ground = material("Damp_Set_Ground", (0.075,0.085,0.075), 0.9, clay=True)
    stone = material("Foam_Gravestone_Paint", (0.21,0.24,0.25), 0.88, clay=True)
    trim = material("Set_Fence", (0.075,0.095,0.11), 0.74, clay=True)
    black = material("Stage_Black_Cyc", (0.018,0.022,0.03), 0.9)
    wood = material("Clapper_Wood", (0.16,0.095,0.055), 0.66, clay=True)
    white = material("Clapper_Stripes", (0.72,0.7,0.62), 0.74, clay=True)
    metal = material("Stand_Metal", (0.13,0.15,0.17), 0.34, 0.65)
    screen = material("Phone_Screen_Black", (0.006,0.009,0.013), 0.23)
    softbox = material("Softbox_Diffuser", (0.72,0.77,0.8), 0.55)
    cube("Set_Ground", (0,0,-0.12), (7.0,8.5,0.22), ground, 0.05)
    cube("Black_Studio_Cyc", (0,3.85,2.2), (7.0,0.18,4.5), black, 0.04)
    # Foam gravestones with rounded silhouettes and a small theatrical paint treatment.
    for i,(x,y,h) in enumerate([(-1.65,1.25,1.12),(1.55,1.5,0.98),(-0.65,2.45,0.82),(0.8,2.75,1.18)]):
        body=cube(f"Foam_Gravestone_{i+1}",(x,y,h*0.48),(0.62,0.20,h),stone,0.16)
        body.modifiers[0].segments=5
        # Recessed shallow plaque shape, with no names or dates.
        cube(f"Blank_Plaque_{i+1}",(x,y-0.108,h*0.53),(0.34,0.022,0.19),trim,0.025)
    # Simple background fence gives the set depth and makes the fake set read clearly.
    for x in [-2.6,-2.1,-1.6,-1.1,-0.6,-0.1,0.4,0.9,1.4,1.9,2.4,2.9]:
        cube("Fence_Picket",(x,3.25,0.65),(0.065,0.09,1.25),trim,0.022)
    cube("Fence_Rail_Top",(0.15,3.25,1.18),(5.65,0.11,0.12),trim,0.025)
    cube("Fence_Rail_Bottom",(0.15,3.25,0.31),(5.65,0.11,0.12),trim,0.025)
    # Film gear, explicitly visible to establish the fictional production setting.
    board_x = -0.75
    cube("Clapper_Stand_Base",(board_x,0.35,0.04),(0.54,0.34,0.06),metal,0.02)
    cylinder("Clapper_Stand_Post",(board_x,0.35,0.67),0.024,1.22,metal)
    cube("Clapper_Board_Body",(board_x,0.25,1.30),(0.52,0.09,0.46),wood,0.035)
    cube("Clapper_Board_Hinge",(board_x,0.25,1.545),(0.52,0.10,0.08),white,0.02)
    for x in [board_x-0.19,board_x-0.065,board_x+0.065,board_x+0.19]:
        stripe=cube("Clapper_Stripe",(x,0.32,1.60),(0.07,0.012,0.082),wood,0.005)
        stripe.rotation_euler[1]=math.radians(-20)
    # Tripod and camera body.
    camera_x, camera_y = 1.8, 1.55
    cylinder("Camera_Tripod_Column",(camera_x,camera_y,1.05),0.045,1.45,metal)
    cube("Camera_Body",(camera_x,camera_y,1.92),(0.38,0.28,0.25),metal,0.045)
    camera_lens=cylinder("Camera_Lens",(camera_x-0.24,camera_y,1.92),0.09,0.22,screen)
    camera_lens.rotation_euler[1]=math.radians(-90)
    for ang in [0,2.1,4.2]:
        foot=cube("Tripod_Leg",(camera_x+math.cos(ang)*0.38,camera_y+math.sin(ang)*0.24,0.40),(0.055,0.06,0.92),metal,0.018)
        foot.rotation_euler[1]=math.cos(ang)*math.radians(19)
        foot.rotation_euler[0]=math.sin(ang)*math.radians(18)
    # Softbox on a stand, with visible ribs and motivated warm light.
    cylinder("Softbox_Stand",(-1.3,0.35,1.17),0.035,2.05,metal)
    cube("Softbox_Diffuser",(-1.3,0.30,2.35),(0.68,0.15,0.54),softbox,0.08)
    for x in [-1.56,-1.3,-1.04]:
        cube("Softbox_Rib",(x,0.205,2.35),(0.022,0.025,0.49),metal,0.006)
    # Generic actor and crew, positioned for the continuity-photo action.
    actor_root=clay_character("CHR_Actor_Anonymous",0.0, "actor")
    actor_root.location=(0,-0.35,0)
    crew_root=clay_character("CHR_Wardrobe_Crew",0.0,"crew")
    crew_root.location=(0.90,-0.35,0)
    phone=cube("Phone_Body",(-0.39,-0.23,0.78),(0.16,0.07,0.28),metal,0.022,crew_root)
    phone_screen=cube("Phone_Screen",(-0.39,-0.269,0.78),(0.136,0.012,0.242),screen,0.008,crew_root)
    phone_lens=uv("Phone_Camera_Lens",(-0.39,-0.305,0.865),(0.018,0.008,0.018),softbox,crew_root,16,10)
    # Ground markers read as stage marks, not unexplained graves.
    for x in [-0.45,0.05,0.55]:
        cube("Tape_Mark",(x,-0.36,0.003),(0.17,0.055,0.008),white,0.002)
    area_light("Warm_Set_Key",(-2.5,-3.3,4.1),(0,0.5,0.9),560,(1.0,0.67,0.42),2.7)
    area_light("Cool_Moon_Rim",(2.2,2.2,3.2),(0,0.7,1.0),690,(0.3,0.48,0.85),2.5)
    area_light("Softbox_Practical",(-2.38,0.05,2.30),(0,0,1.0),190,(1.0,0.79,0.58),0.9)
    area_light("Phone_Fill",(0,-3.0,1.7),(0,0,1.2),65,(0.65,0.76,1.0),2.0)
    camera_at("Set_Portrait_Camera",(0.25,-7.2,3.0),(0,0.75,1.22),36)
    world=bpy.data.worlds.new("Night_Stage_World") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world=world
    if world.node_tree is None:
        world.use_nodes=True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value=(0.012,0.016,0.025,1)
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value=0.20
    path=os.path.join(ASSET_DIR,"film_set_cemetery_continuity.blend")
    preview=os.path.join(PREVIEW_DIR,"film_set_cemetery_continuity.png")
    save_and_render(path,preview,65,preview_size=(720,1280))


if __name__ == "__main__":
    build_characters()
    build_film_set()
