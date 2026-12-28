import bpy,json
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='D:/Anim/arsip/productions/wireless_story_v001/wireless_story_v001.blend',load_ui=False,use_scripts=False)
s=bpy.context.scene;out={}
for f,cname in [(148,'iPhone 14 Max'),(1306,'BATTERY | editable components')]:
    s.frame_set(f);rows=[]
    for o in bpy.data.collections[cname].all_objects:
        if o.type not in ['MESH','FONT']:continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box]
        rows.append({'name':o.name,'type':o.type,'min':[min(v[k] for v in bb) for k in range(3)],'max':[max(v[k] for v in bb) for k in range(3)],'center':list(sum(bb,Vector())/8),'materials':[m.name for m in getattr(o.data,'materials',[]) if m]})
    out[cname]=rows
Path('D:/Anim/arsip/productions/wireless_story_v002/focus_asset_bounds.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
