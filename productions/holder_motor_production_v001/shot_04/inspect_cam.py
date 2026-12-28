import bpy
print('FILE',bpy.data.filepath)
for o in bpy.context.scene.objects:
 if any(k in o.name.lower() for k in ['camera','lens','phone','body','glass']):
  print(o.name,o.type,'parent',o.parent.name if o.parent else None,'hide',o.hide_render,'mats',[m.name for m in getattr(o.data,'materials',[]) if m])
