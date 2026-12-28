"""Build station_cabin_interior.blend (meters). Generic pressurized-module interior set.
Axis: +X forward along module, +Z overhead, -Z deck ("floor"), +Y port, -Y starboard.
Each wall lives in its own collection so a shot can hide one for a cutaway (non-destructive)."""
import sys, pathlib, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import am_common as C
from am_common import deg

rng = random.Random(7)
C.reset()
top = C.collection("CABIN_interior")
root = C.empty("CABIN_Root", top, kind="CUBE", size=1.0)
C.prop(root, "light_level", 1.0, "Cabin light intensity multiplier", 0.0, 4.0)
root["cutaway_howto"] = "Hide collection CABIN_Wall_<Port|Starboard|Overhead|Deck> per shot (hide_render) for cutaways"
root["disclaimer"] = "Generic module interior; not a replica of a specific station"
cols = {k: C.collection(f"CABIN_Wall_{k}", top) for k in ("Deck", "Overhead", "Port", "Starboard")}
c_ends = C.collection("CABIN_Ends", top); c_light = C.collection("CABIN_Lights", top)
c_shell = C.collection("CABIN_Shell", top); c_dress = C.collection("CABIN_Dressing", top)

HALF = 1.0      # clear corridor half-width (2 m x 2 m)
LEN = 8.0       # corridor length
BAYS = 5
BW = LEN / BAYS

M = {
    "white": C.principled("MAT_Cabin_PanelWhite", (0.80, 0.79, 0.74), rough=0.55),
    "grey": C.principled("MAT_Cabin_PanelGrey", (0.58, 0.60, 0.62), rough=0.5),
    "deck": C.principled("MAT_Cabin_Deck", (0.30, 0.36, 0.44), rough=0.6),
    "bag": C.principled("MAT_Cabin_CargoBag", (0.76, 0.69, 0.53), rough=0.92),
    "bag2": C.principled("MAT_Cabin_CargoBagWhite", (0.86, 0.86, 0.84), rough=0.9),
    "rail": C.principled("MAT_Cabin_Handrail", (0.52, 0.6, 0.7), rough=0.3, metal=0.7),
    "knob": C.principled("MAT_Cabin_Knob", (0.04, 0.04, 0.045), rough=0.4),
    "strap": C.principled("MAT_Cabin_Strap", (0.12, 0.22, 0.45), rough=0.8),
    "screen": C.principled("MAT_Cabin_Screen", (0.01, 0.02, 0.03), rough=0.2, emit=(0.12, 0.42, 0.75), emit_strength=1.6),
    "laptop": C.principled("MAT_Cabin_Laptop", (0.06, 0.06, 0.065), rough=0.35),
    "light": C.principled("MAT_Cabin_LightPanel", (1, 1, 1), rough=0.3, emit=(1.0, 0.95, 0.86), emit_strength=8.0),
    "metal": C.principled("MAT_Cabin_Metal", (0.6, 0.61, 0.63), rough=0.35, metal=1.0),
    "hatch": C.principled("MAT_Cabin_HatchDark", (0.05, 0.055, 0.06), rough=0.5),
    "glass": C.principled("MAT_Cabin_WindowGlass", (0.02, 0.03, 0.04), rough=0.02, transmission=1.0, alpha=0.25),
    "red": C.principled("MAT_Cabin_RedTag", (0.6, 0.06, 0.04), rough=0.6),
}

# wall frames: (name, normal axis, sign, extra rotation) -> local placement via a pivot empty
WALLS = {"Deck": (deg(0), -1), "Overhead": (deg(180), -1), "Port": (deg(90), -1), "Starboard": (deg(-90), -1)}


def wall_pivot(name):
    rx = WALLS[name][0]
    p = C.empty(f"CABIN_Pivot_{name}", cols[name], parent=root, size=0.3)
    return p      # rotation applied after the wall is built (children keep deck-layout local coords)


def box(name, coll, loc, dims, mat, parent, bev=0.012, sub=False):
    o = C.prim("cube", name, coll, size=1.0, location=loc)
    o.scale = dims; C.apply_scale(o); C.assign(o, mat)
    C.bevel(o, bev, 2)
    if sub:
        C.subsurf(o, 2); C.set_smooth(o)
    C.keep_parent(o, parent)
    return o


def rail(name, coll, x0, x1, y, z, parent):
    bar = C.prim("cyl", name, coll, vertices=16, radius=0.016, depth=abs(x1 - x0), location=((x0 + x1) / 2, y, z),
                 rotation=(0, deg(90), 0))
    C.assign(bar, M["rail"]); C.keep_parent(bar, parent)
    for x in (x0 + 0.03, x1 - 0.03):
        st = C.prim("cyl", name + f"_Standoff{round(x, 2)}", coll, vertices=12, radius=0.012, depth=0.06,
                    location=(x, y, z - 0.03))
        C.assign(st, M["rail"]); C.keep_parent(st, parent)


for wname in WALLS:
    coll = cols[wname]; piv = wall_pivot(wname)
    base_mat = M["deck"] if wname == "Deck" else M["white"]
    z0 = -HALF - 0.06      # wall face is at -HALF in pivot space (deck layout)
    for b in range(BAYS):
        x = -LEN / 2 + BW * (b + 0.5)
        box(f"CABIN_{wname}_Rack{b}", coll, (x, 0, z0 - 0.1), (BW - 0.03, 2 * HALF - 0.02, 0.32), base_mat, piv)
        # inset sub-panels
        kinds = rng.sample(["panel", "panel", "bag", "bag2", "screen", "drawers"], 2)
        if wname == "Deck" and b == BAYS // 2:
            kinds = []          # window bay stays clear
        for k, yy in zip(kinds, (-0.45, 0.45)):
            if wname == "Deck" and k in ("bag", "bag2", "screen"):
                k = "panel"
            if k == "panel":
                box(f"CABIN_{wname}_Panel{b}_{yy}", coll, (x, yy, z0 + 0.075), (BW * 0.82, 0.8, 0.03),
                    M["grey"] if rng.random() < 0.5 else base_mat, piv, 0.008)
                for kk in range(rng.randint(1, 3)):
                    kn = C.prim("cyl", f"CABIN_{wname}_Knob{b}_{yy}_{kk}", coll, vertices=16, radius=0.025, depth=0.03,
                                location=(x - 0.3 + kk * 0.18, yy + 0.25, z0 + 0.1))
                    C.assign(kn, M["knob"]); C.keep_parent(kn, piv)
            elif k == "drawers":
                for d in range(3):
                    box(f"CABIN_{wname}_Drawer{b}_{yy}_{d}", coll, (x, yy - 0.26 + d * 0.26, z0 + 0.08),
                        (BW * 0.8, 0.23, 0.04), M["white"], piv, 0.01)
                    box(f"CABIN_{wname}_DrawerPull{b}_{yy}_{d}", coll, (x, yy - 0.26 + d * 0.26, z0 + 0.115),
                        (0.18, 0.03, 0.02), M["knob"], piv, 0.004)
            elif k in ("bag", "bag2"):
                bag = box(f"CABIN_{wname}_Bag{b}_{yy}", coll, (x, yy, z0 + 0.2), (BW * 0.7, 0.62, 0.3),
                          M[k], piv, 0.06, sub=True)
                for sy in (-0.2, 0.2):
                    box(f"CABIN_{wname}_Strap{b}_{yy}_{sy}", coll, (x, yy + sy, z0 + 0.36), (BW * 0.74, 0.04, 0.02),
                        M["strap"], piv, 0.005)
            elif k == "screen":
                lp = box(f"CABIN_{wname}_Laptop{b}", coll, (x, yy, z0 + 0.1), (0.42, 0.3, 0.025), M["laptop"], piv, 0.006)
                sc = box(f"CABIN_{wname}_LaptopScreen{b}", coll, (x, yy, z0 + 0.115), (0.37, 0.25, 0.005), M["screen"], piv, 0.0)
        # handrails at both long edges of every wall
        for yy in (-0.78, 0.78):
            rail(f"CABIN_{wname}_Handrail{b}_{yy}", coll, x - BW * 0.35, x + BW * 0.35, yy, z0 + 0.16, piv)
    if wname == "Deck":
        for b in range(BAYS):   # foot restraint loops on the deck
            x = -LEN / 2 + BW * (b + 0.5)
            fr = C.prim("torus", f"CABIN_Deck_FootLoop{b}", coll, major_radius=0.09, minor_radius=0.012,
                        location=(x + 0.4, 0, z0 + 0.08), rotation=(deg(90), 0, 0))
            C.assign(fr, M["strap"]); C.keep_parent(fr, piv)

for wname in WALLS:
    bpy.data.objects[f"CABIN_Pivot_{wname}"].rotation_euler = (WALLS[wname][0], 0, 0)
bpy.context.view_layer.update()

# ---- corner light strips + fillers (cover 4 long corners) --------------------
for i, (yy, zz) in enumerate([(1, 1), (-1, 1), (1, -1), (-1, -1)]):
    c = (0, yy * (HALF + 0.08), zz * (HALF + 0.08))
    o = C.prim("cube", f"CABIN_Corner{i}", c_light, size=1.0, location=c, rotation=(deg(45), 0, 0))
    o.scale = (LEN, 0.32, 0.16); C.apply_scale(o)
    C.assign(o, M["light"] if zz > 0 else M["grey"]); C.keep_parent(o, root)
for i, x in enumerate([-2.4, 0.0, 2.4]):
    ld = bpy.data.lights.new(f"CABIN_Light{i}", "POINT"); ld.shadow_soft_size = 0.6
    ld.energy = 45; ld.color = (1.0, 0.95, 0.88)
    lo = bpy.data.objects.new(f"CABIN_Light{i}", ld); c_light.objects.link(lo)
    lo.location = (x, 0, 0.35); lo.parent = root
    C.drive(ld, "energy", None, root, "light_level", "var*45")

# ---- ends: bulkheads with hatches ---------------------------------------------
for s, name in ((1, "Fwd"), (-1, "Aft")):
    x = s * (LEN / 2 + 0.05)
    bh = C.prim("cube", f"CABIN_Bulkhead{name}", c_ends, size=1.0, location=(x + s * 0.05, 0, 0))
    bh.scale = (0.1, 2.6, 2.6); C.apply_scale(bh); C.assign(bh, M["white"]); C.keep_parent(bh, root)
    ring = C.prim("torus", f"CABIN_HatchRing{name}", c_ends, major_radius=0.55, minor_radius=0.05,
                  location=(x, 0, 0), rotation=(0, deg(90), 0))
    C.assign(ring, M["metal"]); C.keep_parent(ring, root)
    tun = C.prim("cyl", f"CABIN_HatchTunnel{name}", c_ends, vertices=48, radius=0.53, depth=0.04,
                 location=(x - s * 0.005, 0, 0), rotation=(0, deg(90), 0))
    C.assign(tun, M["hatch"]); C.keep_parent(tun, root)
    tag = box(f"CABIN_HatchTag{name}", c_ends, (x - s * 0.02, 0.75, 0.6), (0.02, 0.18, 0.1), M["red"], root, 0.003)

# ---- nadir window in the deck, with a matte "outside" view plate ---------------
wx = 0.0
win_frame = C.prim("torus", "CABIN_WindowFrame", cols["Deck"], major_radius=0.3, minor_radius=0.04,
                   location=(wx, 0, -HALF + 0.02))
C.assign(win_frame, M["metal"]); C.keep_parent(win_frame, root)
glass = C.prim("cyl", "CABIN_WindowGlass", cols["Deck"], vertices=48, radius=0.29, depth=0.01, location=(wx, 0, -HALF + 0.01))
C.assign(glass, M["glass"]); C.keep_parent(glass, root)
# cut the rack under the window out of render (the bay-2 rack) and replace with a ring well
bay2 = bpy.data.objects["CABIN_Deck_Rack2"]
bay2.scale = (1, 1, 1)
bool_cut = C.prim("cyl", "CABIN_WindowCutter", c_shell, vertices=48, radius=0.29, depth=1.0, location=(wx, 0, -HALF - 0.3))
bool_cut.hide_render = True; bool_cut.display_type = "WIRE"; C.keep_parent(bool_cut, root)
bm = bay2.modifiers.new("WindowHole", "BOOLEAN"); bm.object = bool_cut; bm.operation = "DIFFERENCE"; bm.solver = "EXACT"
view = C.prim("cyl", "CABIN_WindowView", cols["Deck"], vertices=48, radius=0.45, depth=0.01, location=(wx, 0, -HALF - 0.55))
mv = bpy.data.materials.new("MAT_Cabin_WindowViewPlate"); mv.use_nodes = True
nt = mv.node_tree; nt.nodes.clear()
o_ = C.node(nt, "ShaderNodeOutputMaterial", loc=(500, 0)); em = C.node(nt, "ShaderNodeEmission", loc=(300, 0), Strength=1.4)
tc = C.node(nt, "ShaderNodeTexCoord", loc=(-500, 0))
nz = C.node(nt, "ShaderNodeTexNoise", loc=(-300, 0), Scale=4.0, Detail=10.0, Roughness=0.6)
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
rp = C.ramp(nt, [(0.45, (0.02, 0.12, 0.35)), (0.58, (0.08, 0.3, 0.55)), (0.66, (0.9, 0.92, 0.95))], loc=(-50, 0))
nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs[0], o_.inputs["Surface"])
C.assign(view, mv); C.keep_parent(view, root)
view["note"] = "Stylized outside-view plate (conceptual), replace per shot if a matched Earth plate is needed"

# ---- anchors -------------------------------------------------------------------
C.empty("ANCHOR_AstronautFloat", top, loc=(0.3, 0, 0.05), parent=root, kind="ARROWS", size=0.3)
C.empty("ANCHOR_FloatingObjects", top, loc=(0.9, -0.35, 0.25), parent=root, size=0.2)
C.empty("ANCHOR_Window", top, loc=(wx, 0, -HALF), parent=root, size=0.2)
C.empty("ANCHOR_DeckCenter", top, loc=(0, 0, -HALF + 0.06), parent=root, size=0.2)
C.empty("ANCHOR_HatchFwd", top, loc=(LEN / 2, 0, 0), parent=root, size=0.3)
C.empty("ANCHOR_HatchAft", top, loc=(-LEN / 2, 0, 0), parent=root, size=0.3)

C.stats(top)
C.save(C.ASSETS / "station_cabin_interior.blend")
