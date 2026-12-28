import bpy, sys
from pathlib import Path
s=bpy.context.scene; s.render.resolution_percentage=50
out=Path(bpy.data.filepath).parent/'qa'; out.mkdir(exist_ok=True)
for f in [int(x) for x in sys.argv[sys.argv.index('--')+1:]]:
    s.frame_set(f); s.render.filepath=str(out/('S18_QA_%04d.png'%f)); bpy.ops.render.render(write_still=True)
