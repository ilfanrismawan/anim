"""QA still aset live-uji-nyali: render 540x960 Eevee, digabung dengan FFmpeg (tanpa PIL).

  blender -b --factory-startup --python scripts/render_qa.py -- set    -> qa/set_contact.png  (POV live + Kunti di ujung/tengah/bahu)
  blender -b --factory-startup --python scripts/render_qa.py -- props  -> qa/props_contact.png
"""
import math
import pathlib
import subprocess
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lu_clay as C  # noqa: E402

R = math.radians
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "set"
TMP = C.QA_DIR / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
for old in TMP.glob(f"{MODE}_*.png"):
    old.unlink()
SERI = pathlib.Path(r"D:\Anim\Assets\characters\CHR_Seri.blend")


def append(blend, names=None, world=False):
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if names is None or c in names]
        if world:
            dst.worlds = list(src.worlds)
    for c in dst.collections:
        if c and not any(c.name in p.children for p in bpy.data.collections if p is not c) \
                and c.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(c)
    if world and dst.worlds:
        bpy.context.scene.world = dst.worlds[0]
    return dst.collections


def cam(name, loc, target, lens=26):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def shoot(camera, tag):
    sc = bpy.context.scene
    sc.camera = camera
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.filepath = str(TMP / f"{MODE}_{tag}.png")
    bpy.ops.render.render(write_still=True)


def stitch(out, cols):
    files = sorted(TMP.glob(f"{MODE}_*.png"))
    while len(files) % cols:
        files.append(files[-1])
    rows = [files[i:i + cols] for i in range(0, len(files), cols)]
    args, filt, k = [], [], 0
    for r in rows:
        for f in r:
            args += ["-i", str(f)]
        filt.append("".join(f"[{k + j}]" for j in range(len(r))) + f"hstack=inputs={len(r)}[r{len(filt)}]")
        k += len(r)
    filt.append("".join(f"[r{i}]" for i in range(len(rows))) + f"vstack=inputs={len(rows)}[o]" if len(rows) > 1 else "[r0]null[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", ";".join(filt), "-map", "[o]", str(out)], check=True)
    print("QA:", out)


C.clear_scene()
sc = bpy.context.scene
sc.eevee.taa_render_samples = 32
if MODE == "set":
    append(C.ASSETS_DIR / "SET_rumah_terbengkalai.blend", world=True)
    kunti = append(SERI, names=["CHR_Kunti_Baddie"])
    root = bpy.data.objects["KUNTI_Root"]
    live = cam("CAM_Live", (0, -1.15, 1.45), (0, 6.0, 1.1), lens=24)
    for tag, anchor in (("a_ujung", "ANCHOR_Kunti_Ujung"), ("b_tengah", "ANCHOR_Kunti_Tengah")):
        root.location = bpy.data.objects[anchor].location
        shoot(live, tag)
    root.location = bpy.data.objects["ANCHOR_Kunti_Bahu"].location
    for nm in ("LGT_SenterHP", "LGT_RingLight"):
        bpy.data.objects[nm].hide_render = False
    shoot(live, "c_bahu_senter")
    root.location = bpy.data.objects["ANCHOR_Kunti_Ujung"].location
    shoot(cam("CAM_Lebar", (2.2, -2.0, 2.4), (-0.6, 1.4, 0.7), lens=18), "d_ruangtamu")
    stitch(C.QA_DIR / "set_contact.png", 4)
else:
    append(C.ASSETS_DIR / "PROP_liveujinyali.blend", world=True)
    sc.render.film_transparent = False
    for tag, loc, tgt, lens in (("a_semua", (0.9, -5.5, 4.2), (0.9, 1.3, 0.2), 20),
                                ("b_wayang_tol", (-0.9, -1.5, 1.0), (-0.75, 0.4, 0.5), 32),
                                ("c_masjid", (-0.64, 1.6, 1.1), (-0.64, 3.04, 0.5), 30),
                                ("d_hp_ring_motor", (1.2, -1.6, 1.0), (1.1, 0.9, 0.4), 30)):
        shoot(cam(f"CAM_{tag}", loc, tgt, lens=lens), tag)
    stitch(C.QA_DIR / "props_contact.png", 4)
