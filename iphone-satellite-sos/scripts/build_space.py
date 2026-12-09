"""Asset: stylized Earth + generic satellite -> assets/space_set.blend

Run: blender -b --python scripts/build_space.py
Collections:
  SPACE_Earth      ocean sphere (procedural generic land far from SE Asia), hand-drawn low-poly SE Asia/Australia
                   land pieces (Indonesia recognisable), clouds, atmosphere rim
  SPACE_Satellite  generic satellite (no real operator design), SAT_Root at origin, ~4 units wide
  SPACE_Light      sun lamp + world 'SPACE_World' (black + stars)
Controls on SPACE_Root:
  earth_spin   degrees around Earth axis (Z)
  orbit_deg    position of SAT_Orbit on its circular path
  panel_deploy 0 folded -> 1 solar wings open
  cloud_amount 0..1
Anchors: ANCHOR_Indonesia (surface, ~118E 2S), ANCHOR_HikerLocation (surface, generic land, 105W 38N),
         SAT_Orbit (satellite parent on orbit path), CAM_Target_Earth.
Scale: Earth radius 10 units; satellite size and orbit height are NOT to scale (illustrative).
Coastlines are hand-simplified for recognition, not geographic accuracy.
"""
import math, random, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_lib import *

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
reset(); preview_scene_settings()
RE = 10.0
c_e = new_collection("SPACE_Earth"); c_s = new_collection("SPACE_Satellite"); c_l = new_collection("SPACE_Light")
root = empty("SPACE_Root", (0, 0, 0), c_e, size=2, kind="ARROWS")
control(root, "earth_spin", 0.0, -720, 720, "Earth rotation in degrees")
control(root, "orbit_deg", 0.0, -720, 720, "Satellite position along orbit (degrees)")
control(root, "panel_deploy", 1.0, 0, 1, "Solar wings: 0 folded, 1 open")
control(root, "cloud_amount", 0.6, 0, 1, "Cloud coverage")
earth = empty("EARTH_Root", (0, 0, 0), c_e, root, 3)
d = earth.driver_add("rotation_euler", 2).driver
d.type = "SCRIPTED"
v = d.variables.new(); v.name = "s"; v.targets[0].id = root; v.targets[0].data_path = '["earth_spin"]'
d.expression = "s*0.0174533"


def ll(lon, lat, r=RE):
    lo, la = math.radians(lon), math.radians(lat)
    return Vector((r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)))


HIKER = (-105.0, 38.0)
INDO = (118.0, -2.0)

# ---------- ocean + generic land shader ----------
ocean = bpy.data.materials.new("EARTH_Mat_Ocean"); ocean.use_nodes = True
nt = ocean.node_tree; b = bsdf(ocean); b.inputs["Roughness"].default_value = 0.35
tc = nt.nodes.new("ShaderNodeTexCoord")
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.22; nz.inputs["Detail"].default_value = 3.0
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
# mask out SE Asia/Australia box (hand-made land there) and force land around the hiker
def dist_node(target, radius):
    vec = nt.nodes.new("ShaderNodeVectorMath"); vec.operation = "DISTANCE"; vec.inputs[1].default_value = target
    nt.links.new(tc.outputs["Object"], vec.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = radius, radius * 0.4
    nt.links.new(vec.outputs["Value"], mr.inputs["Value"]); return mr
sea_mask = dist_node(ll(125, -10), 7.5)   # 1 near SE Asia -> no procedural land
hiker_land = dist_node(ll(*HIKER), 2.2)    # 1 near hiker -> land
sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
nt.links.new(nz.outputs["Fac"], sub.inputs[0]); nt.links.new(sea_mask.outputs[0], sub.inputs[1])
addh = nt.nodes.new("ShaderNodeMath"); addh.operation = "ADD"; nt.links.new(sub.outputs[0], addh.inputs[0]); nt.links.new(hiker_land.outputs[0], addh.inputs[1])
land = nt.nodes.new("ShaderNodeMath"); land.operation = "GREATER_THAN"; land.inputs[1].default_value = 0.56
nt.links.new(addh.outputs[0], land.inputs[0])
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
mix.inputs[6].default_value = (0.03, 0.17, 0.42, 1); mix.inputs[7].default_value = (0.24, 0.45, 0.20, 1)
nt.links.new(land.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
mr2 = nt.nodes.new("ShaderNodeMapRange"); mr2.inputs["To Min"].default_value, mr2.inputs["To Max"].default_value = 0.3, 0.9
nt.links.new(land.outputs[0], mr2.inputs["Value"]); nt.links.new(mr2.outputs[0], b.inputs["Roughness"])
oc = uv_sphere("EARTH_Ocean", RE, (0, 0, 0), c_e, ocean, earth, seg=96, rings=48)

# ---------- hand-made land (lon, lat) ----------
POLYS = {
 "Sumatra": [(95.3,5.6),(97.5,5.2),(100.3,2.3),(103.8,-1.0),(106.0,-3.2),(105.8,-5.8),(104.5,-5.9),(102.3,-4.0),(100.4,-1.0),(98.6,1.7),(97.2,3.0)],
 "Java": [(105.2,-6.8),(106.0,-6.0),(108.3,-6.3),(110.4,-6.9),(112.6,-6.9),(114.4,-7.7),(114.5,-8.7),(112.0,-8.3),(109.0,-7.8),(106.4,-7.4)],
 "Kalimantan": [(109.0,1.5),(109.6,-1.0),(110.2,-2.9),(114.5,-4.1),(116.0,-3.5),(116.6,-1.5),(117.8,0.9),(119.0,0.9),(117.9,4.2),(119.2,5.3),(117.2,7.0),(116.0,6.0),(113.8,4.3),(111.2,2.4),(109.6,2.0)],
 "Sulawesi": [(119.4,-5.5),(120.4,-5.6),(120.4,-2.8),(121.5,-4.6),(123.0,-4.8),(122.0,-3.2),(121.3,-1.9),(123.3,-1.0),(122.9,-0.4),(121.0,-0.8),(120.6,0.4),(123.0,0.9),(125.0,1.5),(124.3,0.4),(120.8,1.3),(120.0,0.6),(119.6,-0.6),(118.8,-2.7)],
 "Papua": [(131.0,-1.0),(132.5,-0.4),(134.0,-0.9),(135.5,-3.3),(138.0,-1.6),(141.0,-2.6),(144.5,-3.8),(147.5,-6.0),(150.5,-10.5),(147.0,-10.2),(143.5,-9.0),(141.0,-9.1),(139.0,-8.1),(137.8,-5.3),(135.0,-4.4),(133.0,-4.0),(132.0,-2.8)],
 "Mainland": [(92,22),(97,16),(98.5,10),(100.3,6.5),(101.0,3.0),(103.5,1.3),(104.2,1.4),(103.4,4.5),(102.0,6.2),(100.5,12.5),(102.5,12.2),(105.0,8.6),(106.8,10.4),(109.2,12.0),(108.8,15.4),(106.5,18.5),(108.0,21.5),(110,21.5),(117,23.5),(122,31),(122,40),(110,45),(90,45),(80,28)],
 "Australia": [(113.5,-22),(114.2,-26),(115,-34),(118,-35),(123,-34),(129,-31.5),(131,-31.5),(135,-34.7),(138,-35.5),(140,-38),(146,-39),(150,-37.5),(153,-31),(153.5,-25),(150,-22),(146,-19),(145.5,-15),(142.5,-10.7),(141.5,-13.5),(141.5,-17),(140,-17.6),(136.8,-15.8),(137,-12.2),(132.6,-11.5),(130,-13),(129.4,-15),(126.5,-14),(122.3,-17),(121,-19.6),(116.8,-20.6)],
}
ELL = {"Bali": (115.2,-8.4,0.45,0.22,0), "Lombok": (116.3,-8.6,0.35,0.3,0), "Sumbawa": (117.9,-8.6,1.0,0.32,0),
       "Flores": (121.0,-8.6,1.6,0.3,-5), "Sumba": (120.0,-9.7,0.6,0.25,0), "Timor": (125.0,-9.3,1.8,0.38,30),
       "Halmahera": (128.0,1.0,0.6,1.0,0), "Seram": (129.5,-3.1,1.6,0.32,0), "Buru": (126.6,-3.4,0.5,0.4,0),
       "Luzon": (121.0,16.0,1.2,2.6,10), "Mindanao": (125.0,7.5,1.8,1.5,0), "Visayas": (123.5,11.0,1.4,0.8,20),
       "Bangka": (106.1,-2.2,0.6,0.35,-30)}
for k, (lo, la, rx, ry, rot) in ELL.items():
    a = math.radians(rot)
    POLYS[k] = [(lo + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
                 la + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a)) for t in (2 * math.pi * i / 12 for i in range(12))]

INDONESIA = {"Sumatra","Java","Kalimantan","Sulawesi","Papua","Bali","Lombok","Sumbawa","Flores","Sumba","Timor","Halmahera","Seram","Buru","Bangka"}
m_land = material("EARTH_Mat_Land", (0.24, 0.45, 0.20), rough=0.85)
m_land_id = material("EARTH_Mat_LandIndonesia", (0.30, 0.55, 0.22), rough=0.85)  # same family, slightly brighter: no political claim
for name, pts in POLYS.items():
    bm = bmesh.new()
    vs = [bm.verts.new((lo, la, 0)) for lo, la in pts]
    f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f])
    for _ in range(2):
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    top = [v for v in bm.verts]
    for vv in top:
        p = ll(vv.co.x, vv.co.y, RE * 1.004); vv.co = p
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for g in ext["geom"]:
        if isinstance(g, bmesh.types.BMVert):
            g.co = g.co * (RE * 0.995 / g.co.length)
    ob = finish(f"EARTH_Land_{name}", bm, c_e, m_land_id if name in INDONESIA else m_land, earth)
    flat_shade(ob)

# ---------- clouds + atmosphere ----------
cl = bpy.data.materials.new("EARTH_Mat_Clouds"); cl.use_nodes = True
n2 = cl.node_tree; out = n2.nodes["Material Output"]; pb = bsdf(cl)
pb.inputs["Base Color"].default_value = (1, 1, 1, 1)
tc2 = n2.nodes.new("ShaderNodeTexCoord"); cn = n2.nodes.new("ShaderNodeTexNoise"); cn.inputs["Scale"].default_value = 0.5; cn.inputs["Detail"].default_value = 6
n2.links.new(tc2.outputs["Object"], cn.inputs["Vector"])
cr = n2.nodes.new("ShaderNodeMapRange"); cr.name = "CloudRange"
n2.links.new(cn.outputs["Fac"], cr.inputs["Value"]); cr.inputs["From Max"].default_value = 0.68
n2.links.new(cr.outputs[0], pb.inputs["Alpha"])
drive_curve(n2, 'nodes["CloudRange"].inputs[1].default_value', root, "cloud_amount", [(0, 0.75), (1, 0.48)])
uv_sphere("EARTH_Clouds", RE * 1.012, (0, 0, 0), c_e, cl, earth, seg=96, rings=48)
at = bpy.data.materials.new("EARTH_Mat_Atmosphere"); at.use_nodes = True
n3 = at.node_tree; n3.nodes.remove(bsdf(at)); o3 = n3.nodes["Material Output"]
lw = n3.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
em = n3.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.6, 1.0, 1); em.inputs["Strength"].default_value = 2.5
tr = n3.nodes.new("ShaderNodeBsdfTransparent"); mx = n3.nodes.new("ShaderNodeMixShader")
pw = n3.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.5
n3.links.new(lw.outputs["Facing"], pw.inputs[0]); n3.links.new(pw.outputs[0], mx.inputs[0])
n3.links.new(tr.outputs[0], mx.inputs[1]); n3.links.new(em.outputs[0], mx.inputs[2]); n3.links.new(mx.outputs[0], o3.inputs["Surface"])
for m in (cl, at):
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
uv_sphere("EARTH_Atmosphere", RE * 1.035, (0, 0, 0), c_e, at, root, seg=96, rings=48)

for name, (lo, la) in (("ANCHOR_Indonesia", INDO), ("ANCHOR_HikerLocation", HIKER)):
    e = empty(name, ll(lo, la, RE * 1.005), c_e, earth, 0.3, "SINGLE_ARROW")
    e.rotation_euler = Vector((0, 0, 1)).rotation_difference(ll(lo, la).normalized()).to_euler()
empty("CAM_Target_Earth", (0, 0, 0), c_e, root, 1.0, "SPHERE")

# ---------- satellite (generic) ----------
orbit_pivot = empty("SAT_OrbitPivot", (0, 0, 0), c_s, root, 1.0)
orbit_pivot.rotation_euler = (math.radians(52), 0, 0)  # tilted orbital plane (illustrative)
d = orbit_pivot.driver_add("rotation_euler", 2).driver
d.type = "SCRIPTED"; v = d.variables.new(); v.name = "o"; v.targets[0].id = root; v.targets[0].data_path = '["orbit_deg"]'
d.expression = "o*0.0174533"
sat_orbit = empty("SAT_Orbit", (RE * 1.45, 0, 0), c_s, orbit_pivot, 0.5, "ARROWS")
sat_orbit["note"] = "Illustrative orbit radius; not to scale."
sr = empty("SAT_Root", (0, 0, 0), c_s, sat_orbit, 0.6, "ARROWS")
sr.scale = (0.18, 0.18, 0.18)  # satellite ~0.7 units across in Earth scene; enormous vs reality (illustrative)
m_foil = material("SAT_Mat_Foil", (0.90, 0.66, 0.25), metallic=0.45, rough=0.45)
m_body = material("SAT_Mat_Body", (0.82, 0.83, 0.86), metallic=0.4, rough=0.35)
m_cell = material("SAT_Mat_Cell", (0.05, 0.10, 0.30), metallic=0.6, rough=0.2)
m_frame = material("SAT_Mat_Frame", (0.7, 0.72, 0.75), metallic=0.8, rough=0.3)
m_dark = material("SAT_Mat_Dark", (0.08, 0.08, 0.09), rough=0.5)
m_led = glow("SAT_Mat_Led", (0.3, 1.0, 0.5), 6.0)
box("SAT_Bus", (1.2, 1.0, 1.4), (0, 0, 0), c_s, m_foil, sr, bevel=0.04)
box("SAT_BusTop", (1.25, 1.05, 0.12), (0, 0, 0.76), c_s, m_body, sr, bevel=0.02)
cylinder("SAT_Thruster", 0.18, 0.25, (0, 0, -0.82), c_s, m_dark, sr, segments=16)
# dish facing Earth (-X in SAT_Root space points toward Earth when SAT_Orbit sits on +X of pivot)
bm = bmesh.new()
for ring in range(7):
    r = 0.55 * ring / 6
    for s in range(24):
        a = 2 * math.pi * s / 24
        bm.verts.new((-(0.75 + 0.5 * (r / 0.55) ** 2 * 0.4) if ring else -0.75, r * math.cos(a), r * math.sin(a)))
bm.verts.ensure_lookup_table()
for ring in range(6):
    for s in range(24):
        a0, a1 = ring * 24 + s, ring * 24 + (s + 1) % 24
        b0, b1 = (ring + 1) * 24 + s, (ring + 1) * 24 + (s + 1) % 24
        try:
            bm.faces.new((bm.verts[a0], bm.verts[a1], bm.verts[b1], bm.verts[b0]))
        except ValueError:
            pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
dish = finish("SAT_Dish", bm, c_s, m_body, sr, smooth=True)
sol = dish.modifiers.new("Solid", "SOLIDIFY"); sol.thickness = 0.03
cylinder("SAT_DishFeed", 0.03, 0.4, (-1.05, 0, 0), c_s, m_frame, sr, axis="X", segments=8)
for k, (y, z) in enumerate(((0.3, 0.55), (-0.35, 0.55))):
    cylinder(f"SAT_Antenna_{k}", 0.015, 0.7, (0.3, y, z + 0.35), c_s, m_frame, sr, segments=6)
cylinder("SAT_Led", 0.04, 0.02, (0.61, 0.3, 0.5), c_s, m_led, sr, axis="X", segments=8)
for side in (1, -1):
    hinge = empty(f"SAT_WingHinge_{'L' if side > 0 else 'R'}", (0, 0.52 * side, 0), c_s, sr, 0.2)
    drive_curve(hinge, "rotation_euler", root, "panel_deploy", [(0, math.radians(90) * side), (1, 0)], index=0)
    cylinder(f"SAT_Boom_{side}", 0.03, 0.5, (0, 0.25 * side, 0), c_s, m_frame, hinge, axis="Y", segments=8)
    for p in range(3):
        yy = (0.6 + p * 1.05) * side
        box(f"SAT_Panel_{side}_{p}", (1.0, 1.0, 0.03), (0, yy, 0), c_s, m_frame, hinge)
        box(f"SAT_PanelCells_{side}_{p}", (0.92, 0.92, 0.04), (0, yy, 0), c_s, m_cell, hinge)
        for g in range(1, 4):
            box(f"SAT_PanelGrid_{side}_{p}_{g}", (0.92, 0.012, 0.045), (0, yy - 0.46 + g * 0.23, 0), c_s, m_frame, hinge)
# point satellite dish toward Earth center: SAT_Orbit -X already points inward

# ---------- lighting + world ----------
sun_d = bpy.data.lights.new("SPACE_Sun", "SUN"); sun_d.energy = 5.0; sun_d.angle = math.radians(0.6)
sun = bpy.data.objects.new("SPACE_Sun", sun_d); sun.rotation_euler = Vector((0, 0, 1)).rotation_difference(ll(85, 25).normalized()).to_euler(); c_l.objects.link(sun)
sun["note"] = "Lights the Indonesia side; for the hiker shot set earth_spin ~ 190 so ANCHOR_HikerLocation turns into daylight."
w = bpy.data.worlds.new("SPACE_World"); w.use_nodes = True; bpy.context.scene.world = w
wn = w.node_tree; bg = wn.nodes["Background"]
tc3 = wn.nodes.new("ShaderNodeTexCoord"); vor = wn.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 500
wn.links.new(tc3.outputs["Generated"], vor.inputs["Vector"])
mr = wn.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.03, 0.0
mr.inputs["To Max"].default_value = 2.0
wn.links.new(vor.outputs["Distance"], mr.inputs["Value"]); wn.links.new(mr.outputs[0], bg.inputs["Strength"])
bg.inputs["Color"].default_value = (0.8, 0.85, 1, 1)
# camera sees black + stars; everything else gets a faint ambient so shadows are not pure black
amb = wn.nodes.new("ShaderNodeBackground"); amb.inputs["Color"].default_value = (0.35, 0.40, 0.55, 1); amb.inputs["Strength"].default_value = 0.35
lp = wn.nodes.new("ShaderNodeLightPath"); ms = wn.nodes.new("ShaderNodeMixShader")
wn.links.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); wn.links.new(amb.outputs[0], ms.inputs[1]); wn.links.new(bg.outputs[0], ms.inputs[2])
wn.links.new(ms.outputs[0], wn.nodes["World Output"].inputs["Surface"])
bpy.context.scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items] else "Standard"

# ---------- preview cams ----------
c_prev = new_collection("PREVIEW_Space")
root["orbit_deg"] = 20.0
def cam(name, loc, tgt, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 1000; cd.clip_start = 0.01
    o = bpy.data.objects.new(name, cd); o.location = loc; c_prev.objects.link(o)
    t = tgt if isinstance(tgt, bpy.types.Object) else empty(name + "_T", tgt, c_prev, size=0.2)
    k = o.constraints.new("TRACK_TO"); k.target = t; k.track_axis, k.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    return o
cam("PREVIEW_CAM_Indonesia", ll(INDO[0], INDO[1], RE * 2.6) + Vector((0, 0, 1.0)), ll(INDO[0], INDO[1]) * 0.6, 40)
cam("PREVIEW_CAM_SatFront", (0, 0, 0), sr, 50).parent = sat_orbit
bpy.data.objects["PREVIEW_CAM_SatFront"].location = (2.2, -0.4, 0.3)
cam("PREVIEW_CAM_Limb", ll(60, 0, RE * 1.6) + Vector((0, 0, 1.5)), ll(60, 0, RE * 1.0) + Vector((0, 0, 4)), 24)
satcam = cam("PREVIEW_CAM_SatClose", (0, 0, 0), sr, 50)
satcam.parent = sat_orbit; satcam.location = (1.0, 1.6, 0.6)
bpy.context.scene.camera = bpy.data.objects["PREVIEW_CAM_Indonesia"]
save(ASSETS / "space_set.blend")
