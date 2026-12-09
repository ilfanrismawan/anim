"""blender -b --python polish_duo.py -- <project> : assets/duo_exterior.blend -> assets/duo_exterior_v2.blend (source untouched)
Keeps every name, anchor, control and driver; adds materials/detail. Conceptual illustration only, no new facts."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "iphone-crash-detection" / "scripts"))
from asset_lib import cylinder, drive_curve, finish, torus  # noqa: E402
from polish_mats import N, link, new_mat, screen_content, surface  # noqa: E402

P = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(P / "assets" / "duo_exterior.blend"))
coll = bpy.data.collections["ASSET_Duo"]
root = bpy.data.objects["DUO_Root"]
M = bpy.data.materials
HW, H, T, GAP = 0.078, 0.118, 0.0048, 0.0015
PI = math.pi

# ---------------------------------------------------------------- materials (names kept, drivers untouched)
surface(M["DUO_Mat_Body"], color=(0.30, 0.32, 0.36), color_var=0.10, rough=0.34, rough_var=0.10, scale=3000, aniso=(1, 0.02, 1), bump=0.15, bump_dist=0.0004, metallic=0.9)
surface(M["DUO_Mat_Back"], color=(0.09, 0.13, 0.22), color_var=0.06, rough=0.22, rough_var=0.06, scale=900, bump=0.05, bump_dist=0.0002, metallic=0.05, coat=0.35, coat_rough=0.03)
surface(M["DUO_Mat_HingeCover"], color=(0.70, 0.66, 0.58), color_var=0.12, rough=0.40, rough_var=0.12, scale=2600, aniso=(1, 0.03, 1), bump=0.35, bump_dist=0.0003, metallic=0.95)
surface(M["DUO_Mat_Lens"], color=(0.02, 0.03, 0.06), rough=0.04, metallic=0.5, coat=1.0, coat_rough=0.02)
# screens: glass coat for readable reflections; dim wallpaper + icon tiles (no text) so the default glow does not burn white
for name, top, bottom, ic in (("DUO_Mat_InnerScreen", (0.05, 0.22, 0.62), (0.01, 0.04, 0.20), ((0.16, 0.50, 0.38), (0.62, 0.36, 0.12))),
                              ("DUO_Mat_OuterScreen", (0.55, 0.20, 0.05), (0.15, 0.04, 0.12), ((0.12, 0.40, 0.65), (0.65, 0.55, 0.15)))):
    m = M[name]
    screen_content(m, top=top, bottom=bottom, icons=ic, tile=0.0075, span=0.115)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.01, 0.012, 0.02, 1)
    for l in list(b.inputs["Base Color"].links):
        m.node_tree.links.remove(l)
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Coat Weight"].default_value = 0.2
    b.inputs["Coat Roughness"].default_value = 0.28

m_strip = new_mat("DUO_Mat_FoldStrip", (0.01, 0.012, 0.02), 0.0, 0.14)  # flexible display over the hinge; shares the inner-screen look
nt = m_strip.node_tree
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Emission Strength"].default_value = 1.2
b.inputs["Coat Weight"].default_value = 0.2
b.inputs["Coat Roughness"].default_value = 0.28
screen_content(m_strip, top=(0.05, 0.22, 0.62), bottom=(0.01, 0.04, 0.20), icons=((0.16, 0.50, 0.38), (0.62, 0.36, 0.12)), tile=0.0075, span=0.115)
for l in list(b.inputs["Base Color"].links):
    nt.links.remove(l)
b.inputs["Base Color"].default_value = (0.01, 0.012, 0.02, 1)
# strip glow follows inner_glow like the inner screens (same driver recipe: value = inner_glow)
from asset_lib import bsdf_path, drive  # noqa: E402
drive(nt, bsdf_path(m_strip, "Emission Strength"), root, "inner_glow")

m_ring = new_mat("DUO_Mat_LensRing", (0.72, 0.70, 0.66), 1.0, 0.25)
surface(m_ring, color=(0.72, 0.70, 0.66), rough=0.25, rough_var=0.08, scale=3000, aniso=(1, 0.03, 1), bump=0.2, bump_dist=0.0002)
m_glass = new_mat("DUO_Mat_LensGlass", (0.05, 0.02, 0.12), 0.2, 0.03)
b = next(n for n in m_glass.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Coat Weight"].default_value = 1.0
b.inputs["Coat Roughness"].default_value = 0.08

# ---------------------------------------------------------------- geometry
# hinge cover: lowered 1.6 mm so it no longer pokes above the screens (it hid the gap); knuckle rings give it a hinge read
cover = bpy.data.objects["DUO_HingeCover"]
cover.location.z = -0.0020
cover.data.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in cover.data.polygons])
for i, y in enumerate((-0.044, 0.0, 0.044)):
    k = cylinder(f"DUO_HingeKnuckle_{i + 1}", 0.0038, 0.022, (0, y, -0.0020), coll, M["DUO_Mat_HingeCover"], root, axis="Y", segments=40)
    md = k.modifiers.new("Bevel", "BEVEL")
    md.width, md.segments = 0.0003, 2

# camera lens details: metal ring + coated glass dome on both lenses (positions copied from the existing lenses)
for i in (1, 2):
    lens = bpy.data.objects[f"DUO_Lens_{i}"]
    loc = lens.location.copy()
    t = torus(f"DUO_LensRing_{i}", 0.0058, 0.0007, (loc.x, loc.y, loc.z - 0.0007), coll, m_ring, lens.parent, seg_major=40, seg_minor=10)
    g = cylinder(f"DUO_LensGlass_{i}", 0.0042, 0.0004, (loc.x, loc.y, loc.z - 0.0010), coll, m_glass, lens.parent, segments=32)

# flexible display strip across the hinge: exact poses at fold 0.2 .. 1.0, drivers on the fold control
sx_edge, OVER, TH, WID = 0.0016, 0.0012, 0.00018, 0.0495
ZT = 0.00035 + TH / 2 + 0.00005
NP = 14


def pivot_matrix(sx, f):
    return Matrix.Translation((sx * GAP, 0, T / 2)) @ Matrix.Rotation(-sx * f * PI / 2, 4, "Y")


def strip_path(f):
    """Centre line of the strip in root space for fold value f: runs on the left screen, bridges the hinge, runs on the right screen."""
    ML, MR = pivot_matrix(-1, f), pivot_matrix(1, f)
    A, B = ML @ Vector((-sx_edge, 0, ZT)), MR @ Vector((sx_edge, 0, ZT))
    dA = (ML.to_3x3() @ Vector((1, 0, 0))).normalized()
    dB = (MR.to_3x3() @ Vector((1, 0, 0))).normalized()
    k = max((B - A).length, 0.002) * 0.65
    pts = []
    for s in range(4):  # run-in on the left screen
        u = s / 4
        pts.append(ML @ Vector((-(sx_edge + OVER) + OVER * u, 0, ZT)))
    for j in range(NP + 1):
        t = j / NP
        h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
        pts.append(h00 * A + h10 * k * dA + h01 * B + h11 * k * dB)
    for s in range(1, 5):
        u = s / 4
        pts.append(MR @ Vector((sx_edge + OVER * u, 0, ZT)))
    # drop duplicated joins (A and B are in the Hermite list too)
    return pts


def strip_coords(f):
    pts = strip_path(f)
    out = []
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tang = (b - a).normalized()
        nrm = tang.cross(Vector((0, 1, 0))).normalized()  # across thickness, in the XZ plane
        if nrm.z < 0:
            nrm = -nrm
        for y in (-WID, WID):
            out.append(p + Vector((0, y, 0)) - nrm * TH / 2)
            out.append(p + Vector((0, y, 0)) + nrm * TH / 2)
    return out


base = strip_coords(0.0)
bm = bmesh.new()
vs = [bm.verts.new(c) for c in base]
n = len(base) // 4
for i in range(n - 1):
    a = vs[4 * i:4 * i + 4]
    b = vs[4 * i + 4:4 * i + 8]
    # vertex order per section: (-y,bot) (-y,top) (+y,bot) (+y,top)
    bm.faces.new((a[1], a[3], b[3], b[1]))      # top
    bm.faces.new((a[0], b[0], b[2], a[2]))      # bottom
    bm.faces.new((a[0], a[1], b[1], b[0]))      # -y side
    bm.faces.new((a[2], b[2], b[3], a[3]))      # +y side
bm.faces.new((vs[0], vs[2], vs[3], vs[1]))
bm.faces.new((vs[-4], vs[-3], vs[-1], vs[-2]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
strip = finish("DUO_HingeStrip", bm, coll, m_strip, root, smooth=True)
strip.data.polygons.foreach_set("use_smooth", [True] * len(strip.data.polygons))
strip.shape_key_add(name="Basis")
FOLDS = (0.2, 0.4, 0.6, 0.8, 1.0)
for j, f in enumerate(FOLDS):
    kb = strip.shape_key_add(name=f"Fold_{j + 1}")
    for i, p in enumerate(strip_coords(f)):
        kb.data[i].co = p
    pts = []
    if j > 0:
        pts.append((FOLDS[j - 1], 0.0))
    pts.append((f, 1.0))
    if j < len(FOLDS) - 1:
        pts.append((FOLDS[j + 1], 0.0))
    if j == 0:
        pts.insert(0, (0.0, 0.0))
    drive_curve(strip.data.shape_keys, f'key_blocks["Fold_{j + 1}"].value', root, "fold", pts)

# smooth shading + bevel on the new knuckles/rings is already set by the helpers; weighted normals for the cover
bpy.ops.wm.save_as_mainfile(filepath=str(P / "assets" / "duo_exterior_v2.blend"), check_existing=False)
print("SAVED duo v2")
