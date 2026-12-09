"""Editable Task08 render/color presets; no changes to existing asset shaders."""
import bpy
PRESETS={'PREVIEW_PRESET':{'resolution':[540,960],'engine':'EEVEE','samples':16},'QUALITY_PRESET':{'resolution':[720,1280],'engine':'EEVEE','samples':32},'FINAL_PRESET':{'resolution':[1080,1920],'engine':'EEVEE','samples':64}}
LOOKS={'LOOK_Everyday':{'exposure':0.,'world_color':[.22,.24,.27],'world_strength':.18},'LOOK_Product':{'exposure':0.,'world_color':[.22,.24,.27],'world_strength':.16},'LOOK_Technical':{'exposure':0.,'world_color':[.035,.048,.065],'world_strength':.10}}
def eevee_engine():
 try:bpy.context.scene.render.engine='PROBE'
 except TypeError as e:
  import re
  return next(x for x in re.findall(r"'([^']+)'",str(e)) if 'EEVEE' in x)
def apply_render_preset(name,scene=None):
 if name not in PRESETS:raise ValueError(name)
 s=scene or bpy.context.scene;p=PRESETS[name];s.render.engine=eevee_engine() if p['engine']=='EEVEE' else p['engine'];s.render.resolution_x,s.render.resolution_y=p['resolution'];s.render.resolution_percentage=100;s.render.fps=30;s.render.image_settings.file_format='PNG';s.render.film_transparent=False
 if hasattr(s,'eevee'):s.eevee.taa_render_samples=p['samples'];s.eevee.use_raytracing=False
 s.render.image_settings.color_mode='RGBA';return p.copy()
def apply_look(name,scene=None):
 s=scene or bpy.context.scene;p=LOOKS[name];s.view_settings.view_transform='AgX';s.view_settings.look='None';s.view_settings.exposure=p['exposure'];s.view_settings.gamma=1;s.view_settings.use_curve_mapping=False
 if hasattr(s.view_settings,'use_white_balance'):s.view_settings.use_white_balance=True;s.view_settings.white_balance_temperature=6500;s.view_settings.white_balance_tint=0
 return {'view_transform':'AgX','look':'None','exposure':p['exposure'],'gamma':1,'white_balance_kelvin':6500,'white_balance_tint':0,'saturation':1,'compositor_grading':False}
if __name__=='__main__':print(apply_render_preset('PREVIEW_PRESET'))
