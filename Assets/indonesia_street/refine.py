import bpy,os,json
from mathutils import Vector
R=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(R,'04_indonesia_street_final.blend'))
s=bpy.context.scene;c=s.camera;c.location=(1,-17.8,2.7);c.rotation_euler=(Vector((-.7,19,3.0))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=28
bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.34,.60,.88,1);bg.inputs[1].default_value=.7
# extend foreground ground and asphalt beyond the frame
for name in ['Jalan aspal','Tanah']:
 o=bpy.data.objects[name];o.scale.y*=1.4
for o in bpy.data.objects:
 if o.name.startswith('Garis tepi'):o.scale.y*=1.4
s.render.resolution_percentage=100
s.render.filepath=os.path.join(R,'preview_final.png')
bpy.data.texts.load(os.path.join(R,'build.py'));bpy.data.texts.load(__file__)
s['Latest_version']='05 - framing and sky refined; 04 preserved'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(R,'05_indonesia_street.blend'))
assert len(s.objects)>3900 and len([o for o in s.objects if o.type=='CAMERA'])==2
bpy.ops.render.render(write_still=True)
with open(os.path.join(R,'validation.json'),'w') as f:json.dump({'reopened_source':True,'objects':len(s.objects),'cameras':2,'missing_images':[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))],'latest_file':bpy.data.filepath,'render':s.render.filepath},f,indent=2)
