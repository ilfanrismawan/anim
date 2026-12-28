"""Jasad dan arwah ibu + bayi (S22-S23). Tenang, tanpa darah: jasad mata terpejam di ranjang, arwah tembus pandang melayang dan melambai."""
import math, bpy
from mathutils import Vector as V
from gt_api import *  # noqa
def up(): bpy.context.view_layer.update()
def liat(n, c, rough=.75):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; return m
def arwah_mat(n="Arwah", c=(.50, .86, 1), kuat=.95):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; o, x, e, tr, l, r = [N("ShaderNode"+k) for k in ("OutputMaterial", "MixShader", "Emission", "BsdfTransparent", "LayerWeight", "MapRange")]
    l.inputs["Blend"].default_value = .35; e.inputs["Color"].default_value = (*c, 1); e.inputs["Strength"].default_value = kuat; r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .62, .97
    for a, b in ((l.outputs["Facing"], r.inputs["Value"]), (r.outputs["Result"], x.inputs[0]), (tr.outputs[0], x.inputs[1]), (e.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])): t.links.new(a, b)
    g, dt, mr, mx = [N("ShaderNode"+k) for k in ("NewGeometry", "VectorMath", "MapRange", "Mix")]; dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = (-.45, -.45, .77); mr.inputs["From Min"].default_value = -.7; mr.inputs["From Max"].default_value = .95; mx.data_type = "RGBA"   # terang dari kiri atas supaya bentuknya terbaca
    mx.inputs[6].default_value = (*[v*.30 for v in c[:2]], c[2]*.48, 1); mx.inputs[7].default_value = (*[min(1, v*1.12) for v in c], 1)
    for a, b in ((g.outputs["Normal"], dt.inputs[0]), (dt.outputs["Value"], mr.inputs["Value"]), (mr.outputs["Result"], mx.inputs[0]), (mx.outputs[2], e.inputs["Color"])): t.links.new(a, b)
    m.surface_render_method = "DITHERED"; return m
def kosong(n, induk=None): e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); e.parent = induk; return e
def bola(n, loc, sk, m, induk, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1); o = bpy.context.object; o.name = n; o.scale = sk; o.parent = induk; o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def cincin(n, loc, r1, r2, m, induk, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r1, minor_radius=r2, major_segments=40, minor_segments=12); o = bpy.context.object; o.name = n; o.parent = induk; o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def bayi():
    """Bayi dibedong, tegak menghadap -Y seperti tokoh lain; tinggi +-0,44 m."""
    r = kosong("BAYI_Root"); K, B_, G, H = liat("BayiKulit", (.60, .58, .54)), liat("BayiBedong", (.80, .84, .86)), liat("BayiPita", (.30, .52, .62)), liat("BayiGelap", (.05, .04, .04), .4)
    bola("BAYI_Badan", (0, 0, .15), (.095, .080, .155), B_, r); cincin("BAYI_Pita", (0, 0, .15), .092, .012, G, r); cincin("BAYI_Kerah", (0, 0, .262), .060, .020, B_, r)
    bola("BAYI_Kepala", (0, 0, .345), (.100, .092, .098), K, r); bola("BAYI_Hidung", (0, -.094, .335), (.014, .014, .012), K, r); bola("BAYI_Jambul", (0, -.030, .440), (.018, .034, .016), H, r, (30, 0, 0))
    for q in (1, -1):
        bola(f"BAYI_Kuping{q}", (.098*q, 0, .34), (.018, .022, .026), K, r)
        for k in range(5): a = -60+30*k; bola(f"BAYI_Pejam{q}{k}", (.040*q+.017*math.sin(R(a)), -.0865, .352-.011*math.cos(R(a))), (.0048, .004, .0036), H, r)   # lengkung mata terpejam
        bola(f"BAYI_Melek{q}", (.040*q, -.084, .352), (.011, .007, .014), H, r).hide_render = True
    bola("BAYI_Mulut", (0, -.090, .306), (.012, .006, .0045), H, r); return r
def salin(akar, awalan, m, gelap, rambut, baju):
    """Salin satu tokoh jadi arwah; mata, alis, dan mulut memakai bahan gelap."""
    asal = [akar, *akar.children_recursive]; P = akar.name.split("_")[0]; peta = {}
    for o in asal:
        if o.animation_data: pass
        c = o.copy(); c.name = o.name.replace(P+"_", awalan+"_", 1); bpy.context.scene.collection.objects.link(c); peta[o] = c
        if "chr" in c: c["chr"] = awalan
        if c.type == "MESH":
            for s in c.material_slots: s.link = "OBJECT"; s.material = gelap if any(k in o.name for k in ("Eye", "Brow", "Mouth", "Pejam", "Melek", "Mulut")) else rambut if any(k in o.name for k in ("Hair", "Jambul", "Pita", "Collar", "Cuff")) else baju if any(k in o.name for k in ("Torso", "Gamis", "UpperArm", "ShoulderCap", "Badan")) else m
    for o, c in peta.items():
        if o.parent in peta: c.parent = peta[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return peta[akar]
def ekor(n, r0, tinggi, m, induk, z0, lekuk=.10):
    """Ujung arwah: menyempit dan melengkung seperti asap."""
    vs, fs, J, I = [], [], 16, 28
    for j in range(J+1):
        t = j/J; rr = r0*(1-t)**.75+.004; cx = lekuk*math.sin(t*3.6)*t
        for i in range(I): a = i/I*math.tau; k = 1+.05*math.sin(5*a+t*6)*(1-t); vs.append((cx+rr*k*math.cos(a), rr*k*.82*math.sin(a), z0-tinggi*t))
    fs = [(j*I+i, j*I+(i+1) % I, (j+1)*I+(i+1) % I, (j+1)*I+i) for j in range(J) for i in range(I)]; d = bpy.data.meshes.new(n); d.from_pydata(vs, [], fs); d.materials.append(m); d.shade_smooth(); o = bpy.data.objects.new(n, d); bpy.context.scene.collection.objects.link(o); o.parent = induk; return o
def ranjang():
    """Boks bayi -> ranjang memanjang ke arah kamera; bantal di dekat monitor. Selimutnya menggunduk dan rebah saat reveal."""
    r = O("BOKS_Root"); r.scale = (2.2, 1.5, 1); r.rotation_euler[2] = R(-90)
    for o in bpy.data.objects:
        if o.name.startswith(("BKS_Kaca", "BKS_Halo", "BKS_Cincin")) and o.type == "MESH": o.driver_remove("hide_render"); o.driver_remove("hide_viewport"); o.hide_render = o.hide_viewport = True
    s = O("BKS_Selimut"); zmin = 1.02
    for v in s.data.vertices:
        if v.co.z > zmin: v.co.z = zmin+(v.co.z-zmin)*4.4
    p = O("BKS_SelimutPivot"); d = p.driver_add("scale", 2).driver; x = d.variables.new(); x.name = "q"; x.targets[0].id = r; x.targets[0].data_path = '["reveal"]'; d.expression = "1-.10*q"; [setattr(f.driver, "expression", "1-.50*"+f.driver.variables[0].name) for f in p.animation_data.drivers if f.data_path == "scale" and f.array_index == 0]   # selimut berhenti di pinggang
def keluarga():
    """Jasad + arwah. Mengembalikan (objek jasad, objek arwah)."""
    tokoh("pacar"); ganti = {"Clay_Shirt_": liat("GaunRS", (.50, .68, .74)), "Clay_Shirt2_": liat("GaunLis", (.84, .88, .90)), "Clay_Skin_": liat("KulitPucatIbu", (.62, .58, .53)), "Clay_EarIn_": liat("KupingPucat", (.52, .46, .43)), "Clay_Pants_": liat("KakiPucat", (.62, .58, .53))}
    for o in [o for o in bpy.data.objects if o.name.startswith("PACAR_") and o.type == "MESH"]:
        if any(k in o.name for k in ("Jepit", "Cincin", "Brooch", "Blush", "Bun")): bpy.data.objects.remove(o, do_unlink=True); continue
        for s in o.material_slots:
            for k, m in ganti.items():
                if s.material and s.material.name.startswith(k): s.link = "OBJECT"; s.material = m
    by = bayi(); ibu = O("PACAR_Root"); pose("PACAR", "idle"); muka("PACAR", "neutral"); up()
    G, RB, BJ, D, H = arwah_mat(), arwah_mat("ArwahRambut", (.16, .42, .66), .9), arwah_mat("ArwahBaju", (.34, .72, .92), .95), liat("ArwahGelap", (.02, .06, .10), .5), bpy.data.materials.new("HaloArwah"); H.use_nodes = True; b = H.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (1, .80, .35, 1); b.inputs["Emission Color"].default_value = (1, .72, .25, 1); b.inputs["Emission Strength"].default_value = 3
    AI, AB = salin(ibu, "ARWAHIBU", G, D, RB, BJ), salin(by, "ARWAHBAYI", G, D, RB, BJ)
    for o in [o for o in bpy.data.objects if o.name.startswith("ARWAHIBU_") and any(k in o.name for k in ("Shin", "Shoe", "Sole", "Thigh", "KneeCap"))]: bpy.data.objects.remove(o, do_unlink=True)
    muka("ARWAHIBU", "senyum"); pose("ARWAHIBU", "idle"); ekor("ARWAHIBU_Ekor", .262, .62, BJ, AI, .40, .16); ekor("ARWAHBAYI_Ekor", .075, .20, BJ, AB, .075, -.05)
    for o in bpy.data.objects:
        if o.name.startswith("ARWAHBAYI_Pejam"): o.hide_render = True
        if o.name.startswith("ARWAHBAYI_Melek"): o.hide_render = False
    cincin("ARWAHIBU_Halo", (0, .02, 1.86), .15, .016, H, AI, (12, 0, 0)); cincin("ARWAHBAYI_Halo", (0, .01, .515), .075, .010, H, AB, (12, 0, 0))
    # jasad: rebah telentang, kepala ke bantal, mata terpejam
    up(); hp = O("PACAR_Head")
    for q in "LR":
        for n in (f"PACAR_Eye_{q}",): o = O(n); o.hide_render = o.hide_viewport = True
        o = O(f"PACAR_EyeArc_Ketawa_{q}"); o.hide_render = o.hide_viewport = False; o.scale.z *= -1
    taruh("PACAR_Root", (.09, -1.02, 1.075), (-90, 0, 0)); taruh("BAYI_Root", (-.262, -.10, .985), (-62, 0, 10)); O("PACAR_Head").rotation_euler[0] = R(34); O("PACAR_Spine").rotation_euler[0] = R(10)
    bola("BKS_BantalIbu", (.09, .60, .99), (.25, .19, .10), liat("BantalIbu", (.88, .90, .92)), None, (24, 0, 0))
    taruh("ARWAHIBU_Root", (.40, .22, 1.52)); taruh("ARWAHBAYI_Root", (-.34, .05, 1.92)); AI.scale = [v*.70 for v in AI.scale]; AB.scale = (1.15,)*3
    l = bpy.data.lights.new("ARWAH_Cahaya", "POINT"); l.energy, l.color, l.shadow_soft_size = 7, (.55, .85, 1), .3; o = bpy.data.objects.new("ARWAH_Cahaya", l); bpy.context.scene.collection.objects.link(o); o.location = (0, -.25, 1.75); up()
    f = lambda *a: [o for o in bpy.data.objects if o.name.startswith(a) and o.type in ("MESH", "LIGHT") and not o.hide_render]
    return f("PACAR_", "BAYI_"), f("ARWAH")
def tampil_mulai(objs, frame):
    for o in objs:
        for h, f in ((True, 1), (False, max(2, frame))): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
