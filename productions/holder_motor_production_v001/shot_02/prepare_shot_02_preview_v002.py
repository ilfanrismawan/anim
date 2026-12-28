import bpy
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).parent
scene=bpy.context.scene
# Non-destructive, shot-local material correction: make shader node colors match the black viewport reference.
styles={
 'Black matte glass-filled nylon':((0.008,0.010,0.014,1.0),0.66,0.0),
 'Black-oxide steel fasteners':((0.018,0.022,0.027,1.0),0.38,0.55),
 'Black rubberized contact pads':((0.004,0.005,0.007,1.0),0.80,0.0),
 'Pivot collar black polymer':((0.010,0.013,0.018,1.0),0.58,0.0),
}
newmats={}
for name,(color,rough,metal) in styles.items():
 src=bpy.data.materials.get(name)
 if not src: continue
 mat=src.copy(); mat.name='SHOT02_'+name
 mat.diffuse_color=color
 if mat.node_tree:
  shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if shader:
   shader.inputs['Base Color'].default_value=color
   shader.inputs['Roughness'].default_value=rough
   shader.inputs['Metallic'].default_value=metal
   if 'Specular IOR Level' in shader.inputs: shader.inputs['Specular IOR Level'].default_value=0.28 if metal==0 else 0.42
   if 'Coat Weight' in shader.inputs: shader.inputs['Coat Weight'].default_value=0.06 if metal==0 else 0.0
 newmats[name]=mat
for obj in scene.objects:
 if not hasattr(obj.data,'materials'): continue
 for i,old in enumerate(obj.data.materials):
  if old and old.name in newmats: obj.data.materials[i]=newmats[old.name]
# Neutral softbox tones keep black nylon, rubber and blackened metal from reading bronze.
for name,color in {'LIGHT_Key':(0.92,0.95,1.0),'LIGHT_Fill':(0.86,0.90,1.0),'LIGHT_Rim':(0.98,0.99,1.0)}.items():
 obj=bpy.data.objects.get(name)
 if obj and obj.type=='LIGHT': obj.data.color=color
rig=bpy.data.objects.get('RIG_MountVibration')
if rig:
 rig['vibration_amplitude_m']=0.0018
 rig['vibration_motion_note']='Illustrative 1.8 mm motion for readability; not a measured product value.'
scene['shot_id']='SHOT_02'
scene['scientific_caveat']='Vibration amplitude is an illustrative visual cue, not a measurement of a specific holder or phone.'
scene['preview_only']='Three still PNGs; no video preview generated.'
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.fps=60; scene.frame_start=271; scene.frame_end=396
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
outdir=ROOT/'preview_png_v002'; outdir.mkdir(parents=True,exist_ok=True)
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'shot_02_preview_scene_v002.blend'))
for f in (271,277,283):
 scene.frame_set(f)
 scene.render.filepath=str(outdir/f'S02_preview_{f:04d}.png')
 bpy.ops.render.render(write_still=True)
 print('PREVIEW_PNG',f,scene.render.filepath)
print('SETTINGS',scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.fps,scene.frame_start,scene.frame_end)
print('MATERIALS',[(k,newmats[k].name,tuple(round(v,4) for v in next(n for n in newmats[k].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value)) for k in newmats])
