import bpy, json
s=bpy.context.scene
out={'file':bpy.data.filepath,'camera':s.camera.name if s.camera else None,'frame_start':s.frame_start,'frame_end':s.frame_end,'resolution':[s.render.resolution_x,s.render.resolution_y],'fps':s.render.fps,'objects':[]}
for o in s.objects:
 if o.type in {'MESH','EMPTY','CAMERA','LIGHT'}:
  out['objects'].append({'name':o.name,'type':o.type,'loc':[round(v,4) for v in o.matrix_world.translation],'dim':[round(v,4) for v in o.dimensions],'rot':[round(v,4) for v in o.rotation_euler],'parent':o.parent.name if o.parent else None,'visible':not o.hide_render})
print('SCENE_INFO_JSON='+json.dumps(out))
