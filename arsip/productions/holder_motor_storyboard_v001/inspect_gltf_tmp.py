import bpy, json, pathlib
bpy.ops.import_scene.gltf(filepath=r"D:\Anim\Assets\vario_psx_style_-_han66st\scene.gltf")
rows=[]
for o in bpy.context.scene.objects:
    if o.type in {'MESH','EMPTY'}:
        rows.append({'name':o.name,'type':o.type,'dimensions':list(o.dimensions),'location':list(o.location),'scale':list(o.scale),'parent':o.parent.name if o.parent else None})
pathlib.Path(r"D:\Anim\arsip\productions\holder_motor_storyboard_v001\vario_asset_inspection.json").write_text(json.dumps(rows,indent=2))
print('IMPORTED',len(rows))
