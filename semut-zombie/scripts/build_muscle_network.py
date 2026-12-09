"""ASSET_muscle_fungus_network: micro set for S10 (micro_flythrough). SCALE 1 BU = 1 micrometre.
Based on Fredericksen et al. 2017 (claim c06):
  - fungal hyphal bodies sit BETWEEN muscle fibers and are joined by short connecting tubes (CATs);
    ~59 % of hyphal bodies connect to at least one other  -> target ~60 % here
  - in some ants hyphae entered muscle fibers               -> fiber F2 has an open 'window' with cells inside
  - median fungal share ~10 % of (muscle+fungus) volume, range 4-38 % -> stylized density, NOT measured
Sizes: muscle fiber diameter ~20 um, sarcomere bands ~2.5 um, hyphal body 8-14 um long (illustrative).
Controls on CTRL_network:  network_growth 0..1 (cells appear, then their tubes), cell_glow 0..1
Anchors: PATH_flythrough (camera rail along the bundle), ATT_window (F2 opening), ATT_bundle_start/end.
Run: blender -b -P scripts/build_muscle_network.py
"""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bmesh
import bpy
from mathutils import Matrix, Vector
from sz_common import *  # noqa
from sz_mech import cell_cloud, tube_cloud, seeded_material, rand_dir
from sz_plants import _tube

PROJ = pathlib.Path(__file__).resolve().parents[1]
sc = reset()
rnd = random.Random(59)
root = collection("ASSET_muscle_fungus_network")
att = collection("ASSET_muscle_fungus_network_attach", root)
ctrl = empty("CTRL_network", root, (0, -40, 0), kind="CUBE", size=4)
prop(ctrl, "network_growth", 1.0, "0 belum ada jamur -> 0.6 sel -> 1 sel + tabung penghubung", 0.0, 1.0)
prop(ctrl, "cell_glow", 0.0, "0 -> 1 sel jamur sedikit berpendar (keterbacaan)", 0.0, 1.0)

LEN = 320.0
FIBERS = [("F1", Vector((0, 0, 0)), 10.5), ("F2", Vector((0, 23, 2)), 10.0), ("F3", Vector((0, 11, 20)), 9.5),
          ("F4", Vector((0, -12, 18)), 10.0), ("F5", Vector((0, 34, 22)), 9.0), ("F6", Vector((0, -22, -2)), 9.5)]
WIN = (110.0, 210.0)  # F2 window along X


def fiber_mat():
    m = bpy.data.materials.new("MAT_muscle_fiber"); m.use_nodes = True
    nt, L = m.node_tree, m.node_tree.links
    b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", loc=(-1400, 0))
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.location = (-1100, 100); wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 2 * math.pi / (2.5 * 10.0)  # ~2.5 um sarcomere period
    wv.inputs["Distortion"].default_value = 0.3; wv.inputs["Detail"].default_value = 1.0
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    nz = node(nt, "ShaderNodeTexNoise", loc=(-1100, -200), Scale=0.08, Detail=4.0)
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    r = ramp(nt, [(0.0, (0.28, 0.05, 0.05)), (0.5, (0.55, 0.12, 0.1)), (1.0, (0.62, 0.16, 0.12))], loc=(-800, 100))
    L.new(wv.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    geo = nt.nodes.new("ShaderNodeNewGeometry"); geo.location = (-800, 400)  # inside of the window: myofibrils, darker
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.location = (-450, 200)
    mx.inputs["B"].default_value = (0.3, 0.06, 0.06, 1)
    L.new(geo.outputs["Backfacing"], mx.inputs["Factor"]); L.new(r.outputs["Color"], mx.inputs["A"]); L.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Radius"].default_value = (3.0, 0.8, 0.6)
    b.inputs["Coat Weight"].default_value = 0.3
    bp = node(nt, "ShaderNodeBump", loc=(-300, -400), Strength=0.35, Distance=0.6)
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; add.location = (-600, -300)
    L.new(wv.outputs["Fac"], add.inputs[0]); L.new(nz.outputs["Fac"], add.inputs[1])
    L.new(add.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (0.55, 0.12, 0.1, 1)
    return m


M_FIB = fiber_mat()


def fiber(name, c, r, window=False):
    bm = bmesh.new()
    nx, nr = 160, 40
    rings = []
    for i in range(nx + 1):
        x = LEN * i / nx
        wob = 0.6 * math.sin(x * 0.03 + c.y)
        ring = [bm.verts.new((x, c.y + (r + 0.25 * math.sin(j * 0.9 + x * 0.05)) * math.cos(2 * math.pi * j / nr) + wob,
                              c.z + r * math.sin(2 * math.pi * j / nr))) for j in range(nr)]
        rings.append(ring)
    for i in range(nx):
        x = LEN * (i + 0.5) / nx
        for j in range(nr):
            a = 2 * math.pi * (j + 0.5) / nr
            if window and WIN[0] < x < WIN[1] and 0.6 < a < 2.55:  # open upper-front panel
                continue
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % nr], rings[i][(j + 1) % nr]))
    for ring in (rings[0], rings[-1]):
        bm.faces.new(ring)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); root.objects.link(o); assign(o, M_FIB)
    o.modifiers.new("Solidify", "SOLIDIFY").thickness = 0.6
    return o


for nm, c, r in FIBERS:
    fiber(f"fiber_{nm}", c, r, window=(nm == "F2"))
# myofibril strands visible inside the F2 window
F2c, F2r = FIBERS[1][1], FIBERS[1][2]
for k in range(14):
    a = 2 * math.pi * k / 14; rr = F2r * rnd.uniform(0.35, 0.8)
    y, z = F2c.y + rr * math.cos(a), F2c.z + rr * math.sin(a)
    _tube(f"myofibril_{k:02d}", root, [Vector((WIN[0] - 10 + s * 12, y, z)) for s in range(11)], 0.9, 0.9, M_FIB, None)

# ---------- hyphal bodies ----------
def dist_to_fibers(p):
    return min(math.hypot(p.y - c.y, p.z - c.z) - r for _, c, r in FIBERS)


cells = []
grid = {}
def _key(p):
    return (int(p.x // 8), int(p.y // 8), int(p.z // 8))
def _crowded(p, lim=5.2):
    k = _key(p)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for q in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                    if (p - q).length < lim:
                        return True
    return False
tries = 0
while len(cells) < 980 and tries < 120000:
    tries += 1
    x = rnd.uniform(6, LEN - 6)
    _, c, r = rnd.choice(FIBERS)
    a = rnd.uniform(0, 2 * math.pi)
    rr = r + rnd.uniform(1.9, 3.2)  # hugging the fiber surface
    p = Vector((x, c.y + rr * math.cos(a), c.z + rr * math.sin(a)))
    if dist_to_fibers(p) < 1.7 or _crowded(p):
        continue
    tang = Vector((0, -math.sin(a), math.cos(a)))
    phi = math.radians(rnd.uniform(15, 80))  # cells wrap around the fiber -> reads as a net
    d = (Vector((1, 0, 0)) * math.cos(phi) + tang * math.sin(phi) * rnd.choice((-1, 1))).normalized()
    cells.append((p, d, rnd.uniform(7, 12), rnd.uniform(1.4, 2.0), None))
    grid.setdefault(_key(p), []).append(p)
# cells that entered F2 (inside the window)
for k in range(26):
    x = rnd.uniform(WIN[0] + 6, WIN[1] - 6); a = rnd.uniform(0, 2 * math.pi); rr = F2r * rnd.uniform(0.15, 0.7)
    p = Vector((x, F2c.y + rr * math.cos(a), F2c.z + rr * math.sin(a)))
    cells.append((p, Vector((1, rnd.uniform(-0.2, 0.2), rnd.uniform(-0.2, 0.2))).normalized(), rnd.uniform(7, 11), rnd.uniform(1.8, 2.3), None))

# growth order: spreads from one end of the bundle (x) with jitter -> 'network growing' reads in the fly-through
cells = [(p, d, ln, r, min(0.999, max(0.0, 0.6 * (p.x / LEN) + rnd.uniform(0.0, 0.35)))) for p, d, ln, r, _ in cells]
# scale seeds so all cells are visible by network_growth = 0.6..0.95, tubes after
cells = [(p, d, ln, r, s * 0.6 / 0.95) for p, d, ln, r, s in cells]

M_CELL = seeded_material("MAT_hyphal_body", (0.93, 0.85, 0.52), prop="network_growth", emit=0.0,
                         sss_color=(1.5, 1.2, 0.5), soft=0.03)
# cell_glow -> emission strength
nb = M_CELL.node_tree.nodes["Principled BSDF"]
nb.inputs["Emission Color"].default_value = (1.0, 0.85, 0.4, 1)
ei = [i for i, s in enumerate(nb.inputs) if s.name == "Emission Strength"][0]
fc = M_CELL.node_tree.driver_add(f'nodes["Principled BSDF"].inputs[{ei}].default_value')
fc.driver.type = "SCRIPTED"; v = fc.driver.variables.new(); v.name = "var"; v.targets[0].id = ctrl; v.targets[0].data_path = '["cell_glow"]'
fc.driver.expression = "var*0.8"
cloud = cell_cloud("hyphal_bodies", root, cells, segs=(14, 8))
assign(cloud, M_CELL); cloud["network_growth"] = 1.0
drive(cloud, '["network_growth"]', None, ctrl, "network_growth")

# ---------- connecting tubes (CATs) ----------
def ends(c):
    p, d, ln, r, s = c
    return (p + d * ln / 2, p - d * ln / 2)


# candidate end-to-end links between nearby cells, accepted shortest-first until ~60 % of cells are
# connected (paper: 59 % of hyphal bodies connected to at least one other)
cand = []
ce = [ends(c) for c in cells]
cg = {}
for i, (e0, e1) in enumerate(ce):
    for e in (e0, e1):
        cg.setdefault(_key(e), []).append(i)
for i, (e0, e1) in enumerate(ce):
    seen = set()
    for ea in (e0, e1):
        k = _key(ea)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in cg.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        if j <= i or j in seen:
                            continue
                        for eb in ce[j]:
                            dd = (ea - eb).length
                            if 1.2 < dd < 7.5:
                                cand.append((dd, i, j, ea, eb)); seen.add(j)
cand.sort(key=lambda z: z[0])
links, linked, deg_ = [], set(), {}
for dd, i, j, ea, eb in cand:
    if len(linked) / len(cells) >= 0.60:
        break
    if deg_.get(i, 0) >= 3 or deg_.get(j, 0) >= 3 or rnd.random() > 0.55:
        continue
    links.append((ea, eb, max(cells[i][4], cells[j][4])))
    linked.update((i, j)); deg_[i] = deg_.get(i, 0) + 1; deg_[j] = deg_.get(j, 0) + 1
frac = len(linked) / len(cells)
tube_seeds = [min(0.999, 0.62 + 0.36 * (s / 0.6)) for _, _, s in links]  # tubes appear after their cells
tubes = tube_cloud("cat_tubes", root, [(a, b) for a, b, _ in links], 0.55, tube_seeds)
M_CAT = seeded_material("MAT_cat_tube", (0.9, 0.8, 0.5), prop="network_growth", soft=0.03)
assign(tubes, M_CAT); tubes["network_growth"] = 1.0
drive(tubes, '["network_growth"]', None, ctrl, "network_growth")

# ---------- tracheoles (orientation detail) ----------
M_TRA = principled("MAT_tracheole", (0.75, 0.78, 0.8), rough=0.2, metal=0.3)
for k in range(6):
    y0, z0 = rnd.uniform(-30, 40), rnd.uniform(-12, 34)
    pts = [Vector((LEN * s / 24, y0 + 6 * math.sin(s * 0.7 + k), z0 + 5 * math.cos(s * 0.5 + k))) for s in range(25)]
    _tube(f"tracheole_{k}", root, pts, 0.9, 0.5, M_TRA, None)

# ---------- anchors ----------
rail = [Vector((x, 14 + 7 * math.sin(x * 0.02), 40 + 4 * math.cos(x * 0.025))) for x in [-30 + 13 * k for k in range(29)]]  # skims above the bundle (fibers are packed ~3 um apart)
cu = bpy.data.curves.new("PATH_flythrough", "CURVE"); cu.dimensions = "3D"
sp = cu.splines.new("NURBS"); sp.points.add(len(rail) - 1); sp.use_endpoint_u = True; sp.order_u = 4
for k, p in enumerate(rail):
    sp.points[k].co = (*p, 1)
pf = bpy.data.objects.new("PATH_flythrough", cu); att.objects.link(pf); pf.hide_render = True
empty("ATT_window", att, (0.5 * (WIN[0] + WIN[1]), F2c.y, F2c.z + F2r), kind="SPHERE", size=6)
empty("ATT_bundle_start", att, (0, 6, 9), size=8); empty("ATT_bundle_end", att, (LEN, 6, 9), size=8)

fib_vol = sum(math.pi * r * r * LEN for _, _, r in FIBERS)
cell_vol = sum(math.pi * r * r * ln for _, _, ln, r, _ in cells)
ctrl["connected_fraction"] = round(frac, 3)
ctrl["fungus_volume_share"] = round(cell_vol / (cell_vol + fib_vol), 3)
ctrl["asset_scale"] = "1 BU = 1 mikrometer"
ctrl["visualization"] = "Ilustratif berdasar Fredericksen dkk. 2017; bukan rekonstruksi data scan"
print(f"CELLS {len(cells)} | TUBES {len(links)} | connected {frac:.0%} (paper 59%) | fungal vol share {cell_vol / (cell_vol + fib_vol):.1%} (paper median 10%, range 4-38%)")
stats(root)
save(PROJ / "assets" / "ASSET_muscle_fungus_network.blend")
