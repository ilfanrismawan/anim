"""Asset: mountain set + sky -> assets/env_mountain.blend

Run: blender -b --python scripts/build_env_mountain.py
Collections (append these, not PREVIEW_*):
  ENV_Mountain   terrain (flat clearing at origin), distant ranges, rocks, boulder, pine forest (instances)
  ENV_Sky        sun lamp + world 'ENV_World_Sky'; SKY_SatellitePoint (tiny emissive dot high in the sky)
  ENV_PineSource hidden source pine (instanced)
Controls on ENV_Root:
  dusk      0 = golden late afternoon, 1 = night (sky colours, sun, stars)
  sat_glow  brightness of SKY_SatellitePoint (0 hides it)
Anchors: ANCHOR_HikerSpot (origin of clearing, ground level), ANCHOR_Boulder, ANCHOR_RidgeView, ANCHOR_ClearingCenter
Units metres, Z up, +Y = towards the main ridge. Illustrative landscape, not a real location.
"""
import math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, noise
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_lib import *

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"; ASSETS.mkdir(exist_ok=True)
reset()
preview_scene_settings()
c_env = new_collection("ENV_Mountain")
c_sky = new_collection("ENV_Sky")
c_src = new_collection("ENV_PineSource")
root = empty("ENV_Root", (0, 0, 0), c_env, size=1.0, kind="ARROWS")
control(root, "dusk", 0.0, 0.0, 1.0, "0 golden afternoon -> 1 night")
control(root, "sat_glow", 0.0, 0.0, 50.0, "Emission of the satellite dot in the sky")

R = random.Random(42)


def height(x, y):
    # main ridge behind (+Y), gentle slope down in front (-Y), flat clearing radius ~7 m at origin
    ridge = 48.0 * math.exp(-((y - 55.0) ** 2) / 420.0) * (0.65 + 0.35 * math.cos(x / 19.0))
    peak = 30.0 * math.exp(-((x - 18.0) ** 2 + (y - 48.0) ** 2) / 300.0)
    side = 16.0 * math.exp(-((x + 42.0) ** 2 + (y - 12.0) ** 2) / 300.0) + 12.0 * math.exp(-((x - 40.0) ** 2 + (y - 8.0) ** 2) / 260.0)
    slope = -0.42 * max(0.0, -y - 4.0) + 0.06 * max(0.0, y)
    n = noise.noise(Vector((x * 0.06, y * 0.06, 3.1))) * 2.2 + noise.noise(Vector((x * 0.2, y * 0.2, 7.7))) * 0.5
    h = ridge + peak + side + slope + n
    r = math.hypot(x, y)
    w = min(1.0, max(0.0, (r - 6.0) / 7.0))
    w = w * w * (3 - 2 * w)
    return h * w


# ---------- terrain ----------
bm = bmesh.new()
N, S = 140, 160.0
grid = [[bm.verts.new((-S / 2 + S * i / N, -S / 2 + 30 + S * j / N, 0)) for j in range(N + 1)] for i in range(N + 1)]
for i in range(N + 1):
    for j in range(N + 1):
        v = grid[i][j]
        v.co.x += R.uniform(-0.25, 0.25)
        v.co.y += R.uniform(-0.25, 0.25)
        v.co.z = height(v.co.x, v.co.y)
for i in range(N):
    for j in range(N):
        a, b, cc, d = grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]
        bm.faces.new((a, b, cc)); bm.faces.new((a, cc, d))

m_ter = bpy.data.materials.new("ENV_Mat_Terrain"); m_ter.use_nodes = True
nt = m_ter.node_tree; b = bsdf(m_ter)
geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(geo.outputs["Normal"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.72, (0.30, 0.26, 0.22, 1)
ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.86, (0.22, 0.40, 0.14, 1)
nt.links.new(ramp.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95
terrain = finish("ENV_Terrain", bm, c_env, m_ter, root)
flat_shade(terrain)

# path in the clearing (lighter dirt disc)
m_dirt = material("ENV_Mat_Dirt", (0.52, 0.44, 0.33), rough=0.95)
dp = disc_membrane("ENV_ClearingDirt", 5.0, (0, 0, 0.02), c_env, m_dirt, root, rings=6, segments=24)
flat_shade(dp)

# ---------- distant ranges (haze) ----------
m_far = material("ENV_Mat_FarRange", (0.42, 0.47, 0.62), rough=1.0)
m_far2 = material("ENV_Mat_FarRange2", (0.55, 0.58, 0.72), rough=1.0)
for k in range(9):
    ang = math.radians(-70 + k * 140 / 8)
    dist = 260 + R.uniform(-30, 60)
    pos = (dist * math.sin(ang), dist * math.cos(ang), -5)
    o = ico(f"ENV_FarPeak_{k:02d}", 1.0, pos, c_env, m_far if k % 2 else m_far2, root, subdiv=1, jitter=0.15, seed=k,
            scale=(R.uniform(70, 110), R.uniform(40, 70), R.uniform(45, 85)))
    flat_shade(o)

# ---------- rocks + boulder ----------
m_rock = material("ENV_Mat_Rock", (0.45, 0.43, 0.41), rough=0.9)
boulder = ico("ENV_Boulder", 1.0, (2.4, 1.6, 0.55), c_env, m_rock, root, subdiv=1, jitter=0.12, seed=3, scale=(1.3, 1.0, 0.75))
flat_shade(boulder)
for k in range(40):
    x, y = R.uniform(-60, 60), R.uniform(-40, 70)
    if math.hypot(x, y) < 6:
        continue
    s = R.uniform(0.2, 1.1)
    o = ico(f"ENV_Rock_{k:02d}", s, (x, y, height(x, y) + 0.1 * s), c_env, m_rock, root, subdiv=1, jitter=0.2, seed=100 + k, scale=(1, 0.8, 0.6))
    flat_shade(o)

# ---------- pine source + scatter ----------
m_pine = material("ENV_Mat_Pine", (0.12, 0.30, 0.16), rough=0.9)
m_pine2 = material("ENV_Mat_PineLight", (0.18, 0.40, 0.20), rough=0.9)
m_trunk = material("ENV_Mat_Trunk", (0.30, 0.20, 0.13), rough=0.9)
src_root = empty("ENV_PineSrc_Root", (0, 0, 0), c_src, size=0.5)
cylinder("ENV_PineSrc_Trunk", 0.12, 1.0, (0, 0, 0.5), c_src, m_trunk, src_root, segments=6)
for k, (r1, z, h) in enumerate(((1.4, 1.6, 2.0), (1.1, 2.7, 1.8), (0.75, 3.7, 1.6))):
    o = cone(f"ENV_PineSrc_Tier{k}", r1, 0.0, h, (0, 0, z), c_src, m_pine if k % 2 == 0 else m_pine2, src_root, segments=7)
    flat_shade(o)
bpy.context.view_layer.layer_collection.children["ENV_PineSource"].exclude = True
forest = empty("ENV_Forest", (0, 0, 0), c_env, root, 1.0)
count = 0
for k in range(900):
    x, y = R.uniform(-75, 75), R.uniform(-45, 95)
    r = math.hypot(x, y)
    if r < 11 or (r < 18 and y < 0 and abs(x) < 8):  # keep clearing + foreground view open
        continue
    z = height(x, y)
    if z > 26 or z < -40:  # tree line
        continue
    e = bpy.data.objects.new(f"ENV_Pine_{count:03d}", None)
    e.instance_type, e.instance_collection = "COLLECTION", c_src
    s = R.uniform(0.7, 1.5)
    e.location, e.scale, e.rotation_euler = (x, y, z - 0.1), (s, s, s * R.uniform(0.9, 1.25)), (0, 0, R.uniform(0, 6.28))
    e.parent = forest
    c_env.objects.link(e)
    count += 1
forest["pine_count"] = count

# ---------- anchors ----------
empty("ANCHOR_HikerSpot", (0, 0, 0), c_env, root, 0.5, "SINGLE_ARROW")
empty("ANCHOR_ClearingCenter", (0, 0, 0), c_env, root, 0.5)
empty("ANCHOR_Boulder", (2.4, 1.6, 1.0), c_env, root, 0.5)
empty("ANCHOR_RidgeView", (0, -18, 6), c_env, root, 0.5)

# ---------- sky ----------
sun_d = bpy.data.lights.new("ENV_Sun", "SUN")
sun_d.angle = math.radians(3)
sun = bpy.data.objects.new("ENV_Sun", sun_d)
sun.rotation_euler = (math.radians(68), 0, math.radians(215))
c_sky.objects.link(sun); sun.parent = root
drive_curve(sun_d, "energy", root, "dusk", [(0, 4.5), (0.6, 0.8), (1, 0.1)])
for i, (day, night) in enumerate(zip((1.0, 0.78, 0.55), (0.55, 0.65, 1.0))):
    drive_curve(sun_d, "color", root, "dusk", [(0, day), (1, night)], index=i)

w = bpy.data.worlds.new("ENV_World_Sky"); w.use_nodes = True
bpy.context.scene.world = w
wn = w.node_tree; bg = wn.nodes["Background"]
tc = wn.nodes.new("ShaderNodeTexCoord"); sp = wn.nodes.new("ShaderNodeSeparateXYZ")
wn.links.new(tc.outputs["Generated"], sp.inputs[0])
def grad(name, cols):
    r = wn.nodes.new("ShaderNodeValToRGB"); r.name = name
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.5, (*cols[0], 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 0.75, (*cols[1], 1)
    wn.links.new(sp.outputs["Z"], r.inputs[0]); return r
g_day = grad("SkyDay", ((1.0, 0.62, 0.38), (0.30, 0.48, 0.80)))
g_night = grad("SkyNight", ((0.10, 0.10, 0.22), (0.01, 0.015, 0.05)))
mix = wn.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.name = "SkyMix"
wn.links.new(g_day.outputs[0], mix.inputs[6]); wn.links.new(g_night.outputs[0], mix.inputs[7])
# stars: voronoi points, only up high, scaled by dusk
vor = wn.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 420
wn.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
st = wn.nodes.new("ShaderNodeMapRange"); st.inputs["From Min"].default_value, st.inputs["From Max"].default_value = 0.035, 0.0
wn.links.new(vor.outputs["Distance"], st.inputs["Value"])
hi = wn.nodes.new("ShaderNodeMath"); hi.operation = "GREATER_THAN"; hi.inputs[1].default_value = 0.56
wn.links.new(sp.outputs["Z"], hi.inputs[0])
m1 = wn.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; wn.links.new(st.outputs[0], m1.inputs[0]); wn.links.new(hi.outputs[0], m1.inputs[1])
m2 = wn.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.name = "StarAmount"; wn.links.new(m1.outputs[0], m2.inputs[0])
add = wn.nodes.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"; add.inputs[0].default_value = 1.0
wn.links.new(mix.outputs[2], add.inputs[6]); wn.links.new(m2.outputs[0], add.inputs[7])
wn.links.new(add.outputs[2], bg.inputs["Color"])
drive(wn, 'nodes["SkyMix"].inputs[0].default_value', root, "dusk")
drive(wn, 'nodes["StarAmount"].inputs[1].default_value', root, "dusk", offset=-1.0, gain=4.0)
drive_curve(wn, 'nodes["Background"].inputs[1].default_value', root, "dusk", [(0, 0.45), (1, 0.35)])

m_sat = glow("ENV_Mat_SatPoint", (0.95, 0.97, 1.0), 0.0)
sp_ob = uv_sphere("SKY_SatellitePoint", 0.9, (35, 140, 210), c_sky, m_sat, root, seg=12, rings=6)
drive_bsdf(m_sat, "Emission Strength", root, "sat_glow")
sp_ob["note"] = "Illustrative dot. A real satellite is far higher and not visible like this; distance not to scale."

# ---------- preview cameras (PREVIEW collection, not for production) ----------
c_prev = new_collection("PREVIEW_Env")
for name, loc, tgt, lens in (("PREVIEW_CAM_Wide", (6, -26, 7), (0, 25, 16), 24),
                             ("PREVIEW_CAM_Clearing", (0, -9, 2.2), (0, 0, 1.0), 35),
                             ("PREVIEW_CAM_LowSky", (0.5, -1.5, 0.4), (0, 30, 45), 20),
                             ("PREVIEW_CAM_Top", (0, 0, 40), (0, 0, 0), 30)):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 3000
    cam = bpy.data.objects.new(name, cd); cam.location = loc
    t = empty(name + "_Target", tgt, c_prev, size=0.3)
    con = cam.constraints.new("TRACK_TO"); con.target = t; con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    c_prev.objects.link(cam)
bpy.context.scene.camera = bpy.data.objects["PREVIEW_CAM_Wide"]
bpy.context.scene["asset_note"] = "Illustrative landscape; not a real location. Pines are instances of ENV_PineSource."
save(ASSETS / "env_mountain.blend")
