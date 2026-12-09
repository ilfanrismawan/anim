"""QA stills for foto-bertiga assets (adapted from kuping-ngiung/scripts/render_qa_contact.py).

Usage: blender -b --python scripts/render_qa_assets.py -- chars|set|props
- cleans qa/tmp/<mode>_*.png first, renders at 50% res / 16 Eevee samples, stitches with FFmpeg (no PIL)
Outputs: qa/character_lineup.png, qa/character_expressions.png, qa/set_contact.png, qa/props_contact.png
"""
import math
import pathlib
import subprocess
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fb_clay as C  # noqa: E402
import build_characters as BC  # noqa: E402

R = math.radians
MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "chars"
TMP = C.QA_DIR / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
for old in TMP.glob(f"{MODE}_*.png"):
    old.unlink()


def look_at(obj, target):
    from mathutils import Vector
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def setup_render(w, h, samples=16):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = samples
    sc.render.fps = 60
    sc.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        sc.view_settings.look = "None"


def add_cam(name, loc, target, lens=50):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = loc
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam


def studio(world_col=(0.30, 0.32, 0.36)):
    col = bpy.data.collections.new("QA_Studio")
    bpy.context.scene.collection.children.link(col)
    m = C.make_surface_mat("QA_Floor", (0.55, 0.56, 0.6), 0.8)
    C.plane("QA_Floor", (0, 0, 0), (30, 30), m, col)
    C.plane("QA_Back", (0, 4, 5), (30, 10), m, col, rot=(R(90), 0, 0))
    for nm, loc, en, size, colr in (("Key", (-3, -4, 5), 900, 3, (1.0, 0.95, 0.88)),
                                    ("Fill", (4, -3, 3), 350, 4, (0.85, 0.9, 1.0)),
                                    ("Rim", (0, 3, 4), 500, 3, (1.0, 1.0, 1.0))):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = en
        ld.size = size
        ld.color = colr
        lo = bpy.data.objects.new(f"QA_{nm}", ld)
        col.objects.link(lo)
        lo.location = loc
        look_at(lo, (0, 0, 1))
    w = bpy.data.worlds.new("QA_World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*world_col, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    bpy.context.scene.world = w


def render(name):
    p = TMP / f"{MODE}_{name}.png"
    bpy.context.scene.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
    print("rendered", p)
    return p


def ffmpeg(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def stack(files, out, cols):
    rows = [files[i:i + cols] for i in range(0, len(files), cols)]
    inputs, filt, labels = [], [], []
    idx = 0
    for r, row in enumerate(rows):
        lab = []
        for f in row:
            inputs += ["-i", str(f)]
            lab.append(f"[{idx}:v]")
            idx += 1
        while len(lab) < cols:  # pad with first image of row darkened
            inputs += ["-i", str(row[0])]
            filt.append(f"[{idx}:v]drawbox=c=black:t=fill[pad{idx}]")
            lab.append(f"[pad{idx}]")
            idx += 1
        if cols > 1:
            filt.append("".join(lab) + f"hstack=inputs={cols}[r{r}]")
        else:
            filt.append(f"{lab[0]}null[r{r}]")
        labels.append(f"[r{r}]")
    if len(rows) > 1:
        filt.append("".join(labels) + f"vstack=inputs={len(rows)}[out]")
    else:
        filt.append(f"{labels[0]}null[out]")
    ffmpeg([*inputs, "-filter_complex", ";".join(filt), "-map", "[out]", str(out)])
    print("contact sheet", out)


# ---------------------------------------------------------------- modes
def qa_chars():
    bpy.ops.wm.open_mainfile(filepath=str(C.ASSETS_DIR / "characters_library.blend"))
    studio()
    setup_render(1600, 900)
    cam = add_cam("QA_Cam", (0, -5.6, 1.15), (0, 0, 0.88), 50)
    lineup = render("lineup_front")
    cam.location = (3.6, -4.4, 1.3)
    look_at(cam, (0, 0, 0.88))
    lineup_34 = render("lineup_34")
    ffmpeg(["-i", str(lineup), "-i", str(lineup_34), "-filter_complex", "vstack=inputs=2", str(C.QA_DIR / "character_lineup.png")])

    # expression + pose sheet: one close-up per (character, expr, pose)
    setup_render(600, 760)
    roots = {P: bpy.data.objects[f"{P}_Root"] for P in BC.LIBRARY_CAST}
    for P, r in roots.items():
        r.location.x = 0
        r["_hide"] = True
    combos = [("MANEH", "kaget", "shock"), ("MANEH", "neutral", "push_left"), ("JULE", "jule_pout", "jule_finger_up"),
              ("JULE", "cemberut", "jule_protest"), ("TEMAN", "ketawa", "laugh"), ("TEMAN", "kaget", "shock"),
              ("INDUNG", "marah", "scold"), ("INDUNG", "ketawa", "laugh")]
    files = []
    for i, (P, ex, po) in enumerate(combos):
        for Q in roots:
            vis = Q == P
            for ob in bpy.data.objects:
                if ob.get("chr") == Q and "expr" not in ob and "fx" not in ob:
                    ob.hide_render = not vis
        BC.set_expression(P, ex)
        BC.set_fx(P, "sweat", ex == "kaget" and P == "MANEH")
        if po in BC.PRESETS:
            BC.apply_preset(P, po)
        else:
            BC.apply_pose(P, po)
        for Q in roots:
            if Q != P:
                for ob in bpy.data.objects:
                    if ob.get("chr") == Q:
                        ob.hide_render = True
        cam.location = (0.9, -2.9, 1.3)
        look_at(cam, (0, 0, 1.0))
        files.append(render(f"expr_{i}_{P}_{ex}_{po}"))
        BC.set_expression(P, "neutral")
        BC.set_fx(P, "sweat", False)
        BC.set_fx(P, "finger_up", False)
        BC.apply_pose(P, "idle")
    stack(files, C.QA_DIR / "character_expressions.png", 4)
    # face close-ups
    files = []
    for P in BC.LIBRARY_CAST:
        exprs = roots[P]["expressions"].split(",")
        for ex in exprs + ["neutral"] * ((-len(exprs)) % 4):
            for Q in roots:
                for ob in bpy.data.objects:
                    if ob.get("chr") == Q and "expr" not in ob and "fx" not in ob:
                        ob.hide_render = Q != P
            BC.set_expression(P, ex)
            for Q in roots:
                if Q != P:
                    for ob in bpy.data.objects:
                        if ob.get("chr") == Q:
                            ob.hide_render = True
            sc = roots[P].scale[0]
            cam.location = (0.25, -1.25, 1.50 * sc)
            look_at(cam, (0, 0, 1.43 * sc))
            setup_render(400, 400)
            files.append(render(f"face_{P}_{ex}"))
        BC.set_expression(P, "neutral")
    stack(files, C.QA_DIR / "character_faces.png", 4)


def qa_set():
    bpy.ops.wm.open_mainfile(filepath=str(C.ASSETS_DIR / "set_foto.blend"))
    setup_render(540, 960, 16)
    sc = bpy.context.scene
    # drop the cast on the photo spot to check scale against the window / door
    with bpy.data.libraries.load(str(C.ASSETS_DIR / "characters_library.blend"), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c in ("CHR_maneh", "CHR_jule", "CHR_teman", "CHR_indung")]
    for c in dst.collections:
        sc.collection.children.link(c)
    xs = {"JULE": -0.62, "MANEH": 0.0, "TEMAN": 0.62}
    for P, x in xs.items():
        bpy.data.objects[f"{P}_Root"].location = (x, 1.25, 0)
    ib = bpy.data.objects["INDUNG_Root"]
    ib.location = (2.45, 0.6, 0)
    ib.rotation_euler = (0, 0, math.radians(-90))
    peek = bpy.data.objects["SET_FOTO_WindowPeek"].location.copy()
    files = []
    views = [("front", "CAM_SET_PhotoFront"), ("wide", "CAM_SET_Wide"), ("door", "CAM_SET_Door")]
    for variant in ("day", "dim"):
        bpy.ops.object.select_all(action="DESELECT")
        exec_variant = bpy.data.texts.get("set_lighting.py")
        ns = {}
        exec(exec_variant.as_string(), ns)
        ns["set_lighting"](variant)
        for nm, cam in views:
            sc.camera = bpy.data.objects[cam]
            files.append(render(f"{variant}_{nm}"))
    # peek check: indung outside the window, guling-less line-up with a gap in the middle, dim light
    ib.location = peek
    ib.rotation_euler = (0, 0, 0)
    bpy.data.objects["MANEH_Root"].location.x = -1.6
    cam = bpy.data.objects["CAM_SET_PhotoFront"]
    cam.location = (0.05, -0.2, 1.45)
    cam.data.lens = 50
    look_at(cam, (0.05, 2.3, 1.5))
    sc.camera = cam
    for variant in ("day", "dim"):
        ns = {}
        exec(bpy.data.texts["set_lighting.py"].as_string(), ns)
        ns["set_lighting"](variant)
        files.append(render(f"peek_{variant}"))
    stack(files, C.QA_DIR / "set_contact.png", 4)


def qa_props():
    bpy.ops.wm.open_mainfile(filepath=str(C.ASSETS_DIR / "props_foto.blend"))
    studio((0.35, 0.36, 0.40))
    setup_render(600, 600, 16)
    sc = bpy.context.scene
    files = []
    from mathutils import Vector
    shots = [  # name, collections shown, root object, camera offset from root, look-at offset, lens, variant
        ("phone_cam", ["PROP_Phone"], "PROP_Phone_Root", (0.0, -0.55, 0.0), (0, 0, 0), 50, None),
        ("phone_gallery", ["PROP_Phone"], "PROP_Phone_Root", (0.22, -0.5, 0.05), (0, 0, 0), 50, "gallery"),
        ("cat", ["PROP_Cat"], "PROP_Cat_Root", (0.55, -1.0, 0.45), (0, 0, 0.18), 50, None),
        ("guling", ["PROP_Guling"], "PROP_Guling_Root", (0.45, -2.0, 0.9), (0, 0, 0.55), 50, None),
        ("guling_face", ["PROP_Guling"], "PROP_Guling_Root", (0.25, -0.9, 0.9), (0, 0, 0.70), 50, None),
        ("guling_peci", ["PROP_Guling"], "PROP_Guling_Root", (0.3, -1.1, 1.15), (0, 0, 0.85), 50, "peci"),
        ("flash", ["FX_Flash"], "FX_Flash_Root", (0, -3.0, 0), (0, 0, 0), 50, None),
        ("diagram", ["OVL_Diagram3"], "OVL_Diagram3_Root", (0, -2.6, 0), (0, 0, 0), 50, None),
        ("oldphoto_print", ["PROP_OldPhoto"], "PROP_OldPhoto_Root", (0.1, -0.8, 0.05), (0, 0, 0), 50, None),
        ("oldphoto_diorama", ["PROP_OldPhotoDiorama"], "KAKEK_Root", (0.6, -4.6, 1.3), (0, 0.3, 0.9), 40, None),
        ("pisang", ["PROP_Pisang"], "PROP_Pisang_Root", (0.1, -0.5, 0.15), (0, 0, 0.02), 50, None),
        ("map", ["PROP_MapAsia"], "PROP_MapAsia_Root", (0.0, -3.4, 3.2), (0, 0.15, 0), 40, None),
        ("kakek_close", ["PROP_OldPhotoDiorama"], "KAKEK_Root", (0.2, -1.6, 1.25), (0, 0, 1.15), 50, "kakek_smile"),
    ]
    cam = add_cam("QA_Cam", (0, -3, 1), (0, 0, 1), 50)
    allcols = [c for c in bpy.data.collections if c.name.startswith(("PROP_", "FX_", "OVL_"))]
    for name, show, rootn, off, tgt, lens, variant in shots:
        for c in allcols:
            c.hide_render = c.name not in show
        ns = {}
        exec(bpy.data.texts["props_api.py"].as_string(), ns)
        ns["reset"]()
        BC.set_expression("KAKEK", "neutral")
        if variant == "gallery":
            ns["phone_mode"]("gallery")
        if variant == "peci":
            ns["guling_peci"](True)
        if variant == "kakek_smile":
            BC.set_expression("KAKEK", "ketawa")
        base = bpy.data.objects[rootn].matrix_world.translation.copy()
        bpy.data.objects["QA_Floor"].hide_render = name.startswith(("oldphoto_diorama", "kakek"))
        cam.location = base + Vector(off)
        cam.data.lens = lens
        look_at(cam, base + Vector(tgt))
        files.append(render(name))
        if name == "flash":
            ns["set_flash"](0.0)
            files.append(render("flash_off"))
    stack(files, C.QA_DIR / "props_contact.png", 4)


{"chars": qa_chars, "set": qa_set, "props": qa_props}[MODE]()
