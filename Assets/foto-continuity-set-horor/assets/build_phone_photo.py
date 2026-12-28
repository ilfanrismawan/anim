import bpy
import math
import os
from mathutils import Vector

ROOT=r"D:\Anim\video\foto-continuity-set-horor"
ASSET_DIR=os.path.join(ROOT,"assets")
PREVIEW_DIR=os.path.join(ROOT,"previews")
os.makedirs(ASSET_DIR,exist_ok=True)
os.makedirs(PREVIEW_DIR,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0


def mat(name,color,rough=0.7,metal=0.0,emission=0.0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bsdf=m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=(*color,1)
    bsdf.inputs["Roughness"].default_value=rough
    bsdf.inputs["Metallic"].default_value=metal
    if emission and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value=(*color,1)
        bsdf.inputs["Emission Strength"].default_value=emission
    return m


def emissive(name,color,strength=1.0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    nt=m.node_tree
    nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial")
    em=nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value=(*color,1)
    em.inputs["Strength"].default_value=strength
    nt.links.new(em.outputs["Emission"],out.inputs["Surface"])
    return m


def add_micrograin(material,scale=150.0,strength=0.03,distance=0.0025):
    nt=material.node_tree
    bsdf=nt.nodes.get("Principled BSDF")
    if not bsdf:
        return
    noise=nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value=scale
    noise.inputs["Detail"].default_value=2.0
    noise.inputs["Roughness"].default_value=0.62
    bump=nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=strength
    bump.inputs["Distance"].default_value=distance
    nt.links.new(noise.outputs["Fac"],bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"],bsdf.inputs["Normal"])


def emissive_atmosphere(name,dark,light):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nt=m.node_tree
    nt.nodes.clear()
    tex=nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value=3.0
    tex.inputs["Detail"].default_value=1.5
    tex.inputs["Roughness"].default_value=0.55
    ramp=nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=0.38
    ramp.color_ramp.elements[0].color=(*dark,1)
    ramp.color_ramp.elements[1].position=0.62
    ramp.color_ramp.elements[1].color=(*light,1)
    em=nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value=0.8
    out=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Fac"],ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"],em.inputs["Color"])
    nt.links.new(em.outputs["Emission"],out.inputs["Surface"])
    return m


def place_in_collection(obj,collection):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    collection.objects.link(obj)


def rounded_box(name,loc,dim,material,bevel):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object
    o.name=name
    o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new("Rounded device edges","BEVEL")
    b.width=bevel
    b.segments=5
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    o.data.materials.append(material)
    return o


def sphere(name,loc,scale,material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=loc)
    o=bpy.context.object
    o.name=name
    o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for p in o.data.polygons: p.use_smooth=True
    o.data.materials.append(material)
    return o


def text3d(body,name,loc,size,material):
    c=bpy.data.curves.new(name,"FONT")
    c.body=body
    c.size=size
    c.extrude=0.0006
    c.space_character=1.1
    o=bpy.data.objects.new(name,c)
    bpy.context.collection.objects.link(o)
    o.location=loc
    o.rotation_euler[0]=math.radians(90)
    c.materials.append(material)
    return o


def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()


def area(name,loc,target,energy,color,size):
    d=bpy.data.lights.new(name,"AREA")
    d.energy=energy
    d.color=color
    d.shape="DISK"
    d.size=size
    o=bpy.data.objects.new(name,d)
    bpy.context.collection.objects.link(o)
    o.location=loc
    aim(o,target)
    return o


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.name="PHONE_CONTINUITY_PHOTO_RECONSTRUCTION"
    scene.render.engine="BLENDER_EEVEE"
    scene.render.resolution_x=1080
    scene.render.resolution_y=1920
    scene.render.resolution_percentage=100
    scene.render.fps=60
    scene.render.fps_base=1.0
    scene.eevee.taa_render_samples=8
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA"
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"

    phone=mat("Phone_Anodized_Graphite",(0.07,0.085,0.10),0.3,0.65)
    bezel=mat("Screen_Bezel",(0.009,0.012,0.016),0.24)
    glass=mat("Photo_Screen_Glass",(0.012,0.018,0.028),0.2,0.08,0.3)
    ui=emissive("UI_Soft_White",(0.78,0.82,0.87),0.8)
    ui_dim=emissive("UI_Dim",(0.28,0.34,0.41),0.65)
    photo_bg=emissive_atmosphere("Reconstructed_Photo_Night",(0.012,0.023,0.043),(0.045,0.075,0.12))
    photo_ground=emissive_atmosphere("Reconstructed_Photo_Ground",(0.015,0.023,0.025),(0.033,0.047,0.047))
    photo_fence=emissive("Reconstructed_Photo_Fence",(0.08,0.11,0.14),0.8)
    anonymous=emissive("Reconstructed_Actor_Clothing",(0.11,0.16,0.23),0.8)
    skin=emissive("Reconstructed_Actor_Clay",(0.32,0.18,0.13),0.9)
    haze_shape=emissive("Illustrative_Grey_Shape",(0.06,0.075,0.09),0.8)
    black=mat("Lens_Black",(0.012,0.015,0.018),0.2,0.15)
    add_micrograin(phone,scale=125.0,strength=0.028,distance=0.002)
    add_micrograin(black,scale=150.0,strength=0.018,distance=0.0015)

    # Upright portrait phone, front facing the camera along -Y.
    rounded_box("PHONE_BODY",(0,0,1.18),(0.86,0.095,1.63),phone,0.10)
    rounded_box("PHONE_BEZEL",(0,-0.052,1.18),(0.785,0.018,1.535),bezel,0.078)
    rounded_box("PHONE_SCREEN",(0,-0.063,1.18),(0.732,0.008,1.45),glass,0.060)
    # Tactile side controls, antenna seams, charging port and speaker perforations.
    rounded_box("Power_Button",(0.435,-0.002,1.50),(0.026,0.135,0.17),phone,0.012)
    rounded_box("Volume_Up_Button",(-0.435,-0.002,1.57),(0.026,0.13,0.11),phone,0.010)
    rounded_box("Volume_Down_Button",(-0.435,-0.002,1.39),(0.026,0.13,0.11),phone,0.010)
    rounded_box("USB_C_Port_Rim",(0,-0.008,0.366),(0.15,0.025,0.026),ui_dim,0.012)
    rounded_box("USB_C_Port_Interior",(0,-0.022,0.366),(0.10,0.009,0.012),black,0.005)
    for side in [-1,1]:
        for i in range(4):
            sphere(f"Bottom_Speaker_{side}_{i}",(side*(0.20+i*0.055),-0.052,0.397),(0.009,0.004,0.009),black)

    # Diegetic gallery UI, made as geometry on the screen, no brand assets.
    rounded_box("Photo_Header",(0,-0.072,1.77),(0.682,0.007,0.19),mat("Photo_Header_Dark",(0.018,0.026,0.038),0.6,0,0.18),0.012)
    arrow_top=rounded_box("Back_Arrow_Upper",(-0.285,-0.088,1.79),(0.062,0.007,0.012),ui,0.005)
    arrow_top.rotation_euler[1]=math.radians(-35)
    arrow_bottom=rounded_box("Back_Arrow_Lower",(-0.285,-0.088,1.75),(0.062,0.007,0.012),ui,0.005)
    arrow_bottom.rotation_euler[1]=math.radians(35)
    text3d("FOTO","Gallery_Title",(-0.19,-0.095,1.735),0.10,ui)
    # Non-specific time label omitted: this is a fictional reconstruction, not a source photo.
    rounded_box("Photo_Panel",(0,-0.074,1.18),(0.675,0.008,0.93),photo_bg,0.012)
    rounded_box("Photo_Horizon",(0,-0.084,0.91),(0.671,0.009,0.30),photo_ground,0.004)
    # Tiny theatrical fence and foam gravestone silhouettes, visibly a stylized reconstruction.
    for i,x in enumerate([-0.28,-0.14,0.0,0.14,0.28]):
        rounded_box(f"Photo_Fence_Post_{i}",(x,-0.092,1.13),(0.018,0.014,0.24),photo_fence,0.005)
    rounded_box("Photo_Fence_Rail_1",(0,-0.093,1.07),(0.64,0.014,0.018),photo_fence,0.005)
    rounded_box("Photo_Fence_Rail_2",(0,-0.093,1.20),(0.64,0.014,0.018),photo_fence,0.005)
    # Anonymous clay performer in the fictional image.
    rounded_box("Photo_Actor_Torso",(-0.11,-0.109,1.11),(0.13,0.035,0.29),anonymous,0.035)
    sphere("Photo_Actor_Head",(-0.11,-0.114,1.34),(0.067,0.042,0.075),skin)
    # Soft grey feature behind the performer; deliberately vague, not a copied photograph.
    sphere("Photo_Grey_Silhouette_Head",(0.03,-0.111,1.35),(0.074,0.034,0.090),haze_shape)
    rounded_box("Photo_Grey_Silhouette_Body",(0.03,-0.108,1.16),(0.13,0.03,0.32),haze_shape,0.055)
    # Slight soft edge around the grey illustrative shape, still fully diegetic within the photo.
    text3d("REKONSTRUKSI","Reconstruction_Label",(-0.30,-0.086,0.735),0.040,ui)

    # Bottom gallery controls and lens/sensor details.
    rounded_box("Photo_Footer",(0,-0.073,0.50),(0.682,0.007,0.24),mat("Photo_Footer_Dark",(0.018,0.026,0.038),0.65,0,0.12),0.012)
    for i,x in enumerate([-0.19,0,0.19]):
        sphere(f"Gallery_Nav_{i}",(x,-0.082,0.50),(0.035,0.008,0.035),ui if i==1 else ui_dim)
    sphere("Front_Camera",(0,-0.073,1.905),(0.027,0.006,0.027),black)
    sphere("Earpiece",(0,-0.072,1.88),(0.075,0.005,0.008),ui_dim)
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,0.30))
    pl=bpy.context.object
    pl.name="Preview_Ground"
    pl.scale=(3,3,1)
    groundmat=mat("Preview_Ground_Mat",(0.055,0.064,0.075),0.88)
    pl.data.materials.append(groundmat)

    area("Warm_Key",(-2.6,-3.4,3.7),(0,0,1.1),260,(1.0,0.76,0.59),2.6)
    area("Cool_Rim",(2.4,0.6,3.0),(0,0,1.2),330,(0.36,0.56,0.9),2.4)
    area("Screen_Fill",(0,-3.0,1.5),(0,0,1.2),25,(0.73,0.82,1.0),2.0)
    cd=bpy.data.cameras.new("Phone_Hero_Camera")
    cd.lens=58
    cd.clip_end=100
    cam=bpy.data.objects.new("Phone_Hero_Camera",cd)
    bpy.context.collection.objects.link(cam)
    cam.location=(0,-3.75,1.46)
    aim(cam,(0,0,1.18))
    scene.camera=cam
    world=bpy.data.worlds.new("Phone_Studio_World")
    world.use_nodes=True
    world.node_tree.nodes.get("Background").inputs["Color"].default_value=(0.012,0.016,0.024,1)
    world.node_tree.nodes.get("Background").inputs["Strength"].default_value=0.25
    scene.world=world

    # Organization for reuse: one movable root, with hardware/UI/photo separated.
    root=bpy.data.objects.new("PHONE_PHOTO_ROOT",None)
    bpy.context.collection.objects.link(root)
    root.empty_display_type="PLAIN_AXES"
    root.empty_display_size=0.12
    asset_collection=bpy.data.collections.new("ASSET_Phone_Photo_Reveal")
    scene.collection.children.link(asset_collection)
    collections={
        "hardware":bpy.data.collections.new("ASSET_Phone_Hardware"),
        "ui":bpy.data.collections.new("ASSET_Gallery_UI"),
        "photo":bpy.data.collections.new("ASSET_Fictional_Photo_Reconstruction"),
        "preview":bpy.data.collections.new("PREVIEW_Stage_Camera_Lights"),
    }
    for key,collection in collections.items():
        if key=="preview": scene.collection.children.link(collection)
        else: asset_collection.children.link(collection)
    for obj in list(scene.objects):
        if obj is root:
            place_in_collection(obj,collections["hardware"])
            continue
        if obj in (pl,cam) or obj.type=="LIGHT":
            place_in_collection(obj,collections["preview"])
            continue
        if obj.name.startswith(("Photo_Actor","Photo_Grey","Photo_Fence","Photo_Horizon","Photo_Panel","Reconstruction_Label")):
            place_in_collection(obj,collections["photo"])
        elif obj.name.startswith(("Photo_Header","Gallery_Title","Back_Arrow","Photo_Footer","Gallery_Nav","Front_Camera","Earpiece")):
            place_in_collection(obj,collections["ui"])
        else:
            place_in_collection(obj,collections["hardware"])
        if obj is not root:
            obj.parent=root

    scene.render.filepath=os.path.join(PREVIEW_DIR,"phone_photo_reveal.png")
    blend=os.path.join(ASSET_DIR,"phone_photo_reveal.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    scene.render.resolution_x=720
    scene.render.resolution_y=1280
    scene.render.resolution_percentage=100
    bpy.ops.render.render(write_still=True)


if __name__=="__main__":
    main()
