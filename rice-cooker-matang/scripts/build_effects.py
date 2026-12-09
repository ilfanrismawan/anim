"""Phase 4 effect assets (Blender 5.2, Eevee; only 'simple' driver expressions, so no auto-exec needed).
  water_rice.blend            water + rice bed + top grain layer + boiling bubbles (cooker space)
  steam_fx.blend              rising puffs from the lid vent and from the pot surface (cooker space)
  micro_water_set.blend       SHOT_06 scaled set: inside the water at the pot bottom, bubbles nucleate and rise
  rice_grain_macro_set.blend  SHOT_08 scaled set: a few big grains swell while the water level drops
All motion is deterministic: f(frame, phase) with fixed seeds. Science notes live on each *_Root.
Run: blender -b --python build_effects.py
"""
import sys, pathlib, math, random
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy, bmesh
from mathutils import Vector, Matrix
import rc_common as C
import rc_materials as M
from rc_common import deg
import faulthandler, time
_FH = open(pathlib.Path(__file__).resolve().parents[1] / "reports" / "build_effects_trace.log", "w")
faulthandler.dump_traceback_later(60, repeat=True, file=_FH)
T0 = time.time()
def step(msg):
    print(f"STEP {time.time()-T0:7.1f}s {msg}", flush=True)

POT_IN_BOTTOM = 0.063 + 0.0035      # 0.0665
POT_IN_R = 0.104 - 0.0035           # 0.1005
RICE_H, SWELL_RISE, WATER_OVER = 0.045, 0.012, 0.020
VENT = Vector((0, -0.046, 0.305))


def unit_cyl(name, coll, r, segs=96):
    """Cylinder with origin at its base and height 1 (scale Z = real height)."""
    o = C.lathe(name, coll, [(0.0, 0.0), (r, 0.0), (r, 1.0), (0.0, 1.0)], segs=segs)
    return o


def fract(expr):
    return f"(({expr}) - floor({expr}))"


def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    return m, nt, out


def grain_bm(bm, center, rot, length=0.0064, width=0.0021, thick=0.0017):
    """Add one rice grain (squashed, slightly tapered ellipsoid) into bm; returns its verts."""
    # hand-built UV ellipsoid (bmesh.ops.create_uvsphere returns every vert in bm -> O(n^2) on 1100 grains)
    U, V = 10, 6
    def pt(x, y, z):
        taper = 1.0 - 0.12 * max(0.0, x)
        return rot @ Vector((x * length / 2, y * width / 2 * taper, z * thick / 2 * taper)) + center
    top = bm.verts.new(pt(0, 0, 1)); bot = bm.verts.new(pt(0, 0, -1))
    rings = []
    for j in range(1, V):
        th = math.pi * j / V
        rings.append([bm.verts.new(pt(math.sin(th) * math.cos(2 * math.pi * i / U),
                                       math.sin(th) * math.sin(2 * math.pi * i / U), math.cos(th))) for i in range(U)])
    for i in range(U):
        k = (i + 1) % U
        bm.faces.new((top, rings[0][i], rings[0][k]))
        bm.faces.new((bot, rings[-1][k], rings[-1][i]))
        for r in range(len(rings) - 1):
            bm.faces.new((rings[r][i], rings[r + 1][i], rings[r + 1][k], rings[r][k]))
    return [top, bot] + [v for ring in rings for v in ring]


# ======================================================================
# water_rice.blend
# ======================================================================
C.reset()
col = C.collection("ASSET_WaterRice")
root = C.empty("FOOD_Root", col, size=0.1)
C.prop(root, "water_level", 1.0, "Free water above the rice: 1 = full (2 cm over rice), 0 = all absorbed/evaporated", 0.0, 1.0)
C.prop(root, "rice_swell", 0.0, "0 = raw grains, 1 = cooked & swollen (bed rises ~1.2 cm)", 0.0, 1.0)
C.prop(root, "boil", 0.0, "Boiling intensity 0-1 (bubble size/visibility)", 0.0, 1.0)
C.prop(root, "cutaway", 0, "1 = cut at x<0 (water/rice get their own section colours)", 0, 1)
cut_w = C.make_cutter("CUT_FOOD_Water", col, root); cut_w.data.materials[0] = C.principled("MAT_CutFace_Water", (0.35, 0.62, 0.95), rough=0.4)
cut_r = C.make_cutter("CUT_FOOD_Rice", col, root); cut_r.data.materials[0] = C.principled("MAT_CutFace_Rice", (0.97, 0.95, 0.88), rough=0.7)
M.cut_face(cut_r.data.materials[0])

# rice bed material: raw (chalky, slightly yellow) -> cooked (whiter, glossier, a bit translucent)
M_RICE = C.principled("MAT_FOOD_RiceBed", (0.93, 0.91, 0.84), rough=0.65)
M.grains(M_RICE, scale=260)
b = M_RICE.node_tree.nodes["Principled BSDF"]
C.drive_socket(b.inputs["Roughness"], root, "rice_swell", "0.65 - var*0.35")
b.inputs["Subsurface Weight"].default_value = 0.0
C.drive_socket(b.inputs["Subsurface Weight"], root, "rice_swell", "var*0.35")
b.inputs["Subsurface Radius"].default_value = (0.004, 0.004, 0.003)

bed = unit_cyl("FOOD_RiceBed", col, POT_IN_R - 0.0008)
bed.location = (0, 0, POT_IN_BOTTOM); C.assign(bed, M_RICE); bed.parent = root
C.drive(bed, "scale", 2, root, "rice_swell", f"{RICE_H} + var*{SWELL_RISE}")
C.cutaway(bed, cut_r, root)

step("grains")
# top grain layer (one joined mesh, deterministic scatter) with a 'Swollen' shape key
rng = random.Random(1955)
bm = bmesh.new()
centers = []
while len(centers) < 1100:
    a = rng.uniform(0, 2 * math.pi); r = (POT_IN_R - 0.004) * math.sqrt(rng.random())
    centers.append((Vector((r * math.cos(a), r * math.sin(a), rng.uniform(-0.0006, 0.0008))),
                    Matrix.Rotation(rng.uniform(0, 2 * math.pi), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.35, 0.35), 3, "X")))
groups = []
for c, rot in centers:
    groups.append((c, grain_bm(bm, c, rot)))
me = bpy.data.meshes.new("FOOD_RiceGrains"); bm.to_mesh(me); bm.free()
grains = bpy.data.objects.new("FOOD_RiceGrains", me); col.objects.link(grains)
for p in me.polygons: p.use_smooth = True
grains.shape_key_add(name="Basis")
sk = grains.shape_key_add(name="Swollen")
idx = 0
for c, vs in groups:
    for _ in vs:
        co = Vector(sk.data[idx].co)
        d = co - c
        sk.data[idx].co = c + d * 1.3
        idx += 1
C.drive(sk, "value", None, root, "rice_swell")
grains.location = (0, 0, POT_IN_BOTTOM + RICE_H)
C.drive(grains, "location", 2, root, "rice_swell", f"{POT_IN_BOTTOM + RICE_H} + var*{SWELL_RISE}")
M_GRAIN = C.principled("MAT_FOOD_Grain", (0.95, 0.93, 0.86), rough=0.5)
gb = M_GRAIN.node_tree.nodes["Principled BSDF"]
gb.inputs["Subsurface Radius"].default_value = (0.002, 0.002, 0.0015)
C.drive_socket(gb.inputs["Subsurface Weight"], root, "rice_swell", "0.15 + var*0.45")
C.drive_socket(gb.inputs["Roughness"], root, "rice_swell", "0.55 - var*0.3")
C.assign(grains, M_GRAIN); grains.parent = root
C.cutaway(grains, cut_r, root, solver="FLOAT")

step("water")
# water: transparent blue column from pot bottom to (rice top + water_level*2cm)
M_WATER = C.principled("MAT_FOOD_Water", (0.62, 0.82, 1.0), rough=0.05, alpha=0.35, coat=1.0, ior=1.33)
M_WATER.surface_render_method = "BLENDED"
try:
    M_WATER.use_backface_culling = False
except AttributeError:
    pass
nt = M_WATER.node_tree; wb = nt.nodes["Principled BSDF"]
wn = nt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 60.0
wn.noise_dimensions = "4D"
fc = wn.inputs["W"].driver_add("default_value"); fc.driver.type = "SCRIPTED"; fc.driver.expression = "frame*0.04"
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.0006
C.drive_socket(bump.inputs["Strength"], root, "boil", "0.1 + var*0.5")
nt.links.new(wn.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], wb.inputs["Normal"])
water = unit_cyl("FOOD_Water", col, POT_IN_R - 0.0004)
water.location = (0, 0, POT_IN_BOTTOM); C.assign(water, M_WATER); water.parent = root
C.drive_multi(water, "scale", 2, {"wl": (root, "water_level"), "sw": (root, "rice_swell")},
              f"max(0.0005, {RICE_H} + sw*{SWELL_RISE} + wl*{WATER_OVER} - 0.0005*(1-min(1, wl*50)))")
C.drive(water, "hide_render", None, root, "water_level", "var < 0.002")
C.drive(water, "hide_viewport", None, root, "water_level", "var < 0.002")
C.cutaway(water, cut_w, root)

step("bubbles")
# boiling bubbles in the free-water layer: rise and pop at the surface, loop forever
M_BUB = C.principled("MAT_FOOD_Bubble", (0.95, 0.98, 1.0), rough=0.02, alpha=0.55, coat=1.0)
M_BUB.surface_render_method = "BLENDED"
bub_root = C.empty("FOOD_BubbleRoot", col, size=0.02); bub_root.parent = root
for i in range(36):
    a = rng.uniform(0, 2 * math.pi); r = (POT_IN_R - 0.01) * math.sqrt(rng.random())
    s, ph, rad = rng.uniform(0.018, 0.035), rng.random(), rng.uniform(0.0012, 0.0032)
    bb = C.prim("ico", f"FOOD_Bubble_{i:02d}", col, subdivisions=2, radius=rad, location=(r * math.cos(a), r * math.sin(a), 0))
    C.assign(bb, M_BUB); bb.parent = bub_root
    f = fract(f"frame*{s:.4f}+{ph:.4f}")
    C.drive_multi(bb, "location", 2, {"wl": (root, "water_level"), "sw": (root, "rice_swell")},
                  f"{POT_IN_BOTTOM + RICE_H} + sw*{SWELL_RISE} + wl*{WATER_OVER}*{f}")
    for k in range(3):
        C.drive_multi(bb, "scale", k, {"wl": (root, "water_level"), "bo": (root, "boil")},
                      f"max(0.001, bo*min(1, wl*25)*(0.5 + {f}))")
for nm, z in (("ANCHOR_RiceTopRaw", POT_IN_BOTTOM + RICE_H), ("ANCHOR_WaterTopFull", POT_IN_BOTTOM + RICE_H + WATER_OVER),
              ("ANCHOR_PotInnerBottom", POT_IN_BOTTOM)):
    C.anchor(nm, col, (0, 0, z), root)
root["science_note"] = ("Stylised: free water ~2 cm over the rice is absorbed by the grains and boiled off as steam (claims C1, C2). "
                        "Grain count/size are illustrative.")
C.stats(col)
C.save(C.ASSETS / "water_rice.blend")

# ======================================================================
step("steam")
# steam_fx.blend
# ======================================================================
C.reset()
col = C.collection("ASSET_SteamFX")
root = C.empty("STEAM_Root", col, size=0.08)
C.prop(root, "steam", 0.0, "Steam amount 0-1 (puff size + opacity)", 0.0, 1.0)
C.prop(root, "inner", 1.0, "1 = also show steam rising inside the pot (cutaway shots)", 0.0, 1.0)
m, nt, out = node_mat("MAT_STEAM_Puff")
m.surface_render_method = "BLENDED"
oi = nt.nodes.new("ShaderNodeObjectInfo"); oi.location = (-600, -200)
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-600, 100); lw.inputs["Blend"].default_value = 0.9
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; inv.location = (-400, 100)
nt.links.new(lw.outputs["Facing"], inv.inputs[1])
sq = nt.nodes.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 2.5; sq.location = (-300, 100)
nt.links.new(inv.outputs["Value"], sq.inputs[0])
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.location = (-200, 0)
nt.links.new(sq.outputs["Value"], mul.inputs[0]); nt.links.new(oi.outputs["Alpha"], mul.inputs[1])
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (-200, 200)
pr = nt.nodes.new("ShaderNodeBsdfPrincipled"); pr.location = (-200, -300)
pr.inputs["Base Color"].default_value = (0.97, 0.98, 1.0, 1); pr.inputs["Roughness"].default_value = 1.0
pr.inputs["Emission Color"].default_value = (1, 1, 1, 1); pr.inputs["Emission Strength"].default_value = 0.35
mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (200, 0)
nt.links.new(mul.outputs["Value"], mix.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(pr.outputs["BSDF"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
tex = bpy.data.textures.new("TEX_SteamLumps", "CLOUDS"); tex.noise_scale = 0.4

def puff_group(prefix, origin, count, rise, spread, base_r, speed, extra_gate=None, converge=None):
    em = C.empty(f"{prefix}_Emitter", col, loc=origin, size=0.02); em.parent = root
    for i in range(count):
        ph, s = rng.random(), speed * rng.uniform(0.8, 1.25)
        sx, sy = rng.uniform(-1, 1), rng.uniform(-1, 1)
        p = C.prim("ico", f"{prefix}_{i:02d}", col, subdivisions=2, radius=base_r, location=origin)
        p.parent = em; p.location = (0, 0, 0)
        d = p.modifiers.new("Lumps", "DISPLACE"); d.texture = tex; d.strength = base_r * 1.1; d.texture_coords = "OBJECT"
        C.assign(p, m)
        f = fract(f"frame*{s:.4f}+{ph:.4f}")
        C.drive(p, "location", 2, root, "steam", f"{rise}*{f}")
        cx = f"{spread}*{f}*({sx:.3f} + 0.4*sin(frame*0.07+{ph * 6:.3f}))"
        cy = f"{spread}*{f}*{sy:.3f}"
        if converge is not None:   # inner steam drifts toward the vent as it rises
            cx = f"({cx})*(1-{f}) + {converge[0]}*{f}"
            cy = f"({cy})*(1-{f}) + {converge[1]}*{f}"
        C.drive(p, "location", 0, root, "steam", cx)
        C.drive(p, "location", 1, root, "steam", cy)
        gate = "st" if extra_gate is None else "st*inn"
        vars_ = {"st": (root, "steam")}
        if extra_gate is not None:
            vars_["inn"] = (root, extra_gate)
        for k in range(3):
            C.drive_multi(p, "scale", k, vars_, f"max(0.001, {gate}*(0.5 + 2.2*{f}))")
        C.drive_multi(p, "color", 3, vars_, f"{gate}*0.85*(1-{f})*min(1, {f}*5)")
    return em

puff_group("STEAM_Vent", VENT, 16, 0.22, 0.05, 0.010, 0.020)
inner_origin = Vector((0, 0, POT_IN_BOTTOM + RICE_H + WATER_OVER))
puff_group("STEAM_Inner", inner_origin, 14, 0.30 - inner_origin.z, 0.07, 0.008, 0.024, extra_gate="inner",
           converge=(VENT.x, VENT.y))
root["science_note"] = "Stylised steam puffs (no volumetrics, Eevee-friendly). Visible steam is tiny water droplets; artistic."
C.stats(col)
C.save(C.ASSETS / "steam_fx.blend")

# ======================================================================
step("micro")
# micro_water_set.blend   (scale: 1 m in this set ~ 1 mm real; documented, not literal)
# ======================================================================
C.reset()
col = C.collection("ASSET_MicroWater")
root = C.empty("MICRO_Root", col, size=0.2)
C.prop(root, "boil", 1.0, "Bubble activity 0-1", 0.0, 1.0)
C.prop(root, "heat", 0.6, "Metal heat display 0..1 (0.6 = boiling plateau, 1 = hotter than boiling)", 0.0, 1.0)
M_METAL = C.principled("MAT_MICRO_PotMetal", (0.70, 0.70, 0.72), rough=0.30, metal=1.0)
M.spun_metal(M_METAL, ring_scale=3.0, strength=0.25)
mb = M_METAL.node_tree.nodes["Principled BSDF"]
mb.inputs["Emission Color"].default_value = (1.0, 0.35, 0.08, 1)
C.drive_socket(mb.inputs["Emission Strength"], root, "heat", "max(0, var-0.5)*3.0")
floor_ = C.prim("plane", "MICRO_PotBottom", col, size=6.0, location=(0, 0, 0))
sub = floor_.modifiers.new("Sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 8
for p_ in floor_.data.polygons: p_.use_smooth = True
pits = bpy.data.textures.new("TEX_MicroPits", "CLOUDS"); pits.noise_scale = 0.12; pits.noise_depth = 2   # smooth (voronoi read as pixel blocks)
dp = floor_.modifiers.new("Pits", "DISPLACE"); dp.texture = pits; dp.strength = 0.010; dp.mid_level = 0.5; dp.texture_coords = "OBJECT"
C.assign(floor_, M_METAL); floor_.parent = root
# watery surroundings: inside-facing tinted box (cheap stand-in for underwater depth)
m, nt, out = node_mat("MAT_MICRO_WaterDepth")
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
rmp = nt.nodes.new("ShaderNodeValToRGB"); cr = rmp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = (0.10, 0.32, 0.55, 1); cr.elements[1].position = 1.0; cr.elements[1].color = (0.55, 0.80, 0.95, 1)
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.2; mr.inputs["From Max"].default_value = 1.0
nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], rmp.inputs["Fac"])
em_ = nt.nodes.new("ShaderNodeEmission"); em_.inputs["Strength"].default_value = 1.0
nt.links.new(rmp.outputs["Color"], em_.inputs["Color"]); nt.links.new(em_.outputs["Emission"], out.inputs["Surface"])
box = C.prim("cube", "MICRO_WaterDepth", col, size=1.0, location=(0, 0, 0.7))
box.scale = (6, 6, 2.4)   # bottom at -0.5: no z-fight with the floor; C.apply_scale(box)
bpy.ops.object.select_all(action="DESELECT"); box.select_set(True); bpy.context.view_layer.objects.active = box
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode="OBJECT")
C.assign(box, m); box.parent = root
box.visible_shadow = False
# bubble shader: clear centre, bright fresnel rim
m, nt, out = node_mat("MAT_MICRO_Bubble")
m.surface_render_method = "BLENDED"
fr = nt.nodes.new("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = 0.2
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); gl = nt.nodes.new("ShaderNodeBsdfPrincipled")
gl.inputs["Base Color"].default_value = (0.9, 0.97, 1.0, 1); gl.inputs["Roughness"].default_value = 0.02
gl.inputs["Metallic"].default_value = 0.0; gl.inputs["Coat Weight"].default_value = 1.0
gl.inputs["Emission Color"].default_value = (0.85, 0.95, 1.0, 1); gl.inputs["Emission Strength"].default_value = 0.6
mx = nt.nodes.new("ShaderNodeMixShader")
fill = nt.nodes.new("ShaderNodeMapRange"); fill.inputs["To Min"].default_value = 0.22; fill.inputs["To Max"].default_value = 1.0
nt.links.new(fr.outputs["Fresnel"], fill.inputs["Value"])
nt.links.new(fill.outputs["Result"], mx.inputs["Fac"]); nt.links.new(tr.outputs["BSDF"], mx.inputs[1]); nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
rng = random.Random(55)
for i in range(18):
    x, y = rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)
    s, ph, R = rng.uniform(0.010, 0.020), rng.random(), rng.uniform(0.05, 0.11)
    site = C.prim("cyl", f"MICRO_Site_{i:02d}", col, vertices=16, radius=R * 0.35, depth=0.004, location=(x, y, 0.0))
    C.assign(site, M_METAL); site.parent = root
    bb = C.prim("sphere", f"MICRO_Bubble_{i:02d}", col, segments=32, ring_count=16, radius=R, location=(x, y, R))
    C.assign(bb, m); bb.parent = root
    f = fract(f"frame*{s:.4f}+{ph:.4f}")
    grow = f"min(1, {f}/0.45)"
    rise = f"max(0, ({f}-0.45)/0.55)"
    C.drive(bb, "location", 2, root, "boil", f"{R}*{grow} + 1.6*{rise}*{rise}")
    C.drive(bb, "location", 0, root, "boil", f"{x:.4f} + 0.05*{rise}*sin(frame*0.2+{ph * 6:.3f})")
    for k in range(3):
        C.drive(bb, "scale", k, root, "boil", f"max(0.001, var*(0.1 + 0.9*{grow})*(1 + 0.25*{rise}))")
for i in range(70):   # suspended specks give depth/parallax when the camera moves
    sp = C.prim("ico", f"MICRO_Speck_{i:02d}", col, subdivisions=1, radius=rng.uniform(0.003, 0.008),
                location=(rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0.1, 1.4)))
    C.assign(sp, C.principled("MAT_MICRO_Speck", (0.9, 0.95, 1.0), emit=(0.8, 0.9, 1.0), emit_strength=0.4) if i == 0
             else bpy.data.materials["MAT_MICRO_Speck"]); sp.parent = root
    ph = rng.random()
    C.drive(sp, "location", 2, root, "boil", f"{sp.location.z:.3f} + 0.03*sin(frame*0.03+{ph * 6:.3f})")
C.anchor("ANCHOR_MicroFocus", col, (0, 0, 0.12), root, 0.05)
root["science_note"] = ("Stylised magnified view (not to scale): vapour bubbles form on the hot pot bottom and rise. "
                        "Metal glow colour is an explanatory heat cue, not real incandescence (claim C1).")
C.stats(col)
C.save(C.ASSETS / "micro_water_set.blend")

# ======================================================================
step("grain_macro")
# rice_grain_macro_set.blend  (scale ~ x10)
# ======================================================================
C.reset()
col = C.collection("ASSET_GrainMacro")
root = C.empty("GRAIN_Root", col, size=0.05)
C.prop(root, "swell", 0.0, "0 = raw grain, 1 = cooked & swollen", 0.0, 1.0)
C.prop(root, "water_level", 1.0, "1 = grains submerged, 0 = water gone", 0.0, 1.0)
M_G = C.principled("MAT_GRAIN_Rice", (0.92, 0.90, 0.82), rough=0.6)
gb = M_G.node_tree.nodes["Principled BSDF"]
gb.inputs["Subsurface Radius"].default_value = (0.02, 0.02, 0.015)
C.drive_socket(gb.inputs["Subsurface Weight"], root, "swell", "0.1 + var*0.6")
C.drive_socket(gb.inputs["Roughness"], root, "swell", "0.6 - var*0.38")
M.moulded_plastic(M_G, peel_scale=90, peel_strength=0.15, rough_var=0.0)
gb.inputs["Roughness"].default_value = 0.6
rng = random.Random(7)
for i in range(9):
    bm = bmesh.new()
    rot = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 3, "Y")
    c = Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0.010 + rng.uniform(0, 0.006)))
    grain_bm(bm, Vector(), rot, length=0.064, width=0.021, thick=0.017)
    me = bpy.data.meshes.new(f"GRAIN_{i}"); bm.to_mesh(me); bm.free()
    g = bpy.data.objects.new(f"GRAIN_{i}", me); col.objects.link(g); g.location = c; g.parent = root
    for p in me.polygons: p.use_smooth = True
    sub = g.modifiers.new("Sub", "SUBSURF"); sub.levels = sub.render_levels = 2
    g.shape_key_add(name="Basis"); sk = g.shape_key_add(name="Swollen")
    for d in sk.data:
        d.co = Vector((d.co.x * 1.18, d.co.y * 1.45, d.co.z * 1.45))
    C.drive(sk, "value", None, root, "swell")
    C.assign(g, M_G)
pan = C.prim("plane", "GRAIN_PotFloor", col, size=2.0, location=(0, 0, 0))
C.assign(pan, C.principled("MAT_GRAIN_Floor", (0.7, 0.7, 0.72), rough=0.3, metal=1.0)); pan.parent = root
M.spun_metal(bpy.data.materials["MAT_GRAIN_Floor"], ring_scale=60, strength=0.15)
WM = C.principled("MAT_GRAIN_Water", (0.6, 0.82, 1.0), rough=0.03, alpha=0.3, coat=1.0, ior=1.33)
WM.surface_render_method = "BLENDED"
wv = C.prim("cube", "GRAIN_WaterVolume", col, size=1.0, location=(0, 0, 0))
wv.scale = (2.0, 2.0, 1.0); C.apply_scale(wv)
bm = bmesh.new(); bm.from_mesh(wv.data)
for v in bm.verts: v.co.z = 0.0 if v.co.z < 0 else 1.0
bm.to_mesh(wv.data); bm.free()
C.assign(wv, WM); wv.parent = root
C.drive(wv, "scale", 2, root, "water_level", "max(0.0005, 0.004 + var*0.040)")
C.drive(wv, "hide_render", None, root, "water_level", "var < 0.01")
C.anchor("ANCHOR_GrainFocus", col, (0, 0, 0.015), root, 0.02)
root["science_note"] = "Magnified, stylised grains (~x10). Swelling shows water moving into the rice (claim C2)."
C.stats(col)
C.save(C.ASSETS / "rice_grain_macro_set.blend")
print("PHASE4_EFFECTS_DONE")
