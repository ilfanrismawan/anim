import bpy
from pathlib import Path
ROOT=Path(__file__).parent
scene=bpy.context.scene
styles={
 'Black matte glass-filled nylon':('S02_Matte_Glass_Filled_Nylon',(0.009,0.011,0.015,1),0.64,0.0,0.035,0.00035),
 'Black-oxide steel fasteners':('S02_Blackened_Steel',(0.015,0.018,0.022,1),0.40,0.48,0.025,0.00025),
 'Black rubberized contact pads':('S02_Matte_Rubber',(0.004,0.005,0.007,1),0.82,0.0,0.07,0.00045),
 'Pivot collar black polymer':('S02_Pivot_Polymer',(0.008,0.010,0.014,1),0.58,0.0,0.035,0.00035),
}
newmats={}
for src_name,(new_name,color,rough,metal,bump_strength,bump_distance) in styles.items():
 mat=bpy.data.materials.get(new_name) or bpy.data.materials.new(new_name)
 mat.diffuse_color=color; mat.use_nodes=True
 nodes=mat.node_tree.nodes; nodes.clear(); links=mat.node_tree.links
 out=nodes.new('ShaderNodeOutputMaterial'); out.location=(520,80)
 bs=nodes.new('ShaderNodeBsdfPrincipled'); bs.location=(270,80)
 bs.inputs['Base Color'].default_value=color; bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
 if 'Specular IOR Level' in bs.inputs: bs.inputs['Specular IOR Level'].default_value=0.28 if metal==0 else 0.42
 if 'Coat Weight' in bs.inputs: bs.inputs['Coat Weight'].default_value=0.05 if metal==0 else 0.0
 links.new(bs.outputs['BSDF'],out.inputs['Surface'])
 tc=nodes.new('ShaderNodeTexCoord'); tc.location=(-620,40)
 noise=nodes.new('ShaderNodeTexNoise'); noise.location=(-400,40); noise.inputs['Scale'].default_value=240; noise.inputs['Detail'].default_value=2; noise.inputs['Roughness'].default_value=0.68
 bump=nodes.new('ShaderNodeBump'); bump.location=(40,-100); bump.inputs['Strength'].default_value=bump_strength; bump.inputs['Distance'].default_value=bump_distance
 links.new(tc.outputs['Generated'],noise.inputs['Vector']); links.new(noise.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 newmats[src_name]=mat
for obj in scene.objects:
 if not hasattr(obj.data,'materials'): continue
 for i,old in enumerate(obj.data.materials):
  if not old: continue
  key=old.name.removeprefix('SHOT02_')
  if key in newmats: obj.data.materials[i]=newmats[key]
for name,color in {'LIGHT_Key':(0.92,0.95,1.0),'LIGHT_Fill':(0.86,0.90,1.0),'LIGHT_Rim':(0.98,0.99,1.0)}.items():
 obj=bpy.data.objects.get(name)
 if obj and obj.type=='LIGHT': obj.data.color=color
rig=bpy.data.objects.get('RIG_MountVibration')
if rig:
 rig['vibration_amplitude_m']=0.0018
 rig['vibration_motion_note']='Illustrative 1.8 mm motion for readability; not a measured product value.'
scene['shot_id']='SHOT_02'; scene['scientific_caveat']='Vibration amplitude is an illustrative visual cue, not a measurement of a specific holder or phone.'; scene['preview_only']='Three still PNGs; no video preview generated.'
scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100; scene.render.fps=60; scene.frame_start=271; scene.frame_end=396
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=16
outdir=ROOT/'preview_png_v003'; outdir.mkdir(parents=True,exist_ok=True)
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'shot_02_preview_scene_v003.blend'))
for f in (271,277,283):
 scene.frame_set(f); scene.render.filepath=str(outdir/f'S02_preview_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('PREVIEW_PNG',f,scene.render.filepath)
print('SETTINGS',scene.render.engine,scene.render.resolution_x,scene.render.resolution_y,scene.render.fps,scene.frame_start,scene.frame_end)
print('MATERIALS',[(k,newmats[k].name,tuple(round(v,4) for v in next(n for n in newmats[k].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value)) for k in newmats])
