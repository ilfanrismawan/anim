"""Render preview + ekspor GLB. blender -b powerbank_boneka.blend -P render_preview.py -- [glb|semua|nama,nama]"""
import bpy, math, os, sys
from mathutils import Vector
OUT = os.path.dirname(os.path.abspath(__file__)); arg = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "semua"
sc = bpy.context.scene; root = bpy.data.objects["PB_Root"]; col = bpy.data.collections["PB_PowerBank"]
def setp(**k):
    for a, b in k.items(): root[a] = b
    root.update_tag(); sc.frame_set(sc.frame_current+1); bpy.context.view_layer.update()
if arg != "glb":
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 48; sc.eevee.use_raytracing = True
    sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = sc.render.resolution_y = 1000
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (1, .97, .94, 1); BG = w.node_tree.nodes['Background'].inputs[1]
    def area(loc, e, size, tgt=(0, 0, .045)):
        l = bpy.data.lights.new("a", 'AREA'); l.energy = e; l.size = size; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return l
    L = [area((-.25, -.3, .35), 1.5, .2), area((.35, -.2, .15), .5, .25), area((.2, .35, .3), 1.4, .2), area((-.3, .25, .15), .5, .15)]
    E = [l.energy for l in L]
    # latar melengkung tanpa garis horizon
    f = None
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.2, location=(0, 0, 1.2)); f = bpy.context.object
    for v in f.data.vertices: v.co.z = max(v.co.z, -1.2+.0) if (v.co.x**2+v.co.y**2)**.5 > .55 else -1.2
    f.data.shade_smooth(); f.visible_shadow = False
    m = bpy.data.materials.new("lantai"); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.62, .74, .66, 1); bs.inputs['Roughness'].default_value = .7; f.data.materials.append(m)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_start = .001; cam.data.lens = 82
    D = dict(warna=0, led=3, senter=0.0, kabel_1=0.0, kabel_2=0.0, kabel_3=0.0, kabel_4=0.0)
    V = {"01_depan": ((0, -.3, .06), (-.004, 0, .042), {}), "02_depan_34": ((.17, -.25, .12), (-.002, 0, .041), {}),
         "03_belakang": ((0, .3, .06), (-.004, 0, .042), {}), "04_belakang_34": ((-.12, .2, .17), (-.003, 0, .044), {}),
         "05_sisi_port": ((.3, -.04, .07), (0, 0, .042), {}), "06_kabel_ditarik": ((-.2, .42, .2), (0, .006, .078), dict(kabel_2=1.0)),
         "07_senter": ((-.1, -.32, .1), (0, 0, .05), dict(senter=1.0, led=4)), "08_closeup_boneka": ((.05, -.13, .06), (0, -.013, .037), {}),
         "09_closeup_konektor": ((-.03, .13, .06), (-.004, .013, .026), {}),
         "10_putih": ((.17, -.25, .12), (-.002, 0, .041), dict(warna=1)), "11_hitam": ((.17, -.25, .12), (-.002, 0, .041), dict(warna=2)), "12_ungu": ((.17, -.25, .12), (-.002, 0, .041), dict(warna=3))}
    for n, (p, t, k) in V.items():
        if arg != "semua" and n[:2] not in arg.split(","): continue
        setp(**{**D, **k}); dim = .25 if k.get("senter") else 1; BG.default_value = .5*dim
        for l, e in zip(L, E): l.energy = e*dim*.75
        cam.location = p; cam.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, "previews", n+".png"); bpy.ops.render.render(write_still=True)
if arg in ("glb", "semua"):
    # driver/node campuran tidak didukung glTF: tulis nilai polos per warna, kaca memakai transmission
    names = {1: "putih", 2: "hitam", 3: "ungu", 0: "pink"}
    g = bpy.data.materials["PB_KacaBening"]; g.node_tree.nodes.clear()
    o = g.node_tree.nodes.new('ShaderNodeOutputMaterial'); p = g.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); g.node_tree.links.new(p.outputs[0], o.inputs[0])
    p.inputs['Transmission Weight'].default_value = 1; p.inputs['Roughness'].default_value = .03
    cols = {}
    for mn in ("PB_Shell", "PB_KabelSilikon"):
        nt = bpy.data.materials[mn].node_tree; ms = sorted((x for x in nt.nodes if x.type == 'MIX'), key=lambda x: x.location.x)
        pick = lambda n, s: tuple([q for q in n.inputs if q.name == s and q.type == 'RGBA'][0].default_value)
        cols[mn] = [pick(ms[0], 'A')]+[pick(x, 'B') for x in ms]
        b = nt.nodes['Principled BSDF']; nt.links.remove(b.inputs['Base Color'].links[0])
    for c, nm in names.items():
        setp(warna=c, led=3, senter=0.0, kabel_1=0.0, kabel_2=0.0, kabel_3=0.0, kabel_4=0.0)
        for mn, cc in cols.items(): bpy.data.materials[mn].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = cc[c]
        bpy.ops.object.select_all(action='DESELECT')
        for ob in col.objects:
            if ob.type != 'LIGHT' and 'Pendar' not in ob.name: ob.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "powerbank_boneka_%s.glb" % nm), use_selection=True, export_format='GLB', export_animations=False)
