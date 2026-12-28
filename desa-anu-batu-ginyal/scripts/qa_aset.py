"""QA aset: -- <blend> <out.png> <cam x,y,z> <target x,y,z> <lens> [preset,preset] [grid]"""
import sys, bpy, math
from mathutils import Vector as V
a = sys.argv[sys.argv.index("--") + 1:]
out, loc, tgt, lens = a[0], V(eval(a[1])), V(eval(a[2])), float(a[3])
pre = a[4].split(",") if len(a) > 4 else []
sc = bpy.context.scene
for o in bpy.data.objects:
    if "preset" in o: o.hide_render = o["preset"] not in pre
if "grid" in pre:
    rs = [o for o in bpy.data.objects if o.name.startswith("PROP_") and o.parent is None]
    sk = {"PROP_NasiKoneng":2,"PROP_NasiBungkus":2.4,"PROP_NasiSuap":4,"PROP_HP":2.6,"PROP_Mangkok":2,"PROP_Belatung":12,"PROP_USG":.5,"PROP_PapanKades":1.6}
    for i, o in enumerate(rs):
        o.location = ((i % 4) * .62 - .93, 0, 1.5 - (i // 4) * .72 + (.45 if "Papan" in o.name else .2 if "HP" in o.name or "Suap" in o.name else 0))
        s = sk.get(o.name, 1); o.scale = (s,)*3
        if "Nasi" in o.name or "Mangkok" in o.name: o.rotation_euler.x = .6
    for n,l,e in (("k",(-2,-3,3.5),150),("f",(2.5,-2.5,1),60),("r",(0,3,3),120)):
        d = bpy.data.lights.new(n,"AREA"); d.energy=e; d.size=1.5
        q = bpy.data.objects.new(n,d); q.location=l; q.rotation_euler=(V((0,0,.7))-V(l)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(q)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.06,.07,.10,1)
c = bpy.data.cameras.new("c"); c.lens = lens; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co)
co.location = loc; co.rotation_euler = (tgt-loc).to_track_quat("-Z","Y").to_euler(); sc.camera = co
sc.render.engine="BLENDER_EEVEE"; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform="AgX"
sc.render.resolution_x, sc.render.resolution_y = (900,900) if "grid" in pre else (540,960)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
