"""Build independent provisional blocking scenes and five-frame QA previews.
This phase does not make final renders, MP4s, overlays, or CapCut handoffs.
"""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

P=Path(__file__).resolve().parents[1]
PLAN=json.loads((P/"shot_plan.json").read_text(encoding="utf-8"))
LIB=P/"assets"/"polished"
BED=P.parent/"ketindihan"/"assets"/"SET_bedroom.blend"
KIT=P.parent/"rice-cooker-matang"/"assets"/"kitchen_set.blend"
OUT=P/"scenes"/"blocking"; FRAMES=P/"renders"/"blocking"
PCTS=(0,25,50,75,100); FPS=60

def link_coll(path,name):
    with bpy.data.libraries.load(str(path),link=True) as (src,dst):
        if name not in src.collections: raise KeyError(f"{name} missing from {path}")
        dst.collections=[name]
    return dst.collections[0]

def coll(scene,name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c

def mat(name,color,rough=.72):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    bs=m.node_tree.nodes["Principled BSDF"];bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Roughness"].default_value=rough
    return m

def shape(c,name,kind,loc,scale,m,rot=(0,0,0),bevel=0):
    if kind=="cube": bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    elif kind=="cyl": bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1,depth=1,location=loc)
    elif kind=="sphere": bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=loc)
    else: bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.1,major_segments=32,minor_segments=10,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale;o.rotation_euler=rot
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o)
    if m:o.data.materials.append(m)
    if kind!="cube":
        for f in o.data.polygons:f.use_smooth=True
    if bevel:
        b=o.modifiers.new("Soft_Blockout","BEVEL");b.width=bevel;b.segments=3
    return o

def inst(c,name,loc=(0,0,0),scale=1.0):
    path=LIB/(name.lower()+"_polished.blend");source=link_coll(path,name)
    o=bpy.data.objects.new("INST_"+name,None);c.objects.link(o);o.instance_type="COLLECTION";o.instance_collection=source
    o.location=loc;o.scale=(scale,scale,scale);return o

def clone_subset(c,source,root_name,names,loc=(0,0,0),scale=1.0,root_source_name="TIANG_BUBUR_Root"):
    src_root=source.objects.get(root_source_name)
    root=src_root.copy();root.name=root_name;root.parent=None;c.objects.link(root)
    root.location=loc;root.scale=(scale,scale,scale)
    for name in names:
        src=source.objects.get(name)
        if src is None: raise KeyError(f"{name} missing from {source.name}")
        ob=src.copy();ob.name="SHOT_"+name
        if src.data: ob.data=src.data
        c.objects.link(ob);ob.parent=root
        ob.location=src.location.copy();ob.rotation_euler=src.rotation_euler.copy();ob.scale=src.scale.copy()
    return root

def reuse_set(c,path,name,objname):
    source=link_coll(path,name);o=bpy.data.objects.new(objname,None);c.objects.link(o)
    o.instance_type="COLLECTION";o.instance_collection=source;return o

def dress(c,sid):
    if sid in {"S01","S13"}:
        reuse_set(c,BED,"SET_bedroom","REUSE_Bedroom");return
    if sid in {"S07","S12"}:
        reuse_set(c,KIT,"ASSET_KitchenSet","REUSE_Kitchen");return
    floor=mat("MAT_"+sid+"_Floor",(.17,.19,.21));wall=mat("MAT_"+sid+"_Wall",(.24,.28,.31));trim=mat("MAT_"+sid+"_Trim",(.39,.33,.26))
    shape(c,sid+"_Floor","cube",(0,0,-.12),(5,5,.24),floor,bevel=.02)
    shape(c,sid+"_BackWall","cube",(0,2.05,1.55),(5,.14,3.1),wall,bevel=.02)
    shape(c,sid+"_Baseboard","cube",(0,1.94,.12),(4.9,.08,.24),trim,bevel=.015)
    shape(c,sid+"_DadoRail","cube",(0,1.93,.82),(4.9,.06,.05),trim,bevel=.01)
    for i,x in enumerate((-2,-1,0,1,2)):
        shape(c,f"{sid}_Wainscot_{i}","cube",(x,1.94,.46),(.86,.04,.48),wall,bevel=.018)
    if sid in {"S02","S03","S04"}:
        curb=mat(sid+"_Curb",(.40,.34,.26))
        shape(c,sid+"_Curb","cube",(0,-.8,.12),(5,.26,.24),curb,bevel=.02)
        if sid=="S04":
            shape(c,"STALL_Counter","cube",(0,.3,.72),(2.4,.75,.12),trim,bevel=.035)
            shape(c,"STALL_Front","cube",(0,.65,.38),(2.25,.1,.60),trim,bevel=.02)
    if sid in {"S05","S06"}:
        stone=mat(sid+"_Stone",(.44,.41,.36))
        for x in (-1.35,1.35):
            shape(c,f"{sid}_Column_{x}","cube",(x,1.6,1.45),(.32,.38,2.9),stone,bevel=.03)
        for i,x in enumerate((-.5,0,.5)):
            shape(c,f"{sid}_FlagRed_{i}","cube",(x,1.85,2.35),(.4,.035,.17),mat(f"{sid}_Red_{i}",(.58,.075,.055)))
            shape(c,f"{sid}_FlagWhite_{i}","cube",(x,1.84,2.17),(.4,.035,.17),mat(f"{sid}_White_{i}",(.9,.86,.75)))
    if sid=="S08":
        wood=mat(sid+"_DeskWood",(.36,.23,.14))
        shape(c,sid+"_DeskTop","cube",(0,-.05,.86),(2.2,.78,.1),wood,bevel=.025)
        for x in (-.94,.94):shape(c,f"{sid}_DeskLeg_{x}","cube",(x,-.05,.43),(.09,.66,.82),wood,bevel=.015)
    if sid=="S10":
        tile=mat("BATH_Tile",(.52,.65,.67))
        for row,z in enumerate((.35,.9,1.45,2.,2.55)):
            for col,x in enumerate((-2,-1,0,1,2)):
                shape(c,f"BATH_Tile_{row}_{col}","cube",(x,1.90,z),(.93,.035,.51),tile,bevel=.012)

def add_assets(c,sid):
    result={}
    if sid in {"S01","S13"}:result["mie"]=inst(c,"CHR_MieAyam_Transformed",(.6,.55,.61))
    elif sid=="S02":
        source=link_coll(LIB/"prop_tiang_ttd_buburlemu_polished.blend","PROP_Tiang_TTD_BuburLemu")
        result["pole"]=clone_subset(c,source,"SIGNPOST_TTD",("STREETLIGHT_Pole","STREETLIGHT_Lamp","SIGN_Paper","SIGN_Signature"))
        shape(c,"SIGN_Pen","cyl",(-.15,-.31,1.20),(.018,.018,.23),mat("PEN_Blue",(.055,.12,.26),.32),rot=(0,math.radians(24),math.radians(-22)))
    elif sid=="S03":
        source=link_coll(LIB/"prop_tiang_ttd_buburlemu_polished.blend","PROP_Tiang_TTD_BuburLemu")
        result["pole"]=clone_subset(c,source,"SIGNPOST_SUNDEL",("STREETLIGHT_Pole","SIGN_Paper","SIGN_Signature"),(.82,.15,0),.9)
        source=link_coll(LIB/"chr_sundel_bogo_helmet_polished.blend","CHR_Sundel_Bogo_Helmet")
        sundel_parts=[o.name for o in source.objects if o.name not in {"SUNDEL_BOGO_Root","SUND_Eye_1","SUND_Eye_2"}]
        result["sundel"]=clone_subset(c,source,"SUNDEL_No_Floating_Eyes",sundel_parts,(-.45,0,0),.9,"SUNDEL_BOGO_Root")
    elif sid=="S04":
        result["scooter"]=inst(c,"PROP_Risoles_Vario_160_Hybrid",(-.5,-.62,0),.68)
        source=link_coll(LIB/"prop_tiang_ttd_buburlemu_polished.blend","PROP_Tiang_TTD_BuburLemu")
        for name,loc in (("BUBUR_Bowl",(.45,-.60,.18)),("BUBUR_Lemu",(.45,-.60,.29))):
            src=source.objects.get(name);o=src.copy();o.data=src.data.copy();o.parent=None;c.objects.link(o);o.location=loc
    elif sid in {"S05","S06"}:result["wowo"]=inst(c,"CHR_PakWowo_to_SpeakerMasjid")
    elif sid in {"S07","S12"}:result["ramen"]=inst(c,"PROP_Ramen_Matcha_KTP",(0,-.05,.88))
    elif sid=="S08":
        result["fan"]=inst(c,"PROP_Kipas_Scroll_Phone",(-.55,.25,0),.78)
        result["streamer"]=inst(c,"CHR_PNS_StreamCreator",(.25,0,0),.86)
    elif sid=="S09":
        result["phone"]=inst(c,"PROP_Kipas_Scroll_Phone")
        for i,z in enumerate((.93,.83,.73)):
            shape(c,f"CHAT_Bubble_{i}","cube",(.18,-.424,z),(.14,.009,.05),mat(f"CHAT_{i}",(.12,.36,.52) if i%2==0 else (.82,.79,.68)),bevel=.012)
    elif sid=="S10":result["bolster"]=inst(c,"PROP_Bolster_Ngambek_WC",(-.1,0,0),.92)
    elif sid=="S11":
        result["fan"]=inst(c,"PROP_Cicilan_Storm_Fan",(-.7,.2,0),.8)
        result["mie"]=inst(c,"CHR_MieAyam_Transformed",(.7,0,0),.8)
    return result

def look(cam,pos,target):
    cam.location=pos;cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()

def camera(scene,c,sid):
    data=bpy.data.cameras.new("CAM_"+sid);o=bpy.data.objects.new("CAM_"+sid,data);c.objects.link(o)
    data.sensor_fit="VERTICAL";data.clip_start=.03;data.clip_end=100
    presets={
      "S01":((.6,-1.25,1.98),(.6,.55,2.05),(.6,-1.10,1.95),(.6,.55,2.05),22),
      "S02":((-.25,-2.75,1.55),(-.12,-.15,1.13),(-.18,-2.55,1.42),(-.12,-.15,1.13),42),
      "S03":((.6,-4.8,1.65),(.05,0,1.22),(-.05,-4.6,1.65),(.05,0,1.22),32),
      "S04":((-.7,-4.7,1.55),(-.65,-.2,.95),(.6,-4.5,1.5),(.55,-.2,.95),32),
      "S05":((-.35,-4.2,1.45),(0,0,1.22),(-.15,-3.7,2),(0,0,1.55),32),
      "S06":((.43,-1.65,1.35),(.43,-.18,1.34),(.43,-1.05,1.35),(.43,-.18,1.34),45),
      "S07":((0,-2.55,3),(0,-.05,1.26),(0,-2.1,2.55),(0,-.05,1.25),36),
      "S08":((-1,-5.4,2),(0,0,1.05),(.15,-4.9,1.75),(0,0,1),27),
      "S09":((.18,-1.65,.84),(.18,-.4,.84),(.18,-2.35,1.02),(.18,-.4,.84),45),
      "S10":((-.7,-3.8,1.25),(.25,0,.58),(.45,-3.6,1.18),(.25,0,.58),32),
      "S11":((0,-6,3),(0,0,1.05),(.65,-5.4,2.7),(0,0,1.05),24),
      "S12":((0,-2.45,3.1),(0,-.05,1.25),(0,-2.1,2.6),(0,-.05,1.25),36),
      "S13":((.6,-1.25,1.98),(.6,.55,2.05),(.6,-1.10,1.95),(.6,.55,2.05),22)}
    p0,t0,p1,t1,data.lens=presets[sid];end=scene.frame_end
    for f,p,t in ((1,p0,t0),(end,p1,t1)):
        look(o,p,t);o.keyframe_insert("location",frame=f);o.keyframe_insert("rotation_euler",frame=f)
    scene.camera=o
    def area(name,loc,power,color,size,target):
        d=bpy.data.lights.new(name,"AREA");d.energy=power;d.color=color;d.shape="DISK";d.size=size
        ob=bpy.data.objects.new(name,d);c.objects.link(ob);ob.location=loc
        ob.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    area("LIGHT_Key",(-3.2,-4.2,5),420,(1,.78,.57),4,(0,0,1))
    area("LIGHT_Fill",(3,-2.3,2.5),210,(.55,.72,1),3,(0,0,1))
    area("LIGHT_Rim",(0,2.8,4.2),460,(.45,.62,1),3,(0,0,1))

def build_one(shot):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
    sid=shot["id"];scene=bpy.context.scene;scene.name="Scene_"+sid;stage=coll(scene,"SHOT_"+sid)
    scene.render.engine="BLENDER_EEVEE";scene.render.fps=FPS;scene.render.fps_base=1.0
    scene.frame_start=1;scene.frame_end=round(shot["duration_s"]*FPS)
    scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=35
    scene.render.image_settings.file_format="PNG";scene.eevee.taa_render_samples=16
    scene.view_settings.view_transform="AgX";scene.view_settings.look="AgX - Medium High Contrast"
    scene.unit_settings.system="METRIC";scene["shot_id"]=sid;scene["timing_status"]="provisional; no audio aligned"
    world=bpy.data.worlds.new("WORLD_"+sid);world.use_nodes=True
    world.node_tree.nodes["Background"].inputs["Color"].default_value=(.045,.060,.085,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value=.32;scene.world=world
    dress(stage,sid);objects=add_assets(stage,sid);camera(scene,stage,sid)
    if sid=="S04":
        obj=objects["scooter"]
        for f,x in ((1,-.65),(scene.frame_end,.15)):
            obj.location.x=x;obj.keyframe_insert("location",frame=f)
    if sid=="S08":
        obj=objects["streamer"]
        for f,x in ((1,.48),(scene.frame_end,.22)):
            obj.location.x=x;obj.keyframe_insert("location",frame=f)
    if sid=="S10":
        obj=objects["bolster"]
        for f,x in ((1,-.24),(scene.frame_end,-.03)):
            obj.location.x=x;obj.keyframe_insert("location",frame=f)
    scene.frame_set(1)
    out=OUT/(sid+"_blocking.blend");out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    folder=FRAMES/sid;folder.mkdir(parents=True,exist_ok=True)
    for pct in PCTS:
        f=1+round((scene.frame_end-1)*pct/100);scene.frame_set(f)
        scene.render.filepath=str(folder/f"f{f:04d}.png");bpy.ops.render.render(write_still=True)
    print("BLOCKED",sid,out,flush=True)

def main():
    OUT.mkdir(parents=True,exist_ok=True);FRAMES.mkdir(parents=True,exist_ok=True)
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    requested=args[args.index("--shot")+1] if "--shot" in args else None
    shots=[s for s in PLAN["shots"] if requested is None or s["id"]==requested]
    if requested and not shots:raise KeyError(f"Unknown shot {requested}")
    for shot in shots:build_one(shot)
    all_scenes=sorted(OUT.glob("S*_blocking.blend"))
    rendered_frames=sum(len(list((FRAMES/sid).glob("*.png"))) for sid in [p.stem.replace("_blocking","") for p in all_scenes])
    report={"status":"blocking_preview_only","fps":FPS,"resolution":[1080,1920],"preview_percent":35,"preview_samples":16,
            "sample_percentages":list(PCTS),"frame_samples_per_shot":len(PCTS),"shots":len(all_scenes),
            "updated_shots":len(shots),"total_preview_frames":rendered_frames,
            "scene_files":str(OUT),"frames":str(FRAMES),"timing_status":"provisional until recorded VO alignment"}
    (P/"reports"/"blocking_build.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":main()
