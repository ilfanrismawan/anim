"""blender -b --python polish_baseline.py -- <project> : writes reports/polish_baseline.json and renders previews/polish_before/"""
import json
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).parent))
from polish_common import ASSETS, SHOTS, aim, eevee, inspect, make_cam, old_lighting, setp  # noqa: E402

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out = {"blender": bpy.app.version_string, "assets": {}}
(P / "previews/polish_before").mkdir(parents=True, exist_ok=True)
times = []
for aid, info in ASSETS.items():
    bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / f"{aid}.blend"))
    out["assets"][aid] = inspect(aid)
    scene = bpy.context.scene
    eevee(scene)
    old_lighting(scene)
    cam = make_cam(scene)
    root = bpy.data.objects[info["root"]]
    for name, props, pos, tgt, lens in SHOTS[aid]:
        setp(root, **props)
        aim(cam, pos, tgt, lens)
        scene.render.filepath = str(P / "previews/polish_before" / f"{name}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        times.append(round(time.time() - t, 1))
out["render_seconds"] = times
(P / "reports/polish_baseline.json").write_text(json.dumps(out, indent=1))
print("DONE", times)
