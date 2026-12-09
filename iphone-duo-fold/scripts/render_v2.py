"""blender -b --python render_v2.py -- <project> <asset_id> [outdir] : render polish_after for one v2 asset (never saves the blend)"""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent))
from polish_render import render_set  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
P = Path(args[0]).resolve()
aid = args[1]
out = Path(args[2]).resolve() if len(args) > 2 else P / "previews" / "polish_after"
bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / f"{aid}_v2.blend"))
extra = []
try:
    from polish_extra import EXTRA
    extra = EXTRA.get(aid, [])
except ImportError:
    pass
times, files = render_set(P, aid, out, extra)
print("RENDERED", aid, len(files), "max s", max(times))
