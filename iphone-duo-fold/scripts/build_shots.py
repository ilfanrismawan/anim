"""Per-shot scene builder + renderer for iphone-duo-fold (VO-timed, 9:16, Eevee).

Run (Blender):  blender -b --python scripts/build_shots.py -- <project> <mode> [SHOT_ID ...]
  mode = plan     : only write shot_plan.json (timed from postproduction/vo_word_timings.json)   [also runs without frames]
         stills   : one still per shot at mid-time -> previews/shots_contact/
         preview  : low-res motion preview per shot (540x960, 12 samples) -> previews/motion/SHOT_XX.mp4 (QA only, NOT for CapCut)
         final    : full-res frames (1080x1920, 32 samples) -> renders/shots/SHOT_XX/ and one MP4 per shot -> postproduction/capcut_handoff/

Rules kept: each shot is its OWN scene built from only the asset it needs (no mixing of the phone-scale asset with the macro hinge or
layer sets); assets are opened read-only and the shot scene is saved separately to scenes/shots/SHOT_XX.blend; controls stay within
manifest ranges; nothing is stitched - every shot is encoded on its own; no text/labels/arrows in frame.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
from polish_render import RIG_SCALE, apply_rig  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
P = Path(ARGS[0]).resolve()
MODE = ARGS[1]
ONLY = set(ARGS[2:])
FPS = 60  # user request: Eevee at 60 fps
LEAD = 0.12  # cut this many seconds before the first word of the next line

# camera keys: (t 0..1, camera position, look-at target); lens: mm or ("ortho", scale)
F_HAND = Vector((0.0126, 0.0116, 0.0158))  # centre of the phone lying on the palm in scenes/duo_hand_integration.blend
H = lambda *v: tuple(F_HAND + Vector(v))
SHOTS = [
    dict(id="SHOT_01", lines=[0], src="hand", plan=1, ctrl={"fold": [(0.0, 1.0), (0.2, 1.0), (0.85, 0.45), (1.0, 0.45)]}, hold_right_half=True, desk="hand",
         cam=[(0, H(0.06, -0.42, 0.16), H(0, 0, 0.02)), (1, H(0.04, -0.30, 0.11), H(0, 0, 0.025))], lens=50),
    dict(id="SHOT_02", lines=[1], src="duo_exterior", plan=2, ctrl={"fold": [(0, 0.0)]}, desk="auto",
         cam=[(0, (0.0, -0.05, 0.09), (0, -0.03, 0)), (1, (0.0, 0.03, 0.09), (0, 0.05, 0))], lens=65),
    dict(id="SHOT_03", lines=[2], src="duo_exterior", plan=3, ctrl={"fold": [(0, 0.5)]}, desk="auto", hold_right_half=True,
         orbit=((0.02, 0, 0.03), 0.28, 0.12, -50, 20), lens=45),
    dict(id="SHOT_04", lines=[3, 4], src="duo_exterior", plan=4, ctrl={"fold": [(0, 0.5)]}, desk="auto", hold_right_half=True,
         cam=[(0, (0.02, -0.40, 0.035), (0.02, 0, 0.03)), (1, (0.02, -0.33, 0.035), (0.02, 0, 0.03))], lens=60),
    dict(id="SHOT_05", lines=[5], src="duo_exterior", plan=None, ctrl={"fold": [(0, 0.5)]}, desk="auto", hold_right_half=True,
         cam=[(0, (0.14, -0.20, 0.06), (0, 0, 0.0)), (0.35, (0.14, -0.20, 0.06), (0, 0, 0.0)), (1, (0.14, -0.20, 0.06), (0.0, 0, 0.04))], lens=55),
    dict(id="SHOT_06", lines=[6], src="hinge_concept", plan=5, ctrl={"fold": [(0, 0.0)]},
         cam=[(0, (0.0, -0.01, 6.0), (0, 0, 0)), (1, (0.0, -0.01, 4.2), (0, 0, 0))], lens=35),
    dict(id="SHOT_07", lines=[7], src="hinge_concept", plan=6, ctrl={"fold": [(0, 0.0)]},
         cam=[(0, (0.0, -6.0, 0.7), (0, 0, 0.0))], lens=("ortho", 2.9),
         hide=["HINGE_CoverCap_S", "HINGE_CoverCap_N", "HINGE_Gear_", "HINGE_Tooth_"], exposure=-0.7),  # flat-on plates clip white otherwise
    dict(id="SHOT_08", lines=[8], src="hinge_concept", plan=7, ctrl={"fold": [(0, 0.0), (0.1, 0.0), (0.9, 1.0), (1, 1.0)]},
         cam=[(0, (0.35, -2.4, 0.75), (0, -1.33, 0.05)), (1, (0.35, -2.5, 1.0), (0, -1.33, 0.3))], lens=50),
    dict(id="SHOT_09", lines=[9], src="hinge_concept", plan=8, ctrl={"fold": [(0, 0.7), (0.8, 1.0), (1, 1.0)], "magnet_glow": [(0, 0.0), (0.8, 1.5), (1, 1.5)]},
         cam=[(0, (0.3, -3.6, 1.7), (0, -0.5, 1.0)), (1, (0.25, -3.0, 1.6), (0, -0.5, 1.0))], lens=50),
    dict(id="SHOT_10", lines=[10], src="duo_exterior", plan=9, ctrl={"fold": [(0, 1.0)]}, desk="auto", hold_right_half=True,
         cam=[(0, (-0.06, -0.08, 0.025), (-0.004, -0.04, 0.005)), (1, (-0.06, -0.02, 0.025), (-0.004, 0.02, 0.005))], lens=90),
    dict(id="SHOT_11", lines=[11], src="duo_exterior", plan=10, ctrl={"fold": [(0, 0.0)]}, desk="auto",
         hide_after=["ENV08_NotebookPages", "ENV08_NotebookCover"],
         cam=[(0, (0.23, -0.03, 0.010), (0.16, 0, 0.004)), (1, (0.178, -0.008, 0.006), (0.16, 0, 0.004))], lens=100),  # edge centred in frame
    dict(id="SHOT_12", lines=[12], src="fold_layers_concept", plan=11, ctrl={"fold": [(0, 0.0)]},
         cam=[(0, (0.6, -2.2, -0.25), (0.6, 0, -0.1)), (1, (0.6, -2.2, 0.05), (0.6, 0, 0.0))], lens=55),
    dict(id="SHOT_13", lines=[13], src="fold_layers_concept", plan=12, ctrl={"fold": [(0, 0.0)]},
         cam=[(0, (1.4, -1.8, 0.9), (0.6, 0, -0.12)), (1, (1.4, -1.8, 0.9), (0.6, 0, 0.08))], lens=45),
    dict(id="SHOT_14", lines=[14], src="fold_layers_concept", plan=13, ctrl={"fold": [(0, 0.0)], "panel_glow": [(0, 1.0)]},
         cam=[(0, (1.0, -5.0, 0.0), (1.0, 0, 0.0))], lens=("ortho", 0.6)),
    dict(id="SHOT_15", lines=[15], src="fold_layers_concept", plan=14, ctrl={"fold": [(0, 0.0)], "adhesive_glow": [(0, 0.6), (0.7, 2.0), (1, 2.0)]},
         cam=[(0, (1.2, -1.3, 0.02), (1.2, 0, -0.03))], lens=85),
    dict(id="SHOT_16", lines=[16], src="fold_layers_concept", plan=15, ctrl={"fold": [(0, 0.0), (0.1, 0.0), (0.9, 1.0), (1, 1.0)]},
         cam=[(0, (0.0, -6.0, 0.6), (0, 0, 0.6))], lens=("ortho", 4.2)),
    dict(id="SHOT_17", lines=[17], src="fold_layers_concept", plan=16, ctrl={"fold": [(0, 1.0)]},
         cam=[(0, (1.5, -2.1, 1.6), (0.45, 0, 1.1)), (1, (1.7, -1.9, 2.0), (0.45, 0, 1.5))], lens=60),
    dict(id="SHOT_18", lines=[18], src="fold_layers_concept", plan=17, ctrl={"fold": [(0, 1.0), (0.15, 1.0), (0.9, 0.0), (1, 0.0)]},
         cam=[(0, (2.4, -2.0, 2.4), (0.6, 0, 0.6))], lens=45),
    dict(id="SHOT_19", lines=[19], src="fold_layers_concept", plan=18, ctrl={"fold": [(0, 0.0), (0.1, 0.0), (0.9, 1.0), (1, 1.0)]},
         cam=[(0, (1.2, 1.9, 0.8), (0, 0, 0.5)), (1, (1.6, 2.6, 1.0), (0, 0, 0.5))], lens=55),
    dict(id="SHOT_20", lines=[20], src="duo_exterior", plan=19, ctrl={"fold": [(0, 0.0), (0.1, 0.0), (0.9, 1.0), (1, 1.0)]}, desk="auto", hold_right_half=True,
         cam=[(0, (0.20, -0.24, 0.13), (0.03, 0, 0.03))], lens=50),
    dict(id="SHOT_21", lines=[21, 22], src="hand", plan=20, ctrl={"fold": [(0, 1.0)]}, desk="hand",
         cam=[(0, H(0.05, -0.30, 0.10), H(0, 0, 0.01)), (1, H(0.08, -0.48, 0.16), H(0, 0, 0.01))], lens=40),
]
ROOT = {"duo_exterior": "DUO_Root", "hinge_concept": "HINGE_Root", "fold_layers_concept": "FOLD_Root", "hand": "DUO_Root"}
RANGE = {"fold": (0, 1), "inner_glow": (0, 10), "outer_glow": (0, 10), "magnet_glow": (0, 10), "adhesive_glow": (0, 10), "panel_glow": (0, 10)}


# ------------------------------------------------------------------ timing from the recorded VO
def timing():
    words = json.loads((P / "postproduction" / "vo_word_timings.json").read_text(encoding="utf-8"))
    W = words["words"] if isinstance(words, dict) else words
    dur = float(json.loads((P / "postproduction" / "vo_words_asr.json").read_text(encoding="utf-8"))["duration"])
    line_start = {}
    for w in W:
        li = w["line"]
        line_start[li] = min(line_start.get(li, 1e9), w["start"])
    starts = []
    for i, s in enumerate(SHOTS):
        starts.append(0.0 if i == 0 else max(0.0, line_start[s["lines"][0]] - LEAD))
    out, prev = [], 1
    for i, s in enumerate(SHOTS):
        t1 = starts[i + 1] if i + 1 < len(SHOTS) else dur
        n = max(1, round(t1 * FPS) - round(starts[i] * FPS))
        out.append((s, prev, prev + n - 1, starts[i], t1))
        prev += n
    return out, dur


# ------------------------------------------------------------------ scene building
def open_source(src):
    path = P / "scenes" / "duo_hand_integration.blend" if src == "hand" else P / "assets" / f"{src}_v2.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type == "CAMERA":
            bpy.data.objects.remove(o)
    if src != "hand":
        apply_rig(scene, P, RIG_SCALE[src])
    return scene


ENV_FILE = P.parent / "Assets" / "08_cinematic_environment.blend"  # user's environment; appended, never modified
ENV_SCALE = 0.07   # env units -> metres (mug ~8 cm across)
ENV_DESK_TOP = -0.26  # desk top height in env units
GAP, T = 0.0015, 0.0048  # DUO pivot offset / half thickness (from build_duo_assets.py)


def add_desk(scene, top_z):
    """Append the oak desk set (desk, wall, notebook, mug) + its 4 lights + world from 08_cinematic_environment.blend."""
    with bpy.data.libraries.load(str(ENV_FILE), link=False) as (src, dst):
        dst.collections = ["ENV_EverydayDesk", "LIGHT_Everyday"]
        dst.worlds = ["WORLD08_Everyday"]
    mount = bpy.data.objects.new("ENVDESK_Mount", None)
    scene.collection.objects.link(mount)
    mount.scale = (ENV_SCALE,) * 3
    mount.location = (0, 0, top_z - ENV_SCALE * ENV_DESK_TOP)
    names = set()
    for c in dst.collections:
        scene.collection.children.link(c)
        names |= {o.name for o in c.all_objects}
    for c in dst.collections:
        for o in c.all_objects:
            if o.parent is not None and o.parent.name not in names:  # re-parent from CINEMATIC_MasterRoot to our mount
                pi = o.parent.matrix_world @ o.matrix_parent_inverse
                o.parent = mount
                o.matrix_parent_inverse = pi
            if o.type == "LIGHT":  # its energy driver reads a control object that is not appended: bake power * scale^2
                if o.data.animation_data:
                    for fc in list(o.data.animation_data.drivers):
                        o.data.driver_remove(fc.data_path, fc.array_index)
                o.data.energy = float(o.get("power", o.data.energy)) * ENV_SCALE ** 2
    scene.world = dst.worlds[0]
    return mount


def all_fcurves(ob):
    act = ob.animation_data.action
    curves = list(getattr(act, "fcurves", []) or [])
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                curves += list(bag.fcurves)
    return curves


def lowest_z(prefix, n):
    scene = bpy.context.scene
    lo = 1e9
    for f in list(range(1, n + 1, max(1, n // 12))) + [n]:
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.startswith(prefix) and not o.hide_render:
                e = o.evaluated_get(dg)
                lo = min(lo, min((e.matrix_world @ v.co).z for v in e.to_mesh().vertices))
                e.to_mesh_clear()
    scene.frame_set(1)
    return lo


def hold_right_half(root, f_file, n):
    """Keep DUO_Half_R exactly where it sits in the source file while the phone folds: the phone turns about the right pivot
    (like a laptop lid) instead of both halves turning symmetrically. Root transform is keyed per frame from the fold curve."""
    fc = next(c for c in all_fcurves(root) if c.data_path == '["fold"]')
    piv = lambda f: Matrix.Translation((GAP, 0, T / 2)) @ Matrix.Rotation(math.radians(-90.0 * f), 4, "Y")
    w_ref = root.matrix_world.copy() @ piv(f_file)
    root.rotation_mode = "XYZ"
    for fr in range(1, n + 1):
        root.matrix_world = w_ref @ piv(fc.evaluate(fr)).inverted()
        root.keyframe_insert("location", frame=fr)
        root.keyframe_insert("rotation_euler", frame=fr)


def grip_hand():
    """Pose the user's hand as a grip around the phone's fixed right half (DUO_Half_R, file position):
    palm under the back, thumb up along the right long edge, fingers up against the far short edge.
    Nothing may reach over the screen: the upper half sweeps through that space while it opens."""
    rig, mount, skin = (bpy.data.objects[n] for n in ("HAND_Rig", "HAND_Mount", "HAND_Skin"))
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
    mount.location.y -= 0.0134  # far edge of the phone sits just in front of the finger knuckles
    bpy.context.view_layer.update()
    zb, y1 = 0.0091, 0.0706  # underside of the back glass / far edge of DUO_Half_R (scenes/duo_hand_integration.blend)
    dg = bpy.context.evaluated_depsgraph_get()
    e = skin.evaluated_get(dg)
    m = e.to_mesh()
    thumb = {g.index for g in skin.vertex_groups if g.name.startswith("THUMB")}
    pts = [e.matrix_world @ v.co for v in m.vertices if not any(g.group in thumb and g.weight > 0.2 for g in v.groups)]
    e.to_mesh_clear()
    top = max(p.z for p in pts if -0.02 < p.x < 0.05 and -0.04 < p.y < y1 - 0.004)
    mount.location.z += zb - 0.0004 - top  # back of the phone rests on the palm
    bpy.context.view_layer.update()
    W = rig.matrix_world
    Wi = W.inverted()

    def aim(name, pt):
        pb = rig.pose.bones[name]
        bpy.context.view_layer.update()
        head, tail = W @ pb.head, W @ pb.tail
        q = (tail - head).rotation_difference(Vector(pt) - head)
        loc, _, scl = (W @ pb.matrix).decompose()
        rot = q.to_matrix().to_4x4() @ (W @ pb.matrix).to_3x3().normalized().to_4x4()
        pb.matrix = Wi @ (Matrix.Translation(loc) @ rot @ Matrix.Diagonal(scl.to_4d()))
        bpy.context.view_layer.update()

    yw = y1 + 0.0095  # finger axis plane just behind the far edge
    for f in ("INDEX", "MIDDLE", "RING", "LITTLE"):
        b, mi, t = (rig.pose.bones[f"{f}_{s}"] for s in ("Base", "Middle", "Tip"))
        h = W @ b.head
        lb, lm, lt = ((W @ x.tail - W @ x.head).length for x in (b, mi, t))
        p1 = h + Vector((0, lb, 0))
        aim(f"{f}_Base", p1)
        dy = yw - p1.y
        p2 = p1 + Vector((0, dy, math.sqrt(max(lm * lm - dy * dy, 1e-8))))
        aim(f"{f}_Middle", p2)
        aim(f"{f}_Tip", p2 + Vector((0, 0, lt)))
    for name, pt in (("THUMB_Base", (0.047, 0.0, -0.007)), ("THUMB_Middle", (0.064, 0.008, 0.004)), ("THUMB_Tip", (0.068, 0.022, 0.016))):
        aim(name, pt)


def key_ctrl(root, prop, keys, n):
    lo, hi = RANGE[prop]
    for t, v in keys:
        assert lo <= v <= hi, (prop, v)
        root[prop] = float(v)
        root.keyframe_insert(f'["{prop}"]', frame=1 + round(t * (n - 1)))


def ease(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    act = ad.action
    curves = list(getattr(act, "fcurves", []) or [])
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                curves += list(bag.fcurves)
    for fc in curves:
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.easing = "AUTO"
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"


def build(shot, n):
    scene = open_source(shot["src"])
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, n
    root = bpy.data.objects[ROOT[shot["src"]]]
    if shot["src"] == "hand":
        grip_hand()
    f_file = float(root.get("fold", 0.0))
    bpy.context.view_layer.update()
    for prop, keys in shot["ctrl"].items():
        key_ctrl(root, prop, keys, n)
    ease(root)
    if shot.get("hold_right_half"):
        hold_right_half(root, f_file, n)
    if shot.get("desk") is not None:
        top = {"auto": lambda: lowest_z("DUO_", n) - 0.0002, "hand": lambda: lowest_z("HAND_", n) + 0.0004}.get(
            shot["desk"], lambda: shot["desk"])()
        for nm in ("LIGHT_Key", "LIGHT_Fill", "LIGHT_Rim", "LIGHT_RigRoot"):  # desk set brings its own lights
            if nm in bpy.data.objects:
                bpy.data.objects.remove(bpy.data.objects[nm])
        add_desk(scene, top)
    for nm in shot.get("hide_after", []):  # shot-scoped: props that would block this camera
        bpy.data.objects[nm].hide_render = True
    for pref in shot.get("hide", []):
        for o in bpy.data.objects:
            if o.name == pref or (pref.endswith("_") and o.name.startswith(pref)):
                o.hide_render = True
    cam = bpy.data.objects.new(f"CAM_{shot['id']}", bpy.data.cameras.new(f"CAM_{shot['id']}"))
    tgt = bpy.data.objects.new(f"CAMTGT_{shot['id']}", None)
    scene.collection.objects.link(cam)
    scene.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    lens = shot["lens"]
    if isinstance(lens, tuple):
        cam.data.type, cam.data.ortho_scale = "ORTHO", lens[1]
    else:
        cam.data.lens = lens
    small = shot["src"] in ("duo_exterior", "hand")
    cam.data.clip_start, cam.data.clip_end = (0.002, 20) if small else (0.05, 200)
    if "orbit" in shot:
        centre, r, h, a0, a1 = shot["orbit"]
        keys = []
        for i in range(9):
            t = i / 8
            a = math.radians(a0 + (a1 - a0) * t)
            keys.append((t, (centre[0] + r * math.sin(a), centre[1] - r * math.cos(a), h), centre))
    else:
        keys = shot["cam"]
    for t, pos, look in keys:
        f = 1 + round(t * (n - 1))
        cam.location, tgt.location = pos, look
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
    if "orbit" not in shot:
        ease(cam)
        ease(tgt)
    scene.camera = cam
    scene["shot_exposure"] = shot.get("exposure", 0.0)
    return scene


def render_cfg(scene, quality):
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            continue
    assert "EEVEE" in scene.render.engine
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = scene.get("shot_exposure", 0.0)
    full = quality == "final"
    scene.render.resolution_x, scene.render.resolution_y = (1080, 1920) if full else (540, 960)
    scene.render.resolution_percentage = 100
    scene.eevee.taa_render_samples = 32 if full else 12
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_stamp = False


def encode(frames_dir, out_mp4, crf, fps=FPS):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(frames_dir / "frame_%04d.png"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf), "-preset", "medium", "-movflags", "+faststart", str(out_mp4)]
    subprocess.run(cmd, check=True)


# ------------------------------------------------------------------ main
timed, DUR = timing()
if MODE == "plan":
    print("PLAN", len(timed), "shots", DUR, "s")
else:
    for shot, f0, f1, t0, t1 in timed:
        if ONLY and shot["id"] not in ONLY:
            continue
        n = f1 - f0 + 1
        scene = build(shot, n)
        (P / "scenes" / "shots").mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(P / "scenes" / "shots" / f"{shot['id']}.blend"), check_existing=False)
        if MODE == "stills":
            render_cfg(scene, "preview")
            scene.frame_set(1 + n // 2)
            out = P / "previews" / "shots_contact"
            out.mkdir(parents=True, exist_ok=True)
            scene.render.filepath = str(out / f"{shot['id']}.png")
            bpy.ops.render.render(write_still=True)
        elif MODE in ("preview", "final"):
            render_cfg(scene, MODE)
            frames = P / ("renders/preview_frames" if MODE == "preview" else "renders/shots") / shot["id"]
            frames.mkdir(parents=True, exist_ok=True)
            scene.render.filepath = str(frames / "frame_")
            scene.render.use_overwrite = MODE == "preview"
            if MODE == "preview":
                for old in frames.glob("*.png"):
                    old.unlink()
                scene.frame_step = 2
            bpy.ops.render.render(animation=True)
            if MODE == "preview":
                seq = frames / "seq"
                seq.mkdir(exist_ok=True)
                for old in seq.glob("*.png"):
                    old.unlink()
                for i, f in enumerate(sorted(frames.glob("frame_*.png")), 1):
                    f.replace(seq / f"frame_{i:04d}.png")
                encode(seq, P / "previews" / "motion" / f"{shot['id']}.mp4", 26, fps=FPS // 2)
            else:
                encode(frames, P / "postproduction" / "capcut_handoff" / f"{shot['id']}.mp4", 16)
        print("SHOT_DONE", shot["id"], f0, f1, round(t0, 2), round(t1, 2))
