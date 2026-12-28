"""Bandingkan scene beku dengan qa/shots (setelan sama: 30%, 6 sampel). SCENES=<folder> blender -b -P uji_beku.py -- S01 ..."""
import bpy, json, os, sys
import numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[1]; PL = {d["id"]: d for d in json.loads((R/"shot_plan.json").read_text(encoding="utf-8"))["shot"]}; U = R/"qa"/"uji"; U.mkdir(exist_ok=True)
def px(p):
    i = bpy.data.images.load(str(p)); a = np.empty(len(i.pixels), "f"); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], -1)[..., :3]*255
for sid in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=str(Path(os.environ["SCENES"])/f"shot_{sid}.blend")); S = bpy.context.scene; d = PL[sid]; n = d["akhir_frame"]-d["mulai_frame"]+1; aw = (d["mulai_frame"]-1)/60; rv = d["reveal"]
    f = min(n, round((rv-aw+.35)*60)) if rv and rv-aw > .1 else n//2; f = dict(S08=44, S28=64).get(sid, f); S.render.resolution_percentage, S.eevee.taa_render_samples = 30, 6; h = []
    for i, q in ((0, 1), (1, f), (2, n)):
        S.frame_set(q); p = U/f"{sid}_{i}.png"; S.render.filepath = str(p); bpy.ops.render.render(write_still=True); e = np.abs(px(p)-px(R/"qa"/"shots"/f"{sid}_{i}.png")).max(2); h.append(f"rata {e.mean():.2f} >25: {(e>25).mean()*100:.2f}%")
    print("BEDA", sid, " | ".join(h), flush=True)
