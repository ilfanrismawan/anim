import bpy, math, pathlib

PROJ = pathlib.Path(r"D:\Anim\video\anneliese-michel")
SHOTS_DIR = PROJ / "shots"
LIB_PATH = PROJ / "assets" / "characters_library.blend"

def append_char(col_name, loc, rot=(0, 0, 0), scale=(1.0, 1.0, 1.0)):
    with bpy.data.libraries.load(str(LIB_PATH), link=False) as (data_from, data_to):
        if col_name in data_from.collections:
            data_to.collections = [col_name]
    col = bpy.data.collections.get(col_name)
    if not col:
        return None
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    root = next((o for o in col.objects if o.name.endswith("_Root")), None)
    if root:
        root.location = loc
        root.rotation_euler = rot
        root.scale = scale
    return root

def remove_prefix(prefixes):
    for obj in list(bpy.data.objects):
        if any(obj.name.startswith(p) for p in prefixes):
            bpy.data.objects.remove(obj, do_unlink=True)

PLACEMENTS = {
    "S04": [("Char_Anneliese", (-0.05, 0.58, -0.22), (0, 0, 0), (0.94, 0.94, 0.94))],
    "S05": [("Char_Anneliese", (0.0, 1.38, 0.0), (0, 0, math.radians(180)), (0.94, 0.94, 0.94))],
    "S06": [("Char_Anneliese", (0.28, 1.42, 0.0), (0, 0, math.radians(165)), (0.94, 0.94, 0.94))],
    "S08": [("Char_Anneliese", (0.04, 0.22, -0.02), (math.radians(22), 0, math.radians(15)), (0.58, 0.58, 0.50))],
    "S10": [("Char_Pastor",    (0.0, 0.68, -0.10), (0, 0, 0), (1.0, 1.0, 1.0))],
    "S15": [
        ("Char_Pastor",    (-0.42, 1.68, 0.05), (0, 0, math.radians(-12)), (1.0, 1.0, 1.0)),
        ("Char_Anneliese", (0.0,   1.62, 0.02), (0, 0, 0),                 (0.92, 0.92, 0.92)),
        ("Char_Ayah",      (0.42,  1.68, 0.05), (0, 0, math.radians(12)),  (1.02, 1.02, 1.02)),
    ],
    "S17": [("Char_Anneliese", (0.0, 0.95, 0.64), (math.radians(-90), 0, math.radians(180)), (0.92, 0.92, 0.92))],
    "S18": [("Char_Hakim",     (0.0, 0.66, -0.18), (0, 0, 0), (1.02, 1.02, 1.02))],
    "S19": [("Char_Dokter",    (0.0, 0.66, -0.15), (0, 0, 0), (1.0, 1.0, 1.0))],
    "S21": [
        ("Char_Hakim",  (-0.32, 1.15, -0.10), (0, 0, math.radians(-10)), (1.0, 1.0, 1.0)),
        ("Char_Pastor", (0.34,  1.15, -0.10), (0, 0, math.radians(10)),  (1.0, 1.0, 1.0)),
    ],
    "S23": [
        ("Char_Hakim",  (-0.18, 0.68, -0.18), (0, 0, math.radians(-6)),  (1.02, 1.02, 1.02)),
        ("Char_Dokter", (0.36,  0.82, -0.14), (0, 0, math.radians(14)),  (1.0, 1.0, 1.0)),
    ],
}

for sid, chars in PLACEMENTS.items():
    blend_path = SHOTS_DIR / f"shot_{sid}.blend"
    if not blend_path.exists():
        continue
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    if sid == "S08":
        remove_prefix(["UnderSil_"])
    elif sid == "S15":
        remove_prefix(["Restrainer_"])
    for cname, loc, rot, sc in chars:
        append_char(cname, loc, rot, sc)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print(f"[INJECTED] shot_{sid}.blend -> {[c[0] for c in chars]}")
