"""Shared by the polish scripts: render the standard polish_after set with the shared lighting rig."""
import time
from pathlib import Path

import bpy

from polish_common import ASSETS, SHOTS, aim, eevee, make_cam, setp

RIG_SCALE = {"duo_exterior": 0.22, "fold_layers_concept": 3.2, "hinge_concept": 2.6}
POSES = (0.0, 0.5, 1.0)


def apply_rig(scene, project, scale):
    path = str(project / "assets" / "preview_lighting.blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
        dst.worlds = ["PREVIEW_World_Dark"]
    root = None
    for o in dst.objects:
        scene.collection.objects.link(o)
        if o.name.startswith("LIGHT_RigRoot"):
            root = o
    root.scale = (scale, scale, scale)
    for o in dst.objects:
        if o.type == "LIGHT":
            o.data.energy = o["energy_ref"] * scale ** 2
    scene.world = dst.worlds[0]


def render_set(project, aid, outdir, extra_shots=(), progress=None):
    info = ASSETS[aid]
    scene = bpy.context.scene
    eevee(scene)
    try:
        scene.view_settings.view_transform = "Standard"
    except Exception:
        pass
    apply_rig(scene, project, RIG_SCALE[aid])
    cam = make_cam(scene)
    root = bpy.data.objects[info["root"]]
    outdir.mkdir(parents=True, exist_ok=True)
    times, files = [], []

    def go(name, props, pos, tgt, lens):
        setp(root, **props)
        aim(cam, pos, tgt, lens)
        scene.render.filepath = str(outdir / f"{name}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        times.append(round(time.time() - t, 1))
        files.append(f"{name}.png")

    for name, props, pos, tgt, lens in SHOTS[aid]:  # same cameras, same control values as polish_before
        go(name, props, pos, tgt, lens)
    for name, props, pos, tgt, lens in SHOTS[aid]:  # every camera at control positions 0, 0.5, 1
        for f in POSES:
            p = dict(props)
            p["fold"] = f
            go(f"{name}__fold{int(f * 100):03d}", p, pos, tgt, lens)
    for name, props, pos, tgt, lens in extra_shots:  # improved framing, extra to the same-camera set
        go(name, props, pos, tgt, lens)
    setp(root, **{k: v["default"] for k, v in {}.items()})
    return times, files
