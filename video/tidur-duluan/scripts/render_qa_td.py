"""QA stills for tidur-duluan assets. Contact sheets are stitched with FFmpeg (no PIL).

Usage: blender -b --factory-startup --python-exit-code 1 -P video/tidur-duluan/scripts/render_qa_td.py -- chars|props|set
Cleans qa/tmp/<mode>_*.png first. Outputs in qa/: character_lineup.png, character_faces.png, character_poses.png,
props_contact.png, set_contact.png
"""
import math
import pathlib
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import td_common as T  # noqa: E402

C, BC = T.C, T.BC
R = math.radians
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "chars"
for old in T.TMP_DIR.glob(f"{MODE}_*.png"):
    old.unlink()


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def setup_render(w, h, samples=24):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.eevee.taa_render_samples = samples
    sc.render.fps, sc.render.fps_base = 60, 1.0
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass


def cam(loc, target, lens=50):
    ob = bpy.data.objects.get("QA_Cam")
    if ob is None:
        ob = bpy.data.objects.new("QA_Cam", bpy.data.cameras.new("QA_Cam"))
        bpy.context.scene.collection.objects.link(ob)
    ob.data.lens = lens
    ob.location = loc
    look_at(ob, target)
    bpy.context.scene.camera = ob
    return ob


def studio(center=(0, 0, 0), world=(0.30, 0.32, 0.36), floor=True):
    col = bpy.data.collections.new("QA_Studio")
    bpy.context.scene.collection.children.link(col)
    cx, cy, _ = center
    if floor:
        m = C.make_surface_mat("QA_Floor", (0.55, 0.56, 0.60), 0.8)
        C.plane("QA_Floor", (cx, cy, 0), (30, 30), m, col)
        C.plane("QA_Back", (cx, cy + 4, 5), (30, 10), m, col, rot=(R(90), 0, 0))
    for nm, off, en, size, colr in (("Key", (-3, -4, 5), 900, 3, (1.0, 0.95, 0.88)), ("Fill", (4, -3, 3), 350, 4, (0.85, 0.9, 1.0)),
                                    ("Rim", (0, 3, 4), 500, 3, (1.0, 1.0, 1.0))):
        ld = bpy.data.lights.new(f"QA_{nm}", "AREA")
        ld.energy, ld.size, ld.color = en, size, colr
        lo = bpy.data.objects.new(f"QA_{nm}", ld)
        col.objects.link(lo)
        lo.location = (cx + off[0], cy + off[1], off[2])
        look_at(lo, (cx, cy, 0.8))
    w = bpy.data.worlds.new("QA_World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*world, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    bpy.context.scene.world = w
    return col


def render(name):
    p = T.TMP_DIR / f"{MODE}_{name}.png"
    bpy.context.scene.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    return p


def show_only(prefix_roots, visible):
    """Hide whole characters except `visible` (list of root names), keeping expression/fx visibility rules."""
    for ob in bpy.data.objects:
        P = ob.get("chr")
        if P is None:
            continue
        if P not in visible:
            ob.hide_render = True
        elif "expr" not in ob and "fx" not in ob:
            ob.hide_render = False


# ---------------------------------------------------------------- characters
def qa_chars():
    import build_characters_td as TD
    bpy.ops.wm.open_mainfile(filepath=str(T.ASSETS_DIR / "characters_tidur.blend"))
    studio()
    setup_render(1600, 900)
    cam((0, -6.0, 1.1), (0, 0, 0.85), 50)
    a = render("lineup_front")
    cam((3.8, -4.6, 1.3), (0, 0, 0.85), 50)
    b = render("lineup_34")
    T.ffmpeg(["-i", str(a), "-i", str(b), "-filter_complex", "vstack=inputs=2", str(T.QA_DIR / "character_lineup.png")])

    roots = {P: bpy.data.objects[f"{P}_Root"] for P in TD.CAST}
    for r in roots.values():
        r.location = (0, 0, 0)
    setup_render(560, 700)
    faces = []
    combos = [("MANEH", "neutral", []), ("MANEH", "tidur", []), ("MANEH", "kaget", TD.DOODLES["MANEH"]), ("MANEH", "ketawa", TD.DOODLES["MANEH"]),
              ("ABEL", "neutral", []), ("ABEL", "tidur", ["coret_kumis"]), ("ABEL", "kosong", ["coret_kumis"]), ("ABEL", "tidur", TD.DOODLES["ABEL"]),
              ("ASEP", "neutral", []), ("ASEP", "marah", []), ("ASEP", "tidur", []), ("ASEP", "kaget", TD.DOODLES["ASEP"])]
    for i, (P, ex, dd) in enumerate(combos):
        show_only(None, [P])
        BC.set_expression(P, ex)
        TD.set_doodles(P, dd)
        z = 1.20 * roots[P].scale.z + 0.21
        cam((0.25, -1.05, z + 0.03), (0, 0, z), 70)
        faces.append(render(f"face_{i:02d}_{P}_{ex}"))
        BC.set_expression(P, "neutral")
        TD.set_doodles(P, [])
    T.stack(faces, T.QA_DIR / "character_faces.png", 4)

    poses = []
    pz = [("MANEH", "hug_pillow", "kaget", False), ("ASEP", "hold_marker", "ketawa", False), ("ABEL", "sit_floor", "kosong", False),
          ("ASEP", "satpam", "marah", False), ("MANEH", "run", "kaget", False), ("MANEH", "slump", "tidur", False),
          ("ASEP", "whisper_l", "neutral", False), ("ABEL", "idle", "tidur", True)]
    setup_render(560, 700)
    for i, (P, po, ex, lying) in enumerate(pz):
        show_only(None, [P])
        BC.apply_pose(P, po)
        BC.set_expression(P, ex)
        TD.set_lying(P, lying, 0.0)
        if lying:
            cam((1.6, -1.2, 1.7), (0, 0.6, 0.15), 40)
        else:
            cam((1.5, -3.0, 1.2), (0, 0, 0.75), 45)
        poses.append(render(f"pose_{i:02d}_{P}_{po}"))
        BC.apply_pose(P, "idle")
        BC.set_expression(P, "neutral")
        TD.set_lying(P, False)
    T.stack(poses, T.QA_DIR / "character_poses.png", 4)


# ---------------------------------------------------------------- props
def qa_props():
    import build_props_td as PR
    bpy.ops.wm.open_mainfile(filepath=str(T.ASSETS_DIR / "props_tidur.blend"))
    studio(world=(0.34, 0.35, 0.38))
    setup_render(560, 700)
    files = []
    for name, (target, dist, height, extra) in PR.QA_VIEWS.items():
        for ob in bpy.data.objects:
            if ob.get("prop"):
                ob.hide_render = ob["prop"] not in extra.get("show", [name])
                for ch in ob.children_recursive:
                    ch.hide_render = ob.hide_render if not ch.get("hide_default") else True
        root = bpy.data.objects[extra.get("show", [name])[0]]
        for k, v in extra.get("props", {}).items():
            root[k] = v
        bpy.context.view_layer.update()
        t = root.matrix_world.translation + Vector(target)
        cam((t.x + dist * 0.55, t.y - dist, t.z + height), t, 50)
        files.append(render(f"{len(files):02d}_{name}"))
    T.stack(files, T.QA_DIR / "props_contact.png", 4)


# ---------------------------------------------------------------- set
def qa_set():
    import build_set_td as ST
    bpy.ops.wm.open_mainfile(filepath=str(T.ASSETS_DIR / "SET_tidur.blend"))
    setup_render(540, 960, 32)
    files = []
    for name, (loc, target, lens, preset) in ST.QA_VIEWS.items():
        ST.apply_light_preset(preset)
        cam(loc, target, lens)
        files.append(render(f"{len(files):02d}_{name}"))
    T.stack(files, T.QA_DIR / "set_contact.png", 4)


{"chars": qa_chars, "props": qa_props, "set": qa_set}[MODE]()
