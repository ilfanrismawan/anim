"""Build orbital_station_generic.blend (meters). Generic modular station, NOT a precise ISS model.
Axes: +X = direction of travel (velocity), -Z = nadir (toward Earth), truss along Y."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import am_common as C
from am_common import deg

C.reset()
col = C.collection("STATION_generic")
root = C.empty("STATION_Root", col, kind="CUBE", size=2)
C.prop(root, "solar_wing_angle", 0.0, "Solar wing rotation about truss (deg)", -180, 180)
C.prop(root, "window_glow", 1.0, "Interior light glow through windows", 0.0, 5.0)
root["disclaimer"] = "Generic modular station; not a reconstruction of ISS"

# ---- materials ---------------------------------------------------------------
def mli_white():
    m = C.principled("MAT_Station_ModuleWhite", (0.80, 0.80, 0.77), rough=0.55)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, -300))
    nz = C.node(nt, "ShaderNodeTexNoise", loc=(-700, -300), Scale=1.4, Detail=4.0)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    vor = C.node(nt, "ShaderNodeTexVoronoi", loc=(-700, -550), Scale=2.2)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    add = C.node(nt, "ShaderNodeMath", loc=(-500, -400)); add.operation = "ADD"
    nt.links.new(nz.outputs["Fac"], add.inputs[0]); nt.links.new(vor.outputs["Distance"], add.inputs[1])
    bump = C.node(nt, "ShaderNodeBump", loc=(-300, -400), Strength=0.12, Distance=0.05)
    nt.links.new(add.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m

M_WHITE = mli_white()
M_METAL = C.principled("MAT_Station_Metal", (0.56, 0.57, 0.6), rough=0.35, metal=1.0)
M_DARK = C.principled("MAT_Station_DarkMetal", (0.08, 0.085, 0.09), rough=0.45, metal=0.8)
M_GOLD = C.principled("MAT_Station_GoldFoil", (0.95, 0.66, 0.26), rough=0.28, metal=1.0)
M_RAD = C.principled("MAT_Station_Radiator", (0.88, 0.88, 0.86), rough=0.4)
M_GLASS = C.principled("MAT_Station_WindowGlass", (0.015, 0.02, 0.03), rough=0.04, coat=1.0,
                       emit=(1.0, 0.78, 0.5), emit_strength=0.6)
C.drive(M_GLASS.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value",
        None, root, "window_glow", "var*0.6")

M_SOLAR = C.principled("MAT_Station_SolarCells", (0.02, 0.04, 0.12), rough=0.22, metal=0.35)
nt = M_SOLAR.node_tree; b = nt.nodes["Principled BSDF"]
tc = C.node(nt, "ShaderNodeTexCoord", loc=(-900, 200))
br = C.node(nt, "ShaderNodeTexBrick", "SolarGrid", (-600, 200), Scale=1.0,
            Color1=(0.035, 0.075, 0.24, 1), Color2=(0.045, 0.095, 0.29, 1), Mortar=(0.22, 0.22, 0.24, 1))
br.offset = 0.0; br.squash = 1.0
br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Brick Width"].default_value = 1.1
br.inputs["Row Height"].default_value = 0.55
nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
mr = C.node(nt, "ShaderNodeMapRange", loc=(-350, -50))
mr.inputs["To Min"].default_value = 0.6; mr.inputs["To Max"].default_value = 0.45
nt.links.new(br.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Metallic"])

# ---- pressurized modules (axis along X) ------------------------------------
def module(name, x, r, length, ribs=True, mat=M_WHITE):
    o = C.prim("cyl", name, col, vertices=64, radius=r, depth=length, location=(x, 0, 0),
               rotation=(0, deg(90), 0))
    C.assign(o, mat); C.bevel(o, 0.06, 3)
    C.keep_parent(o, root)
    if ribs:
        n = max(2, int(length // 1.8))
        for i in range(n + 1):
            xx = x - length / 2 + 0.15 + i * (length - 0.3) / n
            t = C.prim("torus", f"{name}_Rib{i}", col, major_radius=r + 0.02, minor_radius=0.035,
                       major_segments=64, minor_segments=8, location=(xx, 0, 0), rotation=(0, deg(90), 0))
            C.assign(t, M_METAL); C.keep_parent(t, root)
    return o

module("STATION_Module_Lab", 0.0, 2.1, 8.5)
module("STATION_Module_NodeFwd", 6.6, 2.25, 4.6)
module("STATION_Module_Hab", -8.1, 2.1, 7.6)
module("STATION_Module_NodeAft", -13.4, 2.25, 3.4)
dome = C.prim("sphere", "STATION_AftDome", col, segments=48, ring_count=24, radius=2.25, location=(-15.1, 0, 0))
dome.scale = (0.32, 1, 1); C.assign(dome, M_WHITE); C.keep_parent(dome, root)
ad = C.prim("cone", "STATION_FwdAdapter", col, vertices=48, radius1=1.6, radius2=0.95, depth=2.0,
            location=(9.9, 0, 0), rotation=(0, deg(90), 0))
C.assign(ad, M_GOLD); C.keep_parent(ad, root)
ring = C.prim("torus", "STATION_DockingRing", col, major_radius=0.95, minor_radius=0.12,
              location=(10.95, 0, 0), rotation=(0, deg(90), 0))
C.assign(ring, M_METAL); C.keep_parent(ring, root)
# side module on NodeFwd (port side, +Y) for a less linear silhouette
side = C.prim("cyl", "STATION_Module_Side", col, vertices=64, radius=1.9, depth=6.0, location=(6.6, 5.0, 0),
              rotation=(deg(90), 0, 0))
C.assign(side, M_WHITE); C.bevel(side, 0.06, 3); C.keep_parent(side, root)
sdome = C.prim("sphere", "STATION_SideDome", col, segments=48, ring_count=24, radius=1.9, location=(6.6, 8.0, 0))
sdome.scale = (1, 0.3, 1); C.assign(sdome, M_WHITE); C.keep_parent(sdome, root)

# cupola (nadir window bay) under NodeFwd
cup = C.prim("cyl", "STATION_Cupola", col, smooth=False, vertices=8, radius=1.15, depth=0.9, location=(6.6, 0, -2.45))
C.assign(cup, M_WHITE); C.keep_parent(cup, root)
cupt = C.prim("cone", "STATION_CupolaWindows", col, smooth=False, vertices=8, radius1=1.15, radius2=0.6, depth=0.45,
              location=(6.6, 0, -3.12), rotation=(deg(180), 0, 0))
cupt.data.materials.append(M_DARK); cupt.data.materials.append(M_GLASS)
for p in cupt.data.polygons:
    p.material_index = 1
cupf = C.prim("cyl", "STATION_CupolaFrame", col, smooth=False, vertices=8, radius=1.18, depth=0.08, location=(6.6, 0, -2.9))
C.assign(cupf, M_METAL); C.keep_parent(cupt, root); C.keep_parent(cupf, root)

# portholes on lab and hab (facing -Y, camera-friendly side)
for i, (x, z) in enumerate([(-2.0, 0.5), (0.0, 0.5), (2.0, 0.5), (-9.5, 0.5), (-6.7, 0.5)]):
    w = C.prim("cyl", f"STATION_Porthole{i}", col, vertices=32, radius=0.22, depth=0.12, location=(x, -2.1, z),
               rotation=(deg(90), 0, 0))
    C.assign(w, M_GLASS); C.keep_parent(w, root)
    f = C.prim("torus", f"STATION_PortholeFrame{i}", col, major_radius=0.24, minor_radius=0.035, location=(x, -2.13, z),
               rotation=(deg(90), 0, 0))
    C.assign(f, M_METAL); C.keep_parent(f, root)

# ---- truss ---------------------------------------------------------------------
TZ = 3.3
tr = C.prim("cube", "STATION_Truss", col, size=1.0, location=(0, 0, TZ))
tr.scale = (1.2, 50.0, 1.2); C.apply_scale(tr)
C.subdivide_long_edges(tr, "y", 41)
wf = tr.modifiers.new("Lattice", "WIREFRAME"); wf.thickness = 0.1; wf.use_even_offset = True
C.assign(tr, M_METAL); C.keep_parent(tr, root)
core = C.prim("cube", "STATION_TrussCore", col, size=1.0, location=(0, 0, TZ))
core.scale = (0.55, 49.6, 0.55); C.apply_scale(core); C.assign(core, M_METAL); C.keep_parent(core, root)
py = C.prim("cyl", "STATION_TrussPylon", col, vertices=24, radius=0.45, depth=1.4, location=(0, 0, 2.5))
C.assign(py, M_METAL); C.keep_parent(py, root)

# ---- solar wings (pivot about truss axis Y, driven by solar_wing_angle) -----
for i, y in enumerate([-23.0, -19.2, 19.2, 23.0]):
    piv = C.empty(f"STATION_WingPivot{i}", col, loc=(0, y, TZ), parent=root, kind="SINGLE_ARROW", size=1)
    C.drive(piv, "rotation_euler", 1, root, "solar_wing_angle", "var*0.0174533")
    joint = C.prim("cyl", f"STATION_WingJoint{i}", col, vertices=24, radius=0.5, depth=1.0, location=(0, y, TZ),
                   rotation=(deg(90), 0, 0))
    C.assign(joint, M_METAL); C.keep_parent(joint, piv)
    mast = C.prim("cyl", f"STATION_WingMast{i}", col, vertices=12, radius=0.07, depth=33.0, location=(0, y, TZ),
                  rotation=(0, deg(90), 0))
    C.assign(mast, M_METAL); C.keep_parent(mast, piv)
    for s, sx in (("A", 9.2), ("B", -9.2)):
        bl = C.prim("plane", f"STATION_SolarBlanket{i}{s}", col, size=1.0, location=(sx, y, TZ))
        bl.scale = (15.0, 3.4, 1.0); C.apply_scale(bl)
        sol = bl.modifiers.new("Thickness", "SOLIDIFY"); sol.thickness = 0.03
        C.assign(bl, M_SOLAR); C.keep_parent(bl, piv)
        box = C.prim("cube", f"STATION_BlanketBox{i}{s}", col, size=1.0, location=(sx + (7.6 if sx > 0 else -7.6), y, TZ))
        box.scale = (0.25, 3.5, 0.18); C.apply_scale(box); C.assign(box, M_DARK); C.keep_parent(box, piv)

# ---- radiators (hang toward nadir) ---------------------------------------------
for i, y in enumerate([-9.5, 9.5]):
    for j, x in enumerate([-1.5, 1.5]):
        rp = C.prim("cube", f"STATION_Radiator{i}{j}", col, size=1.0, location=(x, y, TZ - 4.4))
        rp.scale = (2.6, 0.06, 8.0); C.apply_scale(rp); C.subdivide_long_edges(rp, "z", 7)
        C.assign(rp, M_RAD); C.bevel(rp, 0.02, 2); C.keep_parent(rp, root)
    arm = C.prim("cyl", f"STATION_RadiatorArm{i}", col, vertices=12, radius=0.12, depth=1.0, location=(0, y, TZ - 0.6))
    C.assign(arm, M_METAL); C.keep_parent(arm, root)

# ---- antenna ---------------------------------------------------------------------
mast = C.prim("cyl", "STATION_AntennaMast", col, vertices=12, radius=0.06, depth=1.6, location=(2.5, 3.0, TZ + 1.4))
C.assign(mast, M_METAL); C.keep_parent(mast, root)
dish = C.prim("sphere", "STATION_AntennaDish", col, segments=32, ring_count=16, radius=0.9, location=(2.5, 3.0, TZ + 2.2))
dish.scale = (1, 1, 0.22); C.assign(dish, M_RAD); C.keep_parent(dish, root)

# ---- anchors -----------------------------------------------------------------------
C.empty("ANCHOR_Velocity", col, loc=(14, 0, 0), parent=root, kind="SINGLE_ARROW", size=3)
C.empty("ANCHOR_Nadir", col, loc=(0, 0, -6), parent=root, kind="SINGLE_ARROW", size=2)
C.empty("ANCHOR_CabinInterior", col, loc=(0, 0, 0), parent=root, size=1)
C.empty("ANCHOR_Cupola", col, loc=(6.6, 0, -3.3), parent=root, size=0.6)
C.empty("ANCHOR_CamTarget", col, loc=(-1, 0, 1), parent=root, size=0.6)

C.stats(col)
C.save(C.ASSETS / "orbital_station_generic.blend")
