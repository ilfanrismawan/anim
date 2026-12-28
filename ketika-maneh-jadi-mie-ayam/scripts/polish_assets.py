"""Non-destructive polish pass: opens the approved source library and writes new files."""
import json
import math
from pathlib import Path
import bpy
from mathutils import Vector

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / "assets" / "absurd_assets.blend"
OUT = PROJECT / "assets" / "polished"
QA = PROJECT / "qa" / "polished_assets_lineup.png"
MANIFEST = json.loads((PROJECT / "asset_manifest.json").read_text(encoding="utf-8"))

def parent_keep_world(obj, root):
    bpy.context.view_layer.update(); matrix=obj.matrix_world.copy(); obj.parent=root; obj.matrix_world=matrix

def add_primitive(coll, root, name, kind, loc, scale, material, rot=None, bevel=0.0):
    if name in bpy.data.objects:
        return bpy.data.objects[name]
    ops={"cube":bpy.ops.mesh.primitive_cube_add,"sphere":bpy.ops.mesh.primitive_uv_sphere_add,
         "cyl":bpy.ops.mesh.primitive_cylinder_add,"torus":bpy.ops.mesh.primitive_torus_add}
    kw={"location":loc}
    if kind=="cube": kw["size"]=1
    elif kind=="sphere": kw.update(segments=32,ring_count=20,radius=1)
    elif kind=="cyl": kw.update(vertices=32,radius=1,depth=1)
    elif kind=="torus": kw.update(major_radius=1,minor_radius=.10,major_segments=48,minor_segments=12)
    ops[kind](**kw); obj=bpy.context.object; obj.name=name; obj.data.name=name+"_Mesh"
    for old in list(obj.users_collection): old.objects.unlink(obj)
    coll.objects.link(obj); obj.scale=scale
    if rot: obj.rotation_euler=rot
    if material: obj.data.materials.append(material)
    if kind!="cube":
        for poly in obj.data.polygons: poly.use_smooth=True
    if bevel:
        mod=obj.modifiers.new("Polished_Soft_Edge","BEVEL"); mod.width=bevel; mod.segments=4
    parent_keep_world(obj,root)
    return obj

def get(coll_name, object_name):
    coll=bpy.data.collections.get(coll_name); obj=bpy.data.objects.get(object_name)
    if coll is None or obj is None: raise RuntimeError(f"Missing polish target {coll_name}/{object_name}")
    return coll,obj

def material(name):
    m=bpy.data.materials.get(name)
    if m is None: raise RuntimeError(f"Missing material {name}")
    return m

def polish_clay():
    # Preserve the hand-made surface while softening the speckled bump in the first preview.
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for node in m.node_tree.nodes:
            if node.bl_idname=="ShaderNodeTexNoise" and node.inputs.get("Scale") and node.inputs["Scale"].default_value >= 100:
                node.inputs["Scale"].default_value=78
            elif node.bl_idname=="ShaderNodeBump":
                node.inputs["Strength"].default_value=min(node.inputs["Strength"].default_value,.02)
                node.inputs["Distance"].default_value=min(node.inputs["Distance"].default_value,.0002)

def eyebrow_pair(coll,root,prefix,y,z,dark,expression="alert"):
    for i,side in enumerate((-1,1)):
        angle=math.radians((10 if side<0 else -10) if expression=="alert" else ((18 if side<0 else -18) if expression=="angry" else 0))
        add_primitive(coll,root,f"{prefix}_Brow_{i+1}","cube",(side*.105,y,z),(.12,.028,.022),dark,rot=(0,angle,0),bevel=.01)

def polish_faces_and_food():
    dark=material("MAT_Deep_Charcoal")
    coll,root=get("CHR_MieAyam_Transformed","MIE_AYAM_Root")
    eyebrow_pair(coll,root,"MIE",-.365,1.92,dark,"alert")
    green=material("MAT_Bokchoy_Green")
    add_primitive(coll,root,"MIE_Bokchoy_Garnish","sphere",(.20,-.46,1.25),(.09,.045,.035),green)
    # Brow and garnish refinements belong in their reusable source collection too.
    for coll_name,root_name,prefix,y,z in (
        ("CHR_Sundel_Bogo_Helmet","SUNDEL_BOGO_Root","SUND",-.315,1.89),
        ("CHR_PakWowo_to_SpeakerMasjid","PAK_WOWO_Root","WOWO",-.33,1.77),
        ("CHR_PNS_StreamCreator","PNS_STREAMER_Root","STREAM",-.32,1.84),
    ):
        c,r=get(coll_name,root_name); eyebrow_pair(c,r,prefix,y,z,dark,"angry" if prefix=="WOWO" else "neutral")

def polish_sundel():
    coll,root=get("CHR_Sundel_Bogo_Helmet","SUNDEL_BOGO_Root")
    cream=material("MAT_Clay_Cream")
    add_primitive(coll,root,"SUND_UpperTorso","sphere",(0,0,1.43),(.31,.29,.34),cream)
    for side in (-1,1):
        add_primitive(coll,root,f"SUND_Shoulder_{side}","sphere",(side*.25,0,1.36),(.15,.18,.17),cream)
    # Add a soft inner rim to give the open-face helmet a clearer molded edge.
    blue=material("MAT_Bogo_Blue")
    add_primitive(coll,root,"BOGO_EarTrim_L","sphere",(-.335,-.03,1.99),(.035,.22,.07),blue)
    add_primitive(coll,root,"BOGO_EarTrim_R","sphere",(.335,-.03,1.99),(.035,.22,.07),blue)

def rod_between(coll,root,name,p0,p1,radius,mat):
    if name in bpy.data.objects: return bpy.data.objects[name]
    p0,p1=Vector(p0),Vector(p1); delta=p1-p0
    obj=add_primitive(coll,root,name,"cyl",(p0+p1)/2,(radius,radius,delta.length/2),mat)
    obj.rotation_mode="QUATERNION"; obj.rotation_quaternion=delta.to_track_quat("Z","Y"); return obj

def polish_scooter():
    coll,root=get("PROP_Risoles_Vario_160_Hybrid","RISOLES_VARIO_Root")
    metal=material("MAT_Matte_Metal"); cream=material("MAT_Clay_Cream"); gold=material("MAT_Installment_Gold")
    # Radial markers make the wheels read clearly at mobile scale.
    for side in (-1,1):
        cx=side*.42
        for i in range(8):
            a=2*math.pi*i/8
            rod_between(coll,root,f"VARIO_Spoke_{side}_{i+1}",(cx+.075*math.cos(a),-.048,.26+.075*math.sin(a)),
                        (cx+.22*math.cos(a),-.048,.26+.22*math.sin(a)),.009,metal)
    add_primitive(coll,root,"VARIO_Headlight","sphere",(.67,-.18,.83),(.105,.035,.075),cream)
    for side in (-1,1):
        add_primitive(coll,root,f"VARIO_TurnSignal_{side}","sphere",(.65+side*.12,-.16,.69),(.035,.028,.03),gold)
    add_primitive(coll,root,"VARIO_FrontBadge","cube",(.43,-.224,.67),(.11,.016,.055),cream,bevel=.018)

def polish_wowo():
    coll,root=get("CHR_PakWowo_to_SpeakerMasjid","PAK_WOWO_Root")
    brown=material("MAT_Wowo_Jacket"); dark=material("MAT_Deep_Charcoal")
    for side in (-1,1):
        x=side*.15
        add_primitive(coll,root,f"WOWO_Leg_{side}","sphere",(x,0,.39),(.13,.17,.28),brown)
        add_primitive(coll,root,f"WOWO_Shoe_{side}","sphere",(x,-.06,.13),(.14,.21,.09),dark)
    # Small handles connect the horn mouths visually to the cabinet face.
    metal=material("MAT_Matte_Metal")
    for i,z in enumerate((1.20,1.44)):
        add_primitive(coll,root,f"MOSQUE_Cone_Rim_{i+1}","torus",(.43,-.205,z),(.125,.03,.125),metal,rot=(math.pi/2,0,0))

def polish_toilet():
    coll,root=get("PROP_Bolster_Ngambek_WC","BOLSTER_WC_Root")
    white=material("MAT_Clay_Cream"); dark=material("MAT_Deep_Charcoal")
    # Toilet set sits behind and to the right of the angry bolster, without replacing its source mesh.
    add_primitive(coll,root,"WC_Cistern","cube",(1.02,.38,.69),(.42,.27,.53),white,bevel=.055)
    add_primitive(coll,root,"WC_Base","sphere",(1.02,.10,.26),(.32,.43,.29),white)
    add_primitive(coll,root,"WC_Bowl","cyl",(1.02,-.12,.39),(.30,.38,.12),white,bevel=.025)
    add_primitive(coll,root,"WC_Seat","torus",(1.02,-.18,.47),(.27,.34,.045),dark)
    add_primitive(coll,root,"WC_FlushButton","cyl",(1.02,.24,.968),(.055,.055,.018),material("MAT_Matte_Metal"))
    add_primitive(coll,root,"WC_BrushCup","cyl",(.73,-.18,.15),(.09,.09,.14),dark,bevel=.018)

def curve_line(coll,root,name,points,mat,depth=.009):
    if name in bpy.data.objects: return bpy.data.objects[name]
    data=bpy.data.curves.new(name+"_Curve","CURVE"); data.dimensions="3D"; data.resolution_u=16; data.bevel_depth=depth; data.bevel_resolution=3
    spline=data.splines.new("BEZIER"); spline.bezier_points.add(len(points)-1)
    for bp,co in zip(spline.bezier_points,points):
        bp.co=co; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
    obj=bpy.data.objects.new(name,data); coll.objects.link(obj); data.materials.append(mat); parent_keep_world(obj,root); return obj

def polish_ramen():
    coll,root=get("PROP_Ramen_Matcha_KTP","RAMEN_KTP_Root")
    steam=material("MAT_Clay_Cream")
    for i,x in enumerate((-.22,0,.22)):
        curve_line(coll,root,f"RAMEN_Steam_{i+1}",[(x,-.02,.48),(x-.06,-.02,.59),(x+.04,-.02,.69),(x-.01,-.02,.79)],steam,.008)

def polish_installments():
    coll,root=get("PROP_Cicilan_Storm_Fan","CICILAN_STORM_Root")
    wind=material("MAT_Screen_Glow")
    for i,z in enumerate((.9,1.12,1.34)):
        x=-.72-i*.08
        curve_line(coll,root,f"WIND_Gust_{i+1}",[(x,.05,z),(x-.16,-.02,z+.08),(x-.34,-.04,z+.03),(x-.48,.02,z+.12)],wind,.008)

def main():
    if not SOURCE.is_file(): raise FileNotFoundError(SOURCE)
    OUT.mkdir(parents=True,exist_ok=True); QA.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    bpy.context.preferences.filepaths.save_version=0
    polish_clay(); polish_faces_and_food(); polish_sundel(); polish_scooter(); polish_wowo(); polish_toilet(); polish_ramen(); polish_installments()
    # Re-export each collection to a new polishing folder; originals remain untouched.
    for item in MANIFEST["assets"]:
        coll=bpy.data.collections[item["collection"]]
        bpy.data.libraries.write(str(OUT/(coll.name.lower()+"_polished.blend")),{coll},fake_user=True,compress=True)
    # Widen only QA plinths slightly to accommodate the added WC silhouette.
    for obj in bpy.data.objects:
        if obj.name.startswith("QA_Plinth_"):
            obj.scale.x=1.28; obj.scale.y=1.05
    scene=bpy.context.scene
    scene.render.filepath=str(QA)
    scene.render.resolution_x=1600; scene.render.resolution_y=1200; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.eevee.taa_render_samples=24
    scene.view_settings.view_transform="AgX"; scene.view_settings.look="AgX - Medium High Contrast"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"absurd_assets_polished.blend"),compress=True)
    scene.render.filepath=str(QA); bpy.ops.render.render(write_still=True)
    print("POLISHED_LIBRARY",OUT/"absurd_assets_polished.blend")
    print("POLISHED_PREVIEW",QA)

if __name__=="__main__": main()
