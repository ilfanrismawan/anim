"""Build reusable clay/stylized props for the absurd VO. Blender 5.2+, Eevee.
Run with Blender in background using the absolute script path.
Output: assets/absurd_assets.blend and qa/assets_lineup.png
Each reusable collection has one *_Root at origin, dimensions are meter scale,
the face/hero side points toward -Y, and collection names use PROP_/CHR_ prefixes.
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector

PROJECT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT / "assets"
QA = PROJECT / "qa"
FPS = 60


def mat(name, color, rough=0.68, metallic=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    if "Subsurface Weight" in bs.inputs: bs.inputs["Subsurface Weight"].default_value = sss
    # Subtle hand-formed clay grain, with no external textures.
    nt=m.node_tree; noise=nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=115
    noise.inputs["Detail"].default_value=2; bump=nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.10; bump.inputs["Distance"].default_value=.0012
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m

M = {}

def collection(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c

def root(c,name):
    o=bpy.data.objects.new(name+"_Root",None); o.empty_display_type="ARROWS"; o.empty_display_size=.22; c.objects.link(o); return o

def mesh_obj(c,name,kind,loc,scale,material, parent=None, rot=None, bevel=0):
    ops={"cube":bpy.ops.mesh.primitive_cube_add,"sphere":bpy.ops.mesh.primitive_uv_sphere_add,
         "cyl":bpy.ops.mesh.primitive_cylinder_add,"cone":bpy.ops.mesh.primitive_cone_add,
         "torus":bpy.ops.mesh.primitive_torus_add}
    kw={"size":1,"location":loc} if kind=="cube" else {"location":loc}
    if kind=="sphere": kw.update(segments=24,ring_count=16,radius=1)
    if kind=="cyl": kw.update(vertices=32,radius=1,depth=1)
    if kind=="cone": kw.update(vertices=32,radius1=1,radius2=.05,depth=1)
    if kind=="torus": kw.update(major_radius=1,minor_radius=.12,major_segments=32,minor_segments=10)
    ops[kind](**kw); o=bpy.context.object; o.name=name; o.data.name=name+"_Mesh"
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o); o.scale=scale
    if rot: o.rotation_euler=rot
    if material: o.data.materials.append(material)
    if kind!="cube":
        for p in o.data.polygons: p.use_smooth=True
    if bevel:
        b=o.modifiers.new("Soft_Clay_Edges","BEVEL"); b.width=bevel; b.segments=3
    if parent:
        bpy.context.view_layer.update(); mw=o.matrix_world.copy(); o.parent=parent; o.matrix_world=mw
    return o

def capsule(c,n,a,b,r,material,parent):
    a,b=Vector(a),Vector(b); d=b-a
    o=mesh_obj(c,n,"sphere",(a+b)/2,(r,r,d.length/2+r*.3),material,parent)
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); return o

def eyes(c,prefix,y,z,material=None,s=.055):
    material = material or M["dark"]
    for i,x in enumerate((-.105,.105)):
        mesh_obj(c,f"{prefix}_Eye_{i+1}","sphere",(x,y,z),(s,s*.55,s*1.2),material)

def build_noodle_person():
    c=collection("CHR_MieAyam_Transformed"); r=root(c,"MIE_AYAM")
    # Chubby stylized torso, noodle hair and small noodle bowl held at chest.
    mesh_obj(c,"MIE_Torso","sphere",(0,0,1.0),(.40,.27,.54),M["cream"],r)
    mesh_obj(c,"MIE_Head","sphere",(0,0,1.75),(.42,.37,.40),M["skin"],r)
    eyes(c,"MIE",-.345,1.81,s=.05)
    for i in range(9):
        x=-.32+i*.08; z=2.02+math.sin(i*1.2)*.045
        noodle=mesh_obj(c,f"MIE_NoodleHair_{i+1}","torus",(x,-.01,z),(.115,.105,.05),M["noodle"],r)
        noodle.rotation_euler[1]=math.radians((i-4)*6)
    for side in (-1,1):
        capsule(c,f"MIE_Arm_{side}",(side*.30,0,1.27),(side*.52,-.06,.93),.105,M["skin"],r)
        capsule(c,f"MIE_Leg_{side}",(side*.16,0,.62),(side*.18,-.02,.18),.11,M["bluecloth"],r)
        mesh_obj(c,f"MIE_Shoe_{side}","sphere",(side*.18,-.10,.11),(.14,.23,.09),M["dark"],r)
    mesh_obj(c,"MIE_Bowl","cyl",(0,-.42,1.14),(.34,.34,.12),M["red"],r)
    mesh_obj(c,"MIE_Broth","cyl",(0,-.42,1.205),(.29,.29,.025),M["gold"],r)
    for i in range(5): mesh_obj(c,f"MIE_Noodle_{i}","torus",(-.16+i*.08,-.42,1.245),(.09,.055,.022),M["noodle"],r)
    return c

def build_sundel_bogo():
    c=collection("CHR_Sundel_Bogo_Helmet"); r=root(c,"SUNDEL_BOGO")
    mesh_obj(c,"SUND_Dress","cone",(0,0,.85),(.48,.38,.94),M["cream"],r)
    mesh_obj(c,"SUND_Head","sphere",(0,0,1.82),(.34,.31,.36),M["cream"],r)
    # Blue open-face Bogo-style helmet: dome and distinct brim, generic/no branding.
    mesh_obj(c,"BOGO_Dome","sphere",(0,-.005,2.05),(.37,.34,.22),M["blue"],r)
    mesh_obj(c,"BOGO_Brim","cube",(0,-.30,1.99),(.39,.18,.035),M["blue"],r,bevel=.04)
    mesh_obj(c,"BOGO_Visor","sphere",(0,-.29,1.91),(.32,.07,.16),M["screen"],r)
    eyes(c,"SUND",-.305,1.80,s=.038)
    for side in (-1,1):
        capsule(c,f"SUND_Arm_{side}",(side*.28,0,1.30),(side*.4,-.05,.94),.09,M["cream"],r)
    return c

def build_risoles_scooter():
    c=collection("PROP_Risoles_Vario_160_Hybrid"); r=root(c,"RISOLES_VARIO")
    # Crumbed oblong risoles body over a recognizable compact scooter silhouette.
    mesh_obj(c,"VARIO_Frame","cube",(0,0,.58),(1.25,.25,.18),M["dark"],r,bevel=.08)
    for side in (-1,1):
        mesh_obj(c,f"VARIO_Wheel_{side}","torus",(side*.42,0,.26),(.25,.25,.25),M["rubber"],r,rot=(math.pi/2,0,0))
        mesh_obj(c,f"VARIO_Hub_{side}","cyl",(side*.42,-.02,.26),(.09,.09,.06),M["metal"],r,rot=(math.pi/2,0,0))
    mesh_obj(c,"VARIO_Front_Cowl","sphere",(.43,-.01,.70),(.35,.22,.40),M["blue"],r)
    mesh_obj(c,"VARIO_Seat","cube",(-.08,0,.78),(.58,.30,.12),M["dark"],r,bevel=.055)
    capsule(c,"VARIO_Handlebar",(.56,0,1.08),(.85,0,1.08),.045,M["metal"],r)
    mesh_obj(c,"RISOLES_Crust","sphere",(-.08,-.02,1.30),(.67,.32,.32),M["red"],r)
    for i in range(22):
        x=-.60+(i%6)*.19; z=1.12+(i//6)*.12
        mesh_obj(c,f"RISOLES_Crumb_{i+1}","sphere",(x,-.31,z),(.025,.012,.018),M["gold"],r)
    return c

def build_wowo_speaker():
    c=collection("CHR_PakWowo_to_SpeakerMasjid"); r=root(c,"PAK_WOWO")
    mesh_obj(c,"WOWO_Body","sphere",(0,0,.98),(.38,.27,.51),M["brown"],r)
    mesh_obj(c,"WOWO_Head","sphere",(0,0,1.63),(.36,.33,.36),M["skin"],r); eyes(c,"WOWO",-.31,1.68,s=.045)
    mesh_obj(c,"WOWO_Cap","cyl",(0,0,1.97),(.28,.28,.08),M["dark"],r)
    # Speaker cabinet silhouette attached behind shoulder, with horn mouth facing camera.
    mesh_obj(c,"MOSQUE_Speaker_Cabinet","cube",(.43,.03,1.34),(.34,.28,.55),M["white"],r,bevel=.035)
    for i,z in enumerate((1.20,1.44)):
        mesh_obj(c,f"MOSQUE_Speaker_Cone_{i+1}","cone",(.43,-.18,z),(.12,.10,.10),M["dark"],r,rot=(math.pi/2,0,0))
    mesh_obj(c,"MOSQUE_Speaker_Handle","cube",(.43,.02,1.66),(.22,.08,.06),M["metal"],r,bevel=.025)
    return c

def build_ramen_ktp():
    c=collection("PROP_Ramen_Matcha_KTP"); r=root(c,"RAMEN_KTP")
    mesh_obj(c,"RAMEN_Bowl","cyl",(0,0,.22),(.60,.60,.22),M["matcha"],r)
    mesh_obj(c,"RAMEN_Rim","torus",(0,0,.36),(.57,.57,.07),M["cream"],r)
    mesh_obj(c,"RAMEN_Broth","cyl",(0,0,.37),(.51,.51,.035),M["gold"],r)
    for i in range(6): mesh_obj(c,f"RAMEN_Noodle_{i+1}","torus",(-.25+(i%3)*.25,-.18+(i//3)*.23,.42),(.14,.08,.025),M["noodle"],r)
    # Generic ID card insert, no real personal information.
    mesh_obj(c,"KTP_Card","cube",(.02,-.02,.49),(.55,.34,.028),M["blue"],r,rot=(0,math.radians(9),math.radians(-6)),bevel=.02)
    mesh_obj(c,"KTP_Portrait","sphere",(-.17,-.04,.514),(.065,.018,.08),M["skin"],r)
    for i in range(3): mesh_obj(c,f"KTP_Line_{i+1}","cube",(.06,-.10+i*.055,.516),(.23,.018,.006),M["cream"],r)
    return c

def build_phone_fan():
    c=collection("PROP_Kipas_Scroll_Phone"); r=root(c,"FAN_PHONE")
    mesh_obj(c,"FAN_Base","cyl",(0,0,.13),(.42,.35,.10),M["white"],r)
    mesh_obj(c,"FAN_Stem","cyl",(0,0,.72),(.08,.08,.62),M["white"],r)
    mesh_obj(c,"FAN_Hub","sphere",(0,0,1.37),(.14,.14,.14),M["gold"],r)
    for i in range(3):
        a=2*math.pi*i/3
        b=mesh_obj(c,f"FAN_Blade_{i+1}","sphere",(.33*math.cos(a),.33*math.sin(a),1.38),(.34,.12,.055),M["bluecloth"],r)
        b.rotation_euler[2]=a
    mesh_obj(c,"FAN_Grill","torus",(0,0,1.38),(.61,.61,.035),M["metal"],r,rot=(math.pi/2,0,0))
    # Generic glowing phone mounted at the stand; no social-media logo.
    mesh_obj(c,"PHONE_Body", "cube",(.18,-.37,.82),(.24,.06,.43),M["dark"],r,bevel=.025)
    mesh_obj(c,"PHONE_Screen","cube",(.18,-.406,.82),(.205,.012,.39),M["screen"],r,bevel=.01)
    for i in range(4): mesh_obj(c,f"PHONE_FeedTile_{i+1}","cube",(.18,-.416,.68+i*.085),(.16,.008,.055),M["blue" if i%2 else "cream"],r,bevel=.008)
    return c

def build_angry_bolster():
    c=collection("PROP_Bolster_Ngambek_WC"); r=root(c,"BOLSTER_WC")
    mesh_obj(c,"BOLSTER_Body","sphere",(0,0,.52),(.68,.25,.25),M["pink"],r)
    for side in (-1,1):
        mesh_obj(c,f"BOLSTER_End_{side}","sphere",(side*.58,0,.52),(.16,.24,.24),M["red"],r)
    # Crossed brows and a small frown make the expression legible, not scary.
    for i,x in enumerate((-.15,.15)):
        brow=mesh_obj(c,f"BOLSTER_Brow_{i}","cube",(x,-.235,.65),(.15,.035,.035),M["dark"],r)
        brow.rotation_euler[1]=math.radians(18 if i==0 else -18)
        mesh_obj(c,f"BOLSTER_Eye_{i}","sphere",(x,-.255,.56),(.035,.02,.045),M["dark"],r)
    mouth=mesh_obj(c,"BOLSTER_Frown","torus",(0,-.25,.45),(.08,.025,.04),M["dark"],r); mouth.scale.z=.5
    mesh_obj(c,"WC_Brush_Handle","cyl",(.72,0,.47),(.035,.035,.37),M["white"],r,rot=(0,math.radians(60),0))
    mesh_obj(c,"WC_Brush_Head","sphere",(.90,0,.22),(.13,.11,.10),M["cream"],r)
    return c

def build_pns_streamer():
    c=collection("CHR_PNS_StreamCreator"); r=root(c,"PNS_STREAMER")
    # Generic, original young civil-servant streamer: no real insignia or platform marks.
    mesh_obj(c,"STREAM_Torso","sphere",(0,0,1.03),(.38,.27,.48),M["brown"],r)
    mesh_obj(c,"STREAM_Shirt","cube",(0,-.22,1.18),(.22,.035,.23),M["gold"],r,bevel=.018)
    mesh_obj(c,"STREAM_Head","sphere",(0,0,1.70),(.34,.32,.36),M["skin"],r); eyes(c,"STREAM",-.30,1.74,s=.045)
    mesh_obj(c,"STREAM_Hair","sphere",(0,.01,1.98),(.34,.30,.15),M["dark"],r)
    mesh_obj(c,"STREAM_ID_Card","cube",(-.20,-.28,1.04),(.14,.025,.18),M["blue"],r,bevel=.01)
    for side in (-1,1):
        capsule(c,f"STREAM_Arm_{side}",(side*.28,0,1.27),(side*.40,-.22,1.02),.09,M["skin"],r)
        capsule(c,f"STREAM_Leg_{side}",(side*.16,0,.67),(side*.17,-.02,.18),.11,M["brown"],r)
        mesh_obj(c,f"STREAM_Shoe_{side}","sphere",(side*.17,-.10,.10),(.13,.20,.08),M["dark"],r)
    # Desk streaming kit: ring light, generic phone, microphone and simple stand.
    mesh_obj(c,"STREAM_RingLight","torus",(.78,-.05,1.72),(.39,.39,.06),M["cream"],r,rot=(math.pi/2,0,0))
    mesh_obj(c,"STREAM_Phone","cube",(.78,-.10,1.72),(.15,.06,.29),M["dark"],r,bevel=.018)
    mesh_obj(c,"STREAM_Screen","cube",(.78,-.137,1.72),(.125,.012,.25),M["screen"],r,bevel=.01)
    mesh_obj(c,"STREAM_MicStand","cyl",(.45,-.04,.60),(.025,.025,.50),M["metal"],r)
    mesh_obj(c,"STREAM_Mic","sphere",(.45,-.10,1.10),(.08,.08,.13),M["dark"],r)
    return c

def build_installment_storm():
    c=collection("PROP_Cicilan_Storm_Fan"); r=root(c,"CICILAN_STORM")
    # Coin-like rain around a compact table fan makes the debt storm readable.
    mesh_obj(c,"FAN_Stand","cyl",(0,0,.20),(.32,.30,.14),M["dark"],r)
    mesh_obj(c,"FAN_Pole","cyl",(0,0,.64),(.07,.07,.56),M["metal"],r)
    mesh_obj(c,"FAN_Cage","torus",(0,0,1.15),(.47,.47,.06),M["metal"],r,rot=(math.pi/2,0,0))
    mesh_obj(c,"FAN_Rotor","cyl",(0,-.03,1.15),(.12,.12,.12),M["gold"],r)
    for i in range(4):
        a=math.pi*i/2
        blade=mesh_obj(c,f"FAN_RotorBlade_{i+1}","sphere",(.23*math.cos(a),.23*math.sin(a),1.15),(.24,.085,.045),M["bluecloth"],r); blade.rotation_euler[2]=a
    for i in range(8):
        a=2*math.pi*i/8; x=.78*math.cos(a); y=.55*math.sin(a); z=.95+(i%3)*.22
        coin=mesh_obj(c,f"CICILAN_Coin_{i+1}","cyl",(x,y,z),(.075,.075,.018),M["gold"],r,rot=(math.pi/2,0,0))
        coin.rotation_euler[2]=a
    return c

def build_misc():
    # Streetlight signature gag and a separate stylized bowl of bubur lemu.
    c=collection("PROP_Tiang_TTD_BuburLemu"); r=root(c,"TIANG_BUBUR")
    mesh_obj(c,"STREETLIGHT_Pole","cyl",(-.48,0,1.0),(.12,.12,1.0),M["metal"],r)
    mesh_obj(c,"STREETLIGHT_Lamp","sphere",(-.48,0,2.02),(.22,.20,.12),M["cream"],r)
    mesh_obj(c,"SIGN_Paper","cube",(-.12,-.18,1.12),(.48,.035,.34),M["cream"],r,bevel=.02)
    mesh_obj(c,"SIGN_Signature","torus",(-.12,-.21,1.15),(.15,.018,.04),M["blue"],r)
    mesh_obj(c,"BUBUR_Bowl","cyl",(.56,0,.17),(.42,.42,.17),M["red"],r)
    mesh_obj(c,"BUBUR_Lemu","cyl",(.56,0,.28),(.35,.35,.06),M["cream"],r)
    for i in range(5): mesh_obj(c,f"BUBUR_Garnish_{i}","sphere",(.38+(i%3)*.15,-.12+(i//3)*.15,.34),(.045,.045,.025),M["leaf"],r)
    return c

def setup_preview(cols):
    sc=bpy.context.scene
    # Layout is a QA-only lineup scene; every asset remains in its own reusable collection.
    for i,c in enumerate(cols):
        row=i//4; col=i%4; dx=(col-1.5)*3.2; dy=0; dz=-row*3.05
        # Keep source asset collections available as appendable data, but render only their instances.
        sc.collection.children.unlink(c)
        inst=bpy.data.objects.new("QA_Instance_"+c.name,None); preview.objects.link(inst)
        inst.instance_type="COLLECTION"; inst.instance_collection=c; inst.location=(dx,dy,dz)
        # Studio plinth + label in preview collection.
        p=mesh_obj(preview,"QA_Plinth_"+c.name,"cyl",(dx,0.0,dz-.08),(1.10,.72,.08),M["dark"])
        p.name="QA_Plinth_"+c.name
        label=bpy.data.curves.new("QA_Label_"+c.name,"FONT"); label.body=c.name.replace("PROP_","",1).replace("CHR_","",1).replace("_"," ")
        label.size=.12; label.extrude=.001
        ob=bpy.data.objects.new("QA_Label_"+c.name,label); preview.objects.link(ob); ob.location=(dx-1.02,-.95,dz-.22); ob.data.materials.append(M["cream"])
    world=bpy.data.worlds.new("World_Studio"); world.use_nodes=True; world.node_tree.nodes["Background"].inputs["Color"].default_value=(.12,.15,.20,1); world.node_tree.nodes["Background"].inputs["Strength"].default_value=.35; sc.world=world
    def area(name,loc,power,color,size,target=(0,0,-1.5)):
        data=bpy.data.lights.new(name,"AREA"); data.energy=power; data.color=color; data.shape="DISK"; data.size=size
        o=bpy.data.objects.new(name,data); preview.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    area("QA_Key",(0,-7,8),1150,(1.0,.78,.57),7)
    area("QA_Fill",(7,-3,3),700,(.48,.68,1.0),6)
    area("QA_Rim",(-6,4,4),1000,(.35,.58,1.0),5)
    data=bpy.data.cameras.new("QA_Camera"); cam=bpy.data.objects.new("QA_Camera",data); preview.objects.link(cam)
    cam.location=(0,-16,4.2); target=Vector((0,0,-1.45)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler(); data.type="ORTHO"; data.ortho_scale=14.0; sc.camera=cam
    sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples=24
    sc.render.resolution_x=1600; sc.render.resolution_y=1200; sc.render.resolution_percentage=100
    sc.render.image_settings.file_format="PNG"; sc.render.filepath=str(QA/"assets_lineup.png")
    sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
    sc.camera.data.lens=50

def main():
    ASSETS.mkdir(parents=True,exist_ok=True); QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene; sc.render.fps=FPS; sc.render.fps_base=1.0; sc.unit_settings.system="METRIC"
    sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x=1080; sc.render.resolution_y=1920
    sc.view_settings.view_transform="AgX"
    global M,preview
    # Rebuild material library after factory reset.
    M={"skin":mat("MAT_Clay_Skin",(.58,.30,.20),.67,sss=.045),"cream":mat("MAT_Clay_Cream",(.91,.82,.62)),
       "noodle":mat("MAT_Noodle_Golden",(.93,.60,.15)),"leaf":mat("MAT_Bokchoy_Green",(.14,.42,.20)),
       "red":mat("MAT_Risoles_Crust",(.66,.27,.09)),"dark":mat("MAT_Deep_Charcoal",(.035,.045,.055),.42),
       "metal":mat("MAT_Matte_Metal",(.30,.36,.40),.32,.55),"blue":mat("MAT_Bogo_Blue",(.08,.29,.65),.28,.15),
       "white":mat("MAT_Speaker_Ivory",(.82,.83,.78),.42),"brown":mat("MAT_Wowo_Jacket",(.28,.16,.10)),
       "matcha":mat("MAT_Matcha",(.38,.52,.18)),"pink":mat("MAT_Bolster_Pink",(.72,.28,.40)),
       "gold":mat("MAT_Installment_Gold",(.84,.60,.13),.4,.4),"screen":mat("MAT_Screen_Glow",(.08,.42,.55),.24),
       "rubber":mat("MAT_Rubber",(.06,.07,.075),.8),"bluecloth":mat("MAT_Cloth_Blue",(.14,.30,.42),.82)}
    builders=[build_noodle_person,build_sundel_bogo,build_risoles_scooter,build_wowo_speaker,
              build_ramen_ktp,build_phone_fan,build_pns_streamer,build_angry_bolster,
              build_installment_storm,build_misc]
    cols=[fn() for fn in builders]
    # Export each reusable collection as a self-contained appendable .blend, following repo convention.
    for c in cols:
        filename=c.name.lower()+".blend"
        bpy.data.libraries.write(str(ASSETS/filename), {c}, fake_user=True, compress=True)
    preview=bpy.data.collections.new("QA_Preview_Only"); sc.collection.children.link(preview)
    setup_preview(cols)
    out=ASSETS/"absurd_assets.blend"; bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    bpy.ops.render.render(write_still=True)
    print("ASSET_LIBRARY",out); print("QA_PREVIEW",QA/"assets_lineup.png")

if __name__=="__main__": main()
