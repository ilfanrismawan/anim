"""Polish phase: open each original asset, refine materials/details, save as assets/<stem>_v2.blend.

Run:  blender --background --python scripts/polish_assets_v2.py -- <project_dir> [stem ...]

Rules kept:
  * originals are only opened, never saved; output is <stem>_v2.blend
  * collection, root, anchor and control names, ranges and driver mappings stay the same
  * material drivers are re-pointed by socket NAME instead of index (the 5.3 files used inputs[31]/inputs[4],
    which hit the wrong socket in Blender 5.2); target property and gain are unchanged
  * new detail objects are parented under the existing roots/groups; no text, labels, logos or arrows
  * all mechanism parts remain conceptual illustrations; no new factual claims
"""
import math
import re
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_lib import arc_band, box, clamp, cylinder, drive, material, rounded_slab, torus  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT = Path(argv[0]).resolve()
ONLY = set(argv[1:])
ASSETS = PROJECT / "assets"
SOCKET_BY_53_INDEX = {31: "Emission Strength", 4: "Alpha"}
DONE = []


# ------------------------------------------------------------------ shared helpers
def open_src(stem):
    bpy.ops.wm.open_mainfile(filepath=str(ASSETS / f"{stem}.blend"))
    fix_drivers()


def save_v2(stem):
    for m in bpy.data.materials:  # keep the hashed-alpha behaviour of see-through shells
        pass
    out = ASSETS / f"{stem}_v2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out), check_existing=False, compress=True)
    DONE.append(out.name)
    print("SAVED", out)


def fix_drivers():
    n = 0
    for m in bpy.data.materials:
        nt = m.node_tree
        if not nt or not nt.animation_data:
            continue
        for fc in nt.animation_data.drivers:
            mm = re.match(r'(nodes\["[^"]+"\])\.inputs\[(\d+)\]\.default_value$', fc.data_path)
            if mm and int(mm.group(2)) in SOCKET_BY_53_INDEX:
                node = nt.path_resolve(mm.group(1))
                if node.type == "BSDF_PRINCIPLED":
                    fc.data_path = f'{mm.group(1)}.inputs["{SOCKET_BY_53_INDEX[int(mm.group(2))]}"].default_value'
                    n += 1
    return n


def P(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def setin(b, key, value):
    if key in b.inputs and not b.inputs[key].is_linked:
        b.inputs[key].default_value = value


def driven_sockets(mat):
    ad = mat.node_tree.animation_data
    out = set()
    if ad:
        for fc in ad.drivers:
            mm = re.search(r'inputs\["([^"]+)"\]', fc.data_path)
            if mm:
                out.add(mm.group(1))
    return out


def layered(mat, scale, rough_var=0.10, bump=0.15, colour_var=0.08, streak=None, coat=0.0, coat_rough=0.08,
            rough=None, metallic=None, base=None):
    """Light-weight layered look for Eevee: object-space noise drives roughness, a little colour variation and bump.
    streak=(axis_index, ratio) stretches the noise along one axis for brushed metal. Driven sockets are never linked."""
    if not mat or not mat.use_nodes:
        return
    nt, b = mat.node_tree, P(mat)
    locked = driven_sockets(mat)
    if base is not None and "Base Color" not in locked:
        b.inputs["Base Color"].default_value = (*base, 1)
        mat.diffuse_color = (*base, 1)
    if rough is not None:
        setin(b, "Roughness", rough)
    if metallic is not None:
        setin(b, "Metallic", metallic)
    if coat:
        setin(b, "Coat Weight", coat)
        setin(b, "Coat Roughness", coat_rough)
    if any(n.name == "POLISH_Noise" for n in nt.nodes):
        return
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    sc = [scale] * 3
    if streak:
        sc[streak[0]] = scale / streak[1]
        for i in range(3):
            if i != streak[0]:
                sc[i] = scale * streak[1] ** 0.5
    mp.inputs["Scale"].default_value = sc
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.name = "POLISH_Noise"
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    x0 = b.location.x - 700
    tc.location, mp.location, nz.location = (x0 - 400, b.location.y), (x0 - 200, b.location.y), (x0, b.location.y)
    if "Roughness" not in locked and rough_var:
        r0 = b.inputs["Roughness"].default_value
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.3, 0.7
        mr.inputs["To Min"].default_value = max(0.02, r0 - rough_var)
        mr.inputs["To Max"].default_value = min(1.0, r0 + rough_var)
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        mr.location = (x0 + 250, b.location.y - 150)
    if "Base Color" not in locked and colour_var:
        c0 = tuple(b.inputs["Base Color"].default_value)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        mx.inputs[6].default_value = c0
        mr2 = nt.nodes.new("ShaderNodeMapRange")
        mr2.inputs["From Min"].default_value, mr2.inputs["From Max"].default_value = 0.3, 0.7
        mr2.inputs["To Min"].default_value, mr2.inputs["To Max"].default_value = 1.0 - colour_var, 1.0
        cv = nt.nodes.new("ShaderNodeCombineColor")
        nt.links.new(nz.outputs["Fac"], mr2.inputs["Value"])
        for i in range(3):
            nt.links.new(mr2.outputs["Result"], cv.inputs[i])
        nt.links.new(cv.outputs[0], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        mx.location, mr2.location, cv.location = (x0 + 450, b.location.y + 200), (x0 + 250, b.location.y + 200), (x0 + 350, b.location.y + 300)
    if "Normal" not in locked and bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        bp.location = (x0 + 250, b.location.y - 400)


def hatch(mat, scale, colour_a, colour_b):
    """Diagonal hatching for cut faces (wave bands in object space)."""
    nt, b = mat.node_tree, P(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type, wv.bands_direction = "BANDS", "DIAGONAL"
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (*colour_a, 1)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (*colour_b, 1)
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])


def coll_of(obj):
    return obj.users_collection[0]


def M(name):
    return bpy.data.materials[name]


def set_smooth_bevel(obj, width, seg=2):
    if obj.type != "MESH" or any(md.type == "BEVEL" for md in obj.modifiers):
        return
    md = obj.modifiers.new("Bevel", "BEVEL")
    md.width, md.segments, md.limit_method, md.angle_limit = width, seg, "ANGLE", math.radians(40)
    md.harden_normals = True
    for p in obj.data.polygons:
        p.use_smooth = True


# ------------------------------------------------------------------ phone_exterior
def phone_exterior():
    open_src("phone_exterior")
    S = 900.0  # noise frequency per metre at phone scale
    layered(M("PHONE_Mat_Frame"), S, rough_var=0.06, bump=0.05, colour_var=0.05, streak=(2, 30), rough=0.30,
            base=(0.24, 0.38, 0.62))
    layered(M("PHONE_Mat_BackGlass"), S * 0.6, rough_var=0.05, bump=0.02, colour_var=0.03, rough=0.32, coat=1.0, coat_rough=0.04,
            base=(0.36, 0.52, 0.76))
    b = P(M("PHONE_Mat_Screen"))
    setin(b, "Coat Weight", 0.0)
    setin(b, "Roughness", 0.45)
    setin(b, "Specular IOR Level", 0.08)  # readable sheen without a burnt-white sun disc at grazing angles
    layered(M("PHONE_Mat_LensRing"), S, rough_var=0.05, bump=0.0, colour_var=0.0, streak=(0, 25))
    layered(M("PHONE_Mat_Lens"), S, rough_var=0.0, bump=0.0, colour_var=0.0, coat=1.0, coat_rough=0.01)
    layered(M("PHONE_Mat_Dark"), S, rough_var=0.08, bump=0.0, colour_var=0.0)
    save_v2("phone_exterior")


# ------------------------------------------------------------------ car_stylized
def car_stylized():
    open_src("car_stylized")
    root = bpy.data.objects["CAR_Root"]
    c = coll_of(root)
    layered(M("CAR_Mat_Paint"), 6.0, rough_var=0.06, bump=0.02, colour_var=0.04, coat=0.8, coat_rough=0.06, rough=0.35,
            base=(0.88, 0.22, 0.06))
    layered(M("CAR_Mat_Glass"), 4.0, rough_var=0.02, bump=0.0, colour_var=0.0, coat=1.0, coat_rough=0.02)
    layered(M("CAR_Mat_Tire"), 60.0, rough_var=0.06, bump=0.25, colour_var=0.06)
    layered(M("CAR_Mat_Hub"), 30.0, rough_var=0.06, bump=0.0, colour_var=0.0, streak=(0, 20))
    layered(M("CAR_Mat_Trim"), 40.0, rough_var=0.08, bump=0.1, colour_var=0.05)
    m_gap = material("CAR_Mat_PanelGap", (0.025, 0.02, 0.02), rough=0.7)
    m_chrome = material("CAR_Mat_DetailMetal", (0.78, 0.80, 0.83), metallic=0.9, rough=0.25)
    # panel gaps and door handles on both flanks: show the car's length and which way it faces
    for sy, side in ((1, "L"), (-1, "R")):
        y = sy * (1.75 / 2 + 0.003)
        for k, x in enumerate((0.42, -0.78)):
            box(f"CAR_DoorGap_{side}{k + 1}", (0.014, 0.008, 0.27), (x, y, 0.56), c, m_gap, root)
        box(f"CAR_SillGap_{side}", (1.8, 0.008, 0.012), (0.0, y, 0.43), c, m_gap, root)
        for k, x in enumerate((0.25, -0.98)):
            box(f"CAR_DoorHandle_{side}{k + 1}", (0.13, 0.03, 0.03), (x, sy * (1.75 / 2 + 0.012), 0.67), c, m_chrome, root, bevel=0.008)
    # front grille between the headlights (dark recess + three bars)
    box("CAR_Grille", (0.02, 0.60, 0.12), (2.055, 0, 0.60), c, M("CAR_Mat_Trim"), root, bevel=0.01)
    for k, z in enumerate((0.565, 0.60, 0.635)):
        box(f"CAR_GrilleBar_{k + 1}", (0.012, 0.56, 0.012), (2.068, 0, z), c, m_chrome, root)
    for o in list(c.all_objects):
        if o.name.startswith("CAR_Spoke_"):
            set_smooth_bevel(o, 0.012, 2)
    save_v2("car_stylized")


# ------------------------------------------------------------------ road_set
def road_set():
    open_src("road_set")
    layered(M("ROAD_Mat_Asphalt"), 45.0, rough_var=0.10, bump=0.25, colour_var=0.10, base=(0.075, 0.077, 0.085))
    layered(M("ROAD_Mat_Grass"), 3.0, rough_var=0.05, bump=0.15, colour_var=0.10, base=(0.22, 0.46, 0.18))
    layered(M("ROAD_Mat_Line"), 12.0, rough_var=0.10, bump=0.1, colour_var=0.10)
    layered(M("ROAD_Mat_Curb"), 8.0, rough_var=0.10, bump=0.25, colour_var=0.12)
    layered(M("ROAD_Mat_Concrete"), 7.0, rough_var=0.10, bump=0.35, colour_var=0.14)
    layered(M("ROAD_Mat_BarrierRed"), 7.0, rough_var=0.08, bump=0.15, colour_var=0.08)
    layered(M("ROAD_Mat_Leaf"), 2.0, rough_var=0.06, bump=0.1, colour_var=0.18, base=(0.13, 0.40, 0.17))
    layered(M("ROAD_Mat_Trunk"), 10.0, rough_var=0.05, bump=0.3, colour_var=0.15, streak=(2, 8))
    layered(M("ROAD_Mat_Pole"), 10.0, rough_var=0.06, bump=0.0, colour_var=0.05, streak=(2, 20))
    save_v2("road_set")


# ------------------------------------------------------------------ phone_interior_concept
def phone_interior():
    open_src("phone_interior_concept")
    root = bpy.data.objects["PHONEINT_Root"]
    c = coll_of(root)
    S = 900.0
    layered(M("PHONEINT_Mat_Board"), S * 1.5, rough_var=0.12, bump=0.08, colour_var=0.12, base=(0.03, 0.20, 0.17))
    layered(M("PHONEINT_Mat_Battery"), S * 0.5, rough_var=0.08, bump=0.03, colour_var=0.05, streak=(2, 6))
    layered(M("PHONEINT_Mat_Part"), S, rough_var=0.08, bump=0.0, colour_var=0.04, streak=(0, 20))
    layered(M("PHONEINT_Mat_ChipDark"), S, rough_var=0.06, bump=0.0, colour_var=0.04)
    layered(M("PHONEINT_Mat_CameraModule"), S, rough_var=0.05, bump=0.0, colour_var=0.0)
    for sid, tint in (("Processor", (0.55, 0.75, 1.00)), ("Sensor_Accel", (1.00, 0.45, 0.10)), ("Sensor_Gyro", (0.10, 0.85, 1.00)),
                      ("Sensor_Baro", (0.25, 1.00, 0.40)), ("Sensor_Gps", (1.00, 0.90, 0.15)), ("Sensor_Mic", (1.00, 0.30, 0.85))):
        # a faint tint of each marker colour so the parts are identifiable while their glow control is 0
        layered(M(f"PHONEINT_Mat_{sid}"), S, rough_var=0.05, bump=0.0, colour_var=0.0,
                base=tuple(0.10 + 0.14 * t for t in tint))
    # flat flex ribbons (conceptual) tying the camera modules and battery to the board, plus board screws
    m_flex = material("PHONEINT_Mat_Flex", (0.75, 0.42, 0.10), metallic=0.3, rough=0.4)
    layered(m_flex, S * 2, rough_var=0.08, bump=0.03, colour_var=0.06, streak=(0, 6))
    m_screw = material("PHONEINT_Mat_Screw", (0.70, 0.72, 0.76), metallic=0.9, rough=0.3)
    box("PHONEINT_FlexCamera", (0.0150, 0.0002, 0.0035), (-0.0055, -0.0010, 0.0530), c, m_flex, root)
    box("PHONEINT_FlexBattery", (0.0085, 0.0002, 0.0045), (-0.0090, -0.0017, -0.0300), c, m_flex, root)
    box("PHONEINT_FlexBottom", (0.0040, 0.0002, 0.0250), (-0.0190, -0.0010, -0.0425), c, m_flex, root)
    for k, (x, z) in enumerate(((-0.0295, 0.0640), (-0.0145, 0.0640), (-0.0295, -0.0270), (-0.0145, -0.0270))):
        cylinder(f"PHONEINT_Screw_{k + 1}", 0.0009, 0.0006, (x, -0.0003, z), c, m_screw, root, axis="Y", segments=16, bevel=0.0002)
    save_v2("phone_interior_concept")


# ------------------------------------------------------------------ sensor packages (shared)
def package_polish(prefix, pad_scale=1.6):
    root = bpy.data.objects[f"{prefix}_Root"]
    layered(M(f"{prefix}_Mat_Base"), 6.0, rough_var=0.10, bump=0.12, colour_var=0.10)
    layered(M(f"{prefix}_Mat_Wall"), 6.0, rough_var=0.10, bump=0.10, colour_var=0.08)
    gold = M(f"{prefix}_Mat_BondGold")
    # gold reads as gold only if it is not a perfect mirror of a dark room: lower metallic, warmer base, slight sheen
    layered(gold, 20.0, rough_var=0.08, bump=0.05, colour_var=0.06, rough=0.32, metallic=0.75, base=(1.0, 0.70, 0.22))
    setin(P(gold), "Emission Color", (1.0, 0.62, 0.18, 1))
    setin(P(gold), "Emission Strength", 0.15)
    for o in bpy.data.objects:
        if o.name.startswith(f"{prefix}_BondPad_"):
            o.scale = (pad_scale, pad_scale, 2.0)
        elif o.name.startswith(f"{prefix}_BondWire_"):
            o.scale = (1.0, 1.8, 1.8)
    return root


def accel():
    open_src("sensor_accel_concept")
    package_polish("ACCEL")
    # moving parts warm gold, fixed parts cool steel: the mass's travel reads against the fixed comb
    layered(M("ACCEL_Mat_Mass"), 8.0, rough_var=0.08, bump=0.05, colour_var=0.05, streak=(0, 10), metallic=0.7, base=(1.0, 0.66, 0.16))
    layered(M("ACCEL_Mat_FixedComb"), 8.0, rough_var=0.08, bump=0.05, colour_var=0.05, streak=(1, 10), metallic=0.6,
            base=(0.42, 0.50, 0.62), rough=0.38)
    layered(M("ACCEL_Mat_Post"), 8.0, rough_var=0.08, bump=0.05, colour_var=0.05, base=(0.32, 0.38, 0.50))
    layered(M("ACCEL_Mat_Spring"), 8.0, rough_var=0.06, bump=0.0, colour_var=0.0, metallic=0.6, base=(0.86, 0.88, 0.92))
    save_v2("sensor_accel_concept")


def gyro():
    open_src("sensor_gyro_concept")
    package_polish("GYRO")
    layered(M("GYRO_Mat_Ring"), 8.0, rough_var=0.06, bump=0.03, colour_var=0.04, metallic=0.6)
    layered(M("GYRO_Mat_Spoke"), 8.0, rough_var=0.06, bump=0.0, colour_var=0.0, metallic=0.55, base=(0.88, 0.90, 0.94))
    layered(M("GYRO_Mat_Pad"), 8.0, rough_var=0.08, bump=0.05, colour_var=0.05, metallic=0.6, base=(0.42, 0.50, 0.62), rough=0.38)
    save_v2("sensor_gyro_concept")


def baro():
    open_src("sensor_baro_concept")
    package_polish("BARO")
    layered(M("BARO_Mat_Rim"), 8.0, rough_var=0.06, bump=0.0, colour_var=0.0, streak=(2, 10))
    layered(M("BARO_Mat_Cavity"), 8.0, rough_var=0.08, bump=0.1, colour_var=0.1)
    layered(M("BARO_Mat_Strain"), 12.0, rough_var=0.08, bump=0.03, colour_var=0.05, metallic=0.75, rough=0.32, base=(1.0, 0.62, 0.20))
    # depth colouring: the membrane's own height (object space, after the shape key) picks its colour, so a dip reads
    # as a darker blue-green well and a bulge as a lighter dome even from straight above. Drawing aid only.
    for name, light in (("BARO_Mat_Membrane", True), ("BARO_Mat_MembraneBand", False)):
        mat = M(name)
        nt, b = mat.node_tree, P(mat)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.32, 0.32
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
        el = ramp.color_ramp.elements
        k = 1.0 if light else 0.42
        el[0].position, el[0].color = 0.0, (0.0, 0.06 * k, 0.30 * k, 1)
        el[1].position, el[1].color = 1.0, (0.95 * k, 1.0 * k, 0.40 * k, 1)
        mid = el.new(0.5)
        mid.color = (0.12 * k, 0.62 * k, 0.28 * k, 1)
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
        setin(b, "Metallic", 0.15)
        setin(b, "Roughness", 0.22)
        setin(b, "Coat Weight", 0.2)
    mem = bpy.data.objects["BARO_Membrane"]
    for p in mem.data.polygons:
        p.use_smooth = True
    save_v2("sensor_baro_concept")


# ------------------------------------------------------------------ car_interior_dash
def dash():
    open_src("car_interior_dash")
    root = bpy.data.objects["DASH_Root"]
    c = coll_of(root)
    layered(M("DASH_Mat_Dash"), 250.0, rough_var=0.08, bump=0.10, colour_var=0.03)   # grained plastic
    layered(M("DASH_Mat_Soft"), 150.0, rough_var=0.10, bump=0.12, colour_var=0.04)   # soft-touch / leather
    layered(M("DASH_Mat_Paint"), 6.0, rough_var=0.05, bump=0.0, colour_var=0.03, coat=0.8, coat_rough=0.06)
    layered(M("DASH_Mat_Metal"), 40.0, rough_var=0.06, bump=0.0, colour_var=0.0, streak=(1, 25))
    m_gap = material("DASH_Mat_PanelGap", (0.015, 0.015, 0.018), rough=0.8)
    m_ring = material("DASH_Mat_DialRing", (0.70, 0.72, 0.76), metallic=0.9, rough=0.25)
    m_needle = material("DASH_Mat_Needle", (1.0, 0.35, 0.08), rough=0.4, emission=(1.0, 0.35, 0.08), strength=1.5)
    m_screen = material("DASH_Mat_CentreScreen", (0.01, 0.012, 0.016), rough=0.08)
    setin(P(m_screen), "Coat Weight", 1.0)
    m_slat = material("DASH_Mat_VentSlat", (0.05, 0.05, 0.06), rough=0.5)
    m_hazard = material("DASH_Mat_HazardIcon", (0.9, 0.12, 0.08), rough=0.4, emission=(1.0, 0.10, 0.05), strength=0.6)
    # two instrument dials on the gauge strip (rings + needles, no numerals)
    for k, y in enumerate((-0.46, -0.30)):
        ring = torus(f"DASH_DialRing_{k + 1}", 0.026, 0.0035, (-0.001, y, 0.040), c, m_ring, root, seg_major=48, seg_minor=8)
        ring.rotation_euler = (0, math.radians(90), 0)
        th = math.radians(35 if k == 0 else -50)
        n = box(f"DASH_DialNeedle_{k + 1}", (0.002, 0.0035, 0.020), (-0.003, y - 0.010 * math.sin(th), 0.040 + 0.010 * math.cos(th)), c, m_needle, root)
        n.rotation_euler = (th, 0, 0)
        cylinder(f"DASH_DialHub_{k + 1}", 0.004, 0.003, (-0.004, y, 0.040), c, m_ring, root, axis="X", segments=16)
    # vent slats
    for v in range(3):
        vent = bpy.data.objects[f"DASH_Vent_{v + 1}"]
        for k, dz in enumerate((-0.015, 0.0, 0.015)):
            box(f"DASH_VentSlat_{v + 1}_{k + 1}", (0.006, 0.13, 0.005), (vent.location.x - 0.012, vent.location.y, vent.location.z + dz), c, m_slat, root)
    # centre screen on the console face, dark glass, blank
    box("DASH_CentreScreen", (0.004, 0.20, 0.08), (-0.052, 0.0, -0.215), c, m_screen, root, bevel=0.002)
    box("DASH_CentreScreenBezel", (0.003, 0.212, 0.092), (-0.0505, 0.0, -0.215), c, M("DASH_Mat_Dash"), root, bevel=0.002)
    # hazard button: a small warning-triangle icon (no text) above the screen
    box("DASH_HazardButton", (0.008, 0.030, 0.016), (-0.054, 0.0, -0.160), c, M("DASH_Mat_Soft"), root, bevel=0.003)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((0, -0.0065, -0.0045), (0, 0.0065, -0.0045), (0, 0.0, 0.006))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("DASH_HazardIcon")
    bm.to_mesh(me)
    bm.free()
    tri = bpy.data.objects.new("DASH_HazardIcon", me)
    me.materials.append(m_hazard)
    c.objects.link(tri)
    tri.parent, tri.location = root, (-0.0585, 0.0, -0.160)
    # panel seams across the dash face and a glovebox outline on the passenger side
    box("DASH_SeamUpper", (0.006, 1.30, 0.005), (-0.031, 0.0, -0.125), c, m_gap, root)
    for name, size, loc in (("Top", (0.006, 0.40, 0.005), (-0.031, 0.48, -0.150)), ("Bottom", (0.006, 0.40, 0.005), (-0.031, 0.48, -0.290)),
                            ("Left", (0.006, 0.005, 0.14), (-0.031, 0.28, -0.220)), ("Right", (0.006, 0.005, 0.14), (-0.031, 0.68, -0.220))):
        box(f"DASH_Glovebox{name}", size, loc, c, m_gap, root)
    save_v2("car_interior_dash")


# ------------------------------------------------------------------ car_cutaway
def cutaway():
    open_src("car_cutaway")
    root = bpy.data.objects["CUT_Root"]
    c = coll_of(root)
    layered(M("CUT_Mat_Paint"), 6.0, rough_var=0.05, bump=0.02, colour_var=0.04, coat=0.8, coat_rough=0.06, rough=0.35, base=(0.88, 0.22, 0.06))
    layered(M("CUT_Mat_Seat"), 120.0, rough_var=0.10, bump=0.12, colour_var=0.04)
    layered(M("CUT_Mat_Interior"), 200.0, rough_var=0.08, bump=0.10, colour_var=0.03)
    layered(M("CUT_Mat_Tire"), 60.0, rough_var=0.06, bump=0.25, colour_var=0.06)
    b = P(M("CUT_Mat_Glass"))
    setin(b, "Coat Weight", 1.0)
    setin(b, "Coat Roughness", 0.02)
    # section caps: hatched plates exactly on the cut plane (y=0) of the floor pan, roof and side wall, so the slice
    # reads as a cut and not as painted bodywork
    m_cap = material("CUT_Mat_SectionCap", (0.98, 0.80, 0.62), rough=0.6)
    hatch(m_cap, 6.0, (0.98, 0.82, 0.64), (0.82, 0.45, 0.28))
    # done by material index on the existing y=0 faces: no new geometry, bounding box and the y-range test unchanged
    for name in ("CUT_FloorPan", "CUT_Roof", "CUT_EngineBay", "CUT_Trunk"):
        ob = bpy.data.objects[name]
        ob.data.materials.append(m_cap)
        idx = len(ob.data.materials) - 1
        for p in ob.data.polygons:
            if p.normal.y < -0.99 and abs(p.center.y + ob.location.y) < 1e-4:
                p.material_index = idx
    save_v2("car_cutaway")


# ------------------------------------------------------------------ phone_ui_screens
def ui():
    open_src("phone_ui_screens")
    g = bpy.data.objects["PHONEUI_CallGroup"]
    c = coll_of(g)
    Y0, T = -0.0046, 0.0002
    white = M("PHONEUI_Mat_White")
    # handset rebuilt as a receiver: a thick C-shaped handle with two flat ear/mouth pads pointing to its open side,
    # tilted 45 degrees with the open side up-right (the familiar handset pictogram), instead of an arch with two feet
    icon = bpy.data.objects.new("PHONEUI_HandsetIcon", None)
    icon.empty_display_size = 0.01
    c.objects.link(icon)
    icon.parent = g
    icon.location = (0.0, Y0 - 0.0003, 0.024)
    icon.rotation_euler = (0, math.radians(-45), 0)
    old = [bpy.data.objects[n] for n in ("PHONEUI_Handset", "PHONEUI_HandsetEnd_1", "PHONEUI_HandsetEnd_2")]
    tmp_handle = arc_band("PHONEUI_TmpHandle", 0.0086, 0.0150, 128, 232, T, (0, 0, 0), c, white)
    rc = 0.0118
    tmp_pads = []
    for k, ang in enumerate((128, 232)):
        a = math.radians(ang)
        ex, ez = rc * math.cos(a), rc * math.sin(a)
        tmp_pads.append(rounded_slab(f"PHONEUI_TmpPad_{k + 1}", 0.0115, 0.0068, T, 0.0030,
                                     (ex + 0.0036, 0, ez + (0.0012 if ez > 0 else -0.0012)), c, white))
    for src, dst in zip([tmp_handle] + tmp_pads, old):
        me_old = dst.data
        dst.data = src.data
        dst.data.name = dst.name
        bpy.data.meshes.remove(me_old)
        dst.parent = icon
        dst.location = src.location
        dst.rotation_euler = (0, 0, 0)
        dst.scale = (1, 1, 1)
        bpy.data.objects.remove(src)
    save_v2("phone_ui_screens")


# ------------------------------------------------------------------ fx_schematics
def fx():
    open_src("fx_schematics")
    root = bpy.data.objects["FXGPS_Root"]
    c = coll_of(root)
    m_stop = M("FXGPS_Mat_Stop")
    last = bpy.data.objects["FXGPS_Dot_14"]
    x = last.location.x
    # the stop dot sits under the stopped car; add a ground halo wider than the car and a floating pin above the roof,
    # both revealed by the same rule as the last dot (progress 13/14 -> 1)
    halo = torus("FXGPS_StopHalo", 2.55, 0.07, (x, 0, 0.05), c, m_stop, root, seg_major=96, seg_minor=8)
    post = cylinder("FXGPS_StopPinPost", 0.035, 1.2, (x, 0, 2.2), c, m_stop, root, segments=12)
    head = cylinder("FXGPS_StopPinHead", 0.42, 0.10, (x, 0, 2.85), c, m_stop, root, segments=40, bevel=0.03)
    for ob in (halo, post, head):
        for axis in range(3):
            clamp(drive(ob, "scale", root, "progress", axis, offset=-13.0, gain=14.0), 0.0, 1.0)
    save_v2("fx_schematics")


# ------------------------------------------------------------------ mini_cars
def mini_cars():
    open_src("mini_cars")
    layered(M("MINI_Mat_Chip"), 6.0, rough_var=0.10, bump=0.12, colour_var=0.10)
    layered(M("MINI_Mat_Lane"), 10.0, rough_var=0.08, bump=0.05, colour_var=0.08)
    save_v2("mini_cars")


JOBS = {"phone_exterior": phone_exterior, "car_stylized": car_stylized, "road_set": road_set, "phone_interior_concept": phone_interior,
        "sensor_accel_concept": accel, "sensor_gyro_concept": gyro, "sensor_baro_concept": baro, "car_interior_dash": dash,
        "car_cutaway": cutaway, "phone_ui_screens": ui, "fx_schematics": fx, "mini_cars": mini_cars}
for stem, fn in JOBS.items():
    if not ONLY or stem in ONLY:
        fn()
print("POLISH_DONE", DONE)
