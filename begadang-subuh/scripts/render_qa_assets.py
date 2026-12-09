"""QA stills for begadang-subuh assets. Renders 540x960 Eevee stills, stitches with FFmpeg (no PIL).

Usage:
  blender -b --python scripts/render_qa_assets.py -- set      -> qa/set_contact.png
  blender -b --python scripts/render_qa_assets.py -- props    -> qa/props_contact.png
  blender -b --python scripts/render_qa_assets.py -- chars    -> qa/character_lineup.png
  blender -b --python scripts/render_qa_assets.py -- jaket    -> qa/jaket_contact.png (jacket on chair in the room, dark vs lit)
"""
import math
import pathlib
import subprocess
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bs_clay as C  # noqa: E402

R = math.radians
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "set"
TMP = C.QA_DIR / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
for old in TMP.glob(f"{MODE}_*.png"):
    old.unlink()
A = C.ASSETS_DIR


def append_all(blend, skip_world=False):
    with bpy.data.libraries.load(str(blend), link=False) as (src, dst):
        dst.collections = list(src.collections)
        if not skip_world:
            dst.worlds = list(src.worlds)
    for c in dst.collections:
        if c is not None and c.name not in bpy.context.scene.collection.children and not any(
                c.name in p.children for p in bpy.data.collections if p is not c):
            bpy.context.scene.collection.children.link(c)
    if not skip_world and dst.worlds:
        bpy.context.scene.world = dst.worlds[0]


def setup(samples=16):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = samples
    sc.render.fps = 60
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass


def cam(name, loc, target, lens=24):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def lights_preset(preset):
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "preset" in ob:
            on = ob["preset"] == preset or (preset == "night" and ob["preset"] == "night")
            if preset == "ceiling_on":
                on = ob["preset"] in ("ceiling_on",) or ob.name in ("LGT_NightFill",)
            if preset == "morning":
                on = ob["preset"] == "morning" or ob.name == "LGT_NightFill"
            ob.hide_render = not on


def shoot(views):
    files = []
    for i, (nm, loc, tgt, lens, preset) in enumerate(views):
        if preset:
            lights_preset(preset)
        c = cam(f"QA_{nm}", loc, tgt, lens)
        bpy.context.scene.camera = c
        out = TMP / f"{MODE}_{i:02d}_{nm}.png"
        bpy.context.scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        files.append(out)
    return files


def stitch(files, out, cols=3):
    rows = [files[i:i + cols] for i in range(0, len(files), cols)]
    while len(rows[-1]) < cols:
        rows[-1].append(rows[-1][-1])
    args = ["ffmpeg", "-y", "-loglevel", "error"]
    for f in [x for r in rows for x in r]:
        args += ["-i", str(f)]
    fc = []
    n = 0
    rl = []
    for ri, r in enumerate(rows):
        ins = "".join(f"[{n + k}:v]" for k in range(len(r)))
        fc.append(f"{ins}hstack=inputs={len(r)}[r{ri}]")
        rl.append(f"[r{ri}]")
        n += len(r)
    if len(rows) > 1:
        fc.append(f"{''.join(rl)}vstack=inputs={len(rows)}[out]")
    else:
        fc[-1] = fc[-1].replace("[r0]", "[out]")
    args += ["-filter_complex", ";".join(fc), "-map", "[out]", str(C.QA_DIR / out)]
    subprocess.run(args, check=True)
    print("wrote", C.QA_DIR / out)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup()
    if MODE == "set":
        append_all(A / "SET_kamar_gamer.blend")
        views = [
            ("wide_night", (-0.6, -2.3, 1.55), (0.6, 1.2, 0.9), 18, "night"),
            ("bed_pov_chair", (-1.3, 1.2, 1.05), (1.25, 0.95, 1.0), 28, "night"),
            ("desk_corner", (0.3, -0.3, 1.3), (1.3, 1.6, 0.9), 24, "night"),
            ("wide_ceiling", (-0.6, -2.3, 1.55), (0.6, 1.2, 0.9), 18, "ceiling_on"),
            ("clock_bed", (-0.6, -0.2, 1.4), (-1.38, 1.9, 1.5), 24, "night"),
            ("wide_morning", (-0.6, -2.3, 1.55), (0.6, 1.2, 0.9), 18, "morning"),
        ]
        stitch(shoot(views), "set_contact.png")
    elif MODE == "props":
        append_all(A / "props_begadang.blend", skip_world=True)
        bpy.context.scene.world = bpy.data.worlds.new("W")
        bpy.context.scene.world.use_nodes = True
        bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.42, 0.46, 1)
        ld = bpy.data.lights.new("Key", "AREA"); ld.energy = 300; ld.size = 2
        lo = bpy.data.objects.new("Key", ld); bpy.context.scene.collection.objects.link(lo)
        lo.location = (-1.5, -2, 3); lo.rotation_euler = (Vector((0, 0, 0.5)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        views = []
        for ob in bpy.data.objects:
            if ob.name.endswith("_Root") and ob.parent is None:
                p = ob.location
                size = max(0.25, max(ob.get("qa_size", 0.5), 0.2))
                views.append((ob.name, (p.x + size * 1.2, p.y - size * 2.2, p.z + size * 1.2),
                              (p.x, p.y, p.z + ob.get("qa_zc", 0.1)), 50, None))
        stitch(shoot(views), "props_contact.png")
    elif MODE == "chars":
        append_all(A / "characters_begadang.blend", skip_world=True)
        bpy.context.scene.world = bpy.data.worlds.new("W")
        bpy.context.scene.world.use_nodes = True
        bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.42, 0.46, 1)
        for nm, loc, en in (("Key", (-2, -3, 3), 600), ("Rim", (1, 2, 3), 300)):
            ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.size = 2
            lo = bpy.data.objects.new(nm, ld); bpy.context.scene.collection.objects.link(lo)
            lo.location = loc; lo.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        views = [("front", (0, -4.2, 1.2), (0, 0, 0.95), 40, None),
                 ("face_maneh", (-0.45, -1.1, 1.5), (-0.45, 0, 1.45), 50, None),
                 ("face_jule", (0.45, -1.1, 1.5), (0.45, 0, 1.45), 50, None),
                 ("back", (0.6, 2.6, 1.5), (0, 0, 1.0), 40, None),
                 ("jule_34", (1.25, -0.85, 1.55), (0.45, 0, 1.3), 45, None),
                 ("jule_side", (1.7, 0.1, 1.45), (0.45, 0, 1.3), 45, None),
                 ("threequarter", (2.4, -3.0, 1.6), (0, 0, 0.95), 40, None)]
        stitch(shoot(views), "character_lineup.png")
    elif MODE == "jaket":
        append_all(A / "SET_kamar_gamer.blend")
        append_all(A / "props_begadang.blend", skip_world=True)
        jk = bpy.data.objects["JAKET_Root"]
        anc = bpy.data.objects["ANCHOR_ChairBack"]
        bpy.context.view_layer.update()
        jk.location = anc.matrix_world.translation
        views = [("dark_bedpov", (-1.3, 1.2, 1.05), (1.25, 0.95, 1.0), 32, "night"),
                 ("dark_close", (-0.2, 0.3, 1.2), (1.25, 0.98, 1.15), 40, "night"),
                 ("lit_close", (-0.2, 0.3, 1.2), (1.25, 0.98, 1.15), 40, "ceiling_on"),
                 ("lit_side", (0.1, 1.9, 1.25), (1.25, 0.98, 1.0), 40, "ceiling_on"),
                 ("morning_bedpov", (-1.3, 1.2, 1.05), (1.25, 0.95, 1.0), 32, "morning")]
        stitch(shoot(views), "jaket_contact.png")


if __name__ == "__main__":
    main()
