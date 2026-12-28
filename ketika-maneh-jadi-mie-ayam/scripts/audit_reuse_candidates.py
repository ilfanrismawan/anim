"""Read-only inventory of existing room sets before scene integration."""
from pathlib import Path
import bpy

PROJECT=Path(__file__).resolve().parents[1]
ROOT=PROJECT.parent
FILES=[ROOT/"ketindihan"/"assets"/"SET_bedroom.blend",ROOT/"rice-cooker-matang"/"assets"/"kitchen_set.blend"]
for path in FILES:
    print("FILE",path,"exists=",path.is_file())
    if not path.is_file(): continue
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        dst.collections=list(src.collections)
    for coll in dst.collections:
        if not coll: continue
        objs=list(coll.all_objects)
        print(" COLLECTION",coll.name,"objects=",len(objs))
        for obj in objs:
            if obj.type in {"MESH","EMPTY"}:
                print("  OBJECT",obj.name,obj.type,"location=",tuple(round(v,3) for v in obj.location),"dimensions=",tuple(round(v,3) for v in obj.dimensions))
