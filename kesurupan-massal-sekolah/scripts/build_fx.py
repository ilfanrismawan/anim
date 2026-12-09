"""Fase 4 FX untuk kesurupan-massal-sekolah (Blender 5.2, Eevee). Metafora visual k04/k05 (conceptual), objek 3D di scene, BUKAN overlay.
Run: blender -b -P scripts/build_fx.py
assets/FX_fear_threads.blend
  - collection FEAR_core  : bola cahaya kecil + halo di dada. Dipasang sebagai INSTANCE; tiap instancer (empty) membawa
                            custom prop  fear_level 0..1 (terang), calm 0..1 (jingga -> biru), pulse 0..1 (denyut). Dibaca material
                            lewat Attribute(INSTANCER), jadi banyak siswa bisa punya level berbeda.
  - collection FEAR_thread_rig : template benang cahaya dari THR_A ke THR_B (kurva bezier + hook). Prop objek THR_Curve:
                            progress 0..1 (benang 'tumbuh' dari A ke B), fear_level, calm, flow_speed (denyut berjalan A->B),
                            snap 0..1 (benang menipis & putus di tengah, S16). Salin rig per pasangan siswa lewat ks_fx.add_thread().
assets/FX_sound_ripples.blend
  - collection RIPPLE_rig : 5 cincin riak bening yang berjalan dari RIP_Src (mulut) ke RIP_Dst (telinga), membesar & memudar.
                            Prop RIP_Ctrl: active 0..1, speed (siklus/detik), calm.
Semua frame-expression memakai satuan 30 fps (build_shot_scenes menskalakan ke 60 fps seperti kelong-wewe).
"""
import math
import sys
import pathlib

import bpy
from mathutils import Vector

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ks_common as C  # noqa: E402

A = C.ASSETS
AMBER = (1.0, 0.5, 0.12)
CALM = (0.35, 0.7, 1.0)


def attr(nt, name, kind="INSTANCER", loc=(0, 0)):
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = kind; a.attribute_name = name; a.location = loc
    return a


def glow_mat(name, kind, alpha_mode=False, base_strength=6.0):
    """Emisi jingga->biru; strength = fear_level*(1+0.35*pulse_wave). Attribute dari INSTANCER (core) atau OBJECT (benang)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    m.surface_render_method = "BLENDED"; m.use_backface_culling = False
    nt, L = m.node_tree, m.node_tree.links; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
    fl = attr(nt, "fear_level", kind, (-900, 200)); ca = attr(nt, "calm", kind, (-900, 0)); pu = attr(nt, "pulse", kind, (-900, -200))
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; col.location = (-500, 100)
    col.inputs["A"].default_value = (*AMBER, 1); col.inputs["B"].default_value = (*CALM, 1)
    L.new(ca.outputs["Fac"], col.inputs["Factor"])
    # denyut: 1 + 0.35 * pulse * sin(frame/30 * 2pi * 1.1)
    t = nt.nodes.new("ShaderNodeValue"); t.name = "Time"; t.location = (-900, -400)
    fc = t.outputs[0].driver_add("default_value"); fc.driver.type = "SCRIPTED"; fc.driver.expression = "frame/30"
    sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; sn.location = (-700, -400)
    k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 6.9; k.location = (-800, -400)
    L.new(t.outputs[0], k.inputs[0]); L.new(k.outputs[0], sn.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "MULTIPLY"; pw.location = (-550, -300); L.new(sn.outputs[0], pw.inputs[0]); L.new(pu.outputs["Fac"], pw.inputs[1])
    pw2 = nt.nodes.new("ShaderNodeMath"); pw2.operation = "MULTIPLY_ADD"; pw2.inputs[1].default_value = 0.35; pw2.inputs[2].default_value = 1.0; pw2.location = (-400, -300)
    L.new(pw.outputs[0], pw2.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.location = (-250, -150)
    L.new(fl.outputs["Fac"], st.inputs[0]); L.new(pw2.outputs[0], st.inputs[1])
    st2 = nt.nodes.new("ShaderNodeMath"); st2.operation = "MULTIPLY"; st2.inputs[1].default_value = base_strength; st2.location = (-100, -150)
    L.new(st.outputs[0], st2.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.location = (100, 50)
    L.new(col.outputs["Result"], em.inputs["Color"]); L.new(st2.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (100, -150)
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.location = (600, 0)
    # alpha: halo = facing^2 * fear_level ; inti = clamp(fear_level*3)
    if alpha_mode:
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; lw.location = (100, -350)
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; inv.location = (250, -350)
        L.new(lw.outputs["Facing"], inv.inputs[1])
        pw3 = nt.nodes.new("ShaderNodeMath"); pw3.operation = "POWER"; pw3.inputs[1].default_value = 2.0; pw3.location = (350, -350)
        L.new(inv.outputs[0], pw3.inputs[0])
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.location = (450, -250); a.use_clamp = True
        L.new(pw3.outputs[0], a.inputs[0]); L.new(fl.outputs["Fac"], a.inputs[1])
        fac = a.outputs[0]
    else:
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 3.0; a.use_clamp = True; a.location = (400, -250)
        L.new(fl.outputs["Fac"], a.inputs[0]); fac = a.outputs[0]
    L.new(fac, mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def thread_mat():
    """Benang: UV.x (0 di A .. 1 di B). Terlihat bila UV.x < progress. Denyut berjalan: bands (UV.x*6 - time*flow).
    snap: celah di tengah melebar (S16 benang putus)."""
    m = bpy.data.materials.new("MAT_FearThread"); m.use_nodes = True; m.use_fake_user = True
    m.surface_render_method = "BLENDED"; m.use_backface_culling = False
    nt, L = m.node_tree, m.node_tree.links; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (1200, 0)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1300, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-1100, 0); L.new(tc.outputs["UV"], sep.inputs[0])
    pr = attr(nt, "progress", "OBJECT", (-1100, 250)); fl = attr(nt, "fear_level", "OBJECT", (-1100, 450))
    ca = attr(nt, "calm", "OBJECT", (-1100, 650)); fs = attr(nt, "flow_speed", "OBJECT", (-1100, -250)); sn = attr(nt, "snap", "OBJECT", (-1100, -450))
    vis = nt.nodes.new("ShaderNodeMath"); vis.operation = "LESS_THAN"; vis.location = (-850, 150)
    L.new(sep.outputs["X"], vis.inputs[0]); L.new(pr.outputs["Fac"], vis.inputs[1])
    # celah snap: |x-0.5| > snap*0.5 -> terlihat
    d = nt.nodes.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[1].default_value = 0.5; d.location = (-850, -400); L.new(sep.outputs["X"], d.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; ab.location = (-700, -400); L.new(d.outputs[0], ab.inputs[0])
    hs = nt.nodes.new("ShaderNodeMath"); hs.operation = "MULTIPLY"; hs.inputs[1].default_value = 0.5; hs.location = (-700, -500); L.new(sn.outputs["Fac"], hs.inputs[0])
    gap = nt.nodes.new("ShaderNodeMath"); gap.operation = "GREATER_THAN"; gap.location = (-550, -400); L.new(ab.outputs[0], gap.inputs[0]); L.new(hs.outputs[0], gap.inputs[1])
    # denyut berjalan
    t = nt.nodes.new("ShaderNodeValue"); t.name = "Time"; t.location = (-1100, -650)
    fc = t.outputs[0].driver_add("default_value"); fc.driver.type = "SCRIPTED"; fc.driver.expression = "frame/30"
    tf = nt.nodes.new("ShaderNodeMath"); tf.operation = "MULTIPLY"; tf.location = (-900, -650); L.new(t.outputs[0], tf.inputs[0]); L.new(fs.outputs["Fac"], tf.inputs[1])
    xs = nt.nodes.new("ShaderNodeMath"); xs.operation = "MULTIPLY"; xs.inputs[1].default_value = 5.0; xs.location = (-900, -150); L.new(sep.outputs["X"], xs.inputs[0])
    ph = nt.nodes.new("ShaderNodeMath"); ph.operation = "SUBTRACT"; ph.location = (-750, -200); L.new(xs.outputs[0], ph.inputs[0]); L.new(tf.outputs[0], ph.inputs[1])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; fr.location = (-600, -200); L.new(ph.outputs[0], fr.inputs[0])
    band = C.ramp(nt, [(0.0, (0.35, 0.35, 0.35)), (0.75, (0.35, 0.35, 0.35)), (0.9, (1, 1, 1)), (1.0, (0.35, 0.35, 0.35))], loc=(-450, -200))
    L.new(fr.outputs[0], band.inputs["Fac"])
    # strength = fear * band * 8 ; alpha = vis * gap * fear (clamped)
    s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "MULTIPLY"; s1.location = (-150, -100); L.new(band.outputs["Color"], s1.inputs[0]); L.new(fl.outputs["Fac"], s1.inputs[1])
    s2 = nt.nodes.new("ShaderNodeMath"); s2.operation = "MULTIPLY"; s2.inputs[1].default_value = 3.0; s2.location = (0, -100); L.new(s1.outputs[0], s2.inputs[0])
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; col.location = (0, 300)
    col.inputs["A"].default_value = (*AMBER, 1); col.inputs["B"].default_value = (*CALM, 1); L.new(ca.outputs["Fac"], col.inputs["Factor"])
    em = nt.nodes.new("ShaderNodeEmission"); em.location = (300, 100); L.new(col.outputs["Result"], em.inputs["Color"]); L.new(s2.outputs[0], em.inputs["Strength"])
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; a1.location = (-300, 150); L.new(vis.outputs[0], a1.inputs[0]); L.new(gap.outputs[0], a1.inputs[1])
    a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; a2.inputs[1].default_value = 2.0; a2.use_clamp = True; a2.location = (-150, 150)
    a3 = nt.nodes.new("ShaderNodeMath"); a3.operation = "MULTIPLY"; a3.location = (0, 150); L.new(a1.outputs[0], a3.inputs[0]); L.new(fl.outputs["Fac"], a3.inputs[1])
    L.new(a3.outputs[0], a2.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.location = (300, -100)
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.location = (900, 0)
    L.new(a2.outputs[0], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def build_fear():
    C.reset()
    top = C.collection("FX_fear_threads")
    # ---- core (instance)
    cc = C.collection("FEAR_core", top)
    core_m = glow_mat("MAT_FearCore", "INSTANCER", alpha_mode=False, base_strength=2.2)
    halo_m = glow_mat("MAT_FearHalo", "INSTANCER", alpha_mode=True, base_strength=1.0)
    core = C.prim("ico", "FEAR_Core", cc, subdivisions=3, radius=0.035); C.assign(core, core_m); core.visible_shadow = False
    halo = C.prim("ico", "FEAR_Halo", cc, subdivisions=3, radius=0.11); C.assign(halo, halo_m); halo.visible_shadow = False
    for o in (core, halo):
        o["fear_level"] = 1.0; o["calm"] = 0.0; o["pulse"] = 1.0      # fallback bila tidak di-instance
    # contoh instancer untuk preview
    ex = bpy.data.objects.new("FEAR_CoreInstance_Example", None); ex.instance_type = "COLLECTION"; ex.instance_collection = cc
    top.objects.link(ex); ex.location = (0.6, 0, 0)
    C.prop(ex, "fear_level", 0.8, "Terang cahaya takut (0 = mati)", 0.0, 1.0)
    C.prop(ex, "calm", 0.0, "0 = jingga takut, 1 = biru tenang", 0.0, 1.0)
    C.prop(ex, "pulse", 1.0, "Kekuatan denyut", 0.0, 1.0)
    # ---- thread rig
    tcol = C.collection("FEAR_thread_rig", top)
    a = C.empty("THR_A", tcol, loc=(0, 0, 0), size=0.05); b = C.empty("THR_B", tcol, loc=(1.0, 0, 0), size=0.05)
    cu = bpy.data.curves.new("THR_Curve", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.004; cu.bevel_resolution = 2
    cu.use_fill_caps = True; cu.resolution_u = 24
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
    p0, p1 = sp.bezier_points
    p0.co = (0, 0, 0); p1.co = (1, 0, 0)
    p0.handle_left_type = p0.handle_right_type = p1.handle_left_type = p1.handle_right_type = "FREE"
    p0.handle_right = (0.33, 0, 0.08); p0.handle_left = (-0.1, 0, 0)
    p1.handle_left = (0.67, 0, 0.08); p1.handle_right = (1.1, 0, 0)
    ob = bpy.data.objects.new("THR_Curve", cu); tcol.objects.link(ob)
    cu.materials.append(thread_mat())
    ob.visible_shadow = False
    C.prop(ob, "progress", 1.0, "0..1: benang tumbuh dari A ke B", 0.0, 1.0)
    C.prop(ob, "fear_level", 0.8, "Terang benang", 0.0, 1.0)
    C.prop(ob, "calm", 0.0, "0 jingga, 1 biru", 0.0, 1.0)
    C.prop(ob, "flow_speed", 1.5, "Kecepatan denyut berjalan A->B", 0.0, 5.0)
    C.prop(ob, "snap", 0.0, "0 utuh, 1 putus melebar di tengah (S16)", 0.0, 1.0)
    C.prop(ob, "sag", 0.08, "Lengkung benang ke atas (m)", -0.3, 0.5)
    # hook: titik 0 (dan handle) ke A, titik 1 ke B
    for idx, tgt in ((0, a), (1, b)):
        h = ob.modifiers.new(f"Hook_{tgt.name}", "HOOK"); h.object = tgt
        h.vertex_indices_set([idx * 3, idx * 3 + 1, idx * 3 + 2])
        h.matrix_inverse = tgt.matrix_world.inverted(); h.center = tgt.location
    # handle mengikuti arah A->B lewat driver (hook hanya menggeser; untuk jarak jauh, ks_fx.add_thread menulis ulang titik)
    C.stats(top)
    C.save(A / "FX_fear_threads.blend")


def build_ripples():
    C.reset()
    top = C.collection("RIPPLE_rig")
    src = C.empty("RIP_Src", top, loc=(0, 0, 0), size=0.04); dst = C.empty("RIP_Dst", top, loc=(0.6, 0, 0), size=0.04)
    ctrl = C.empty("RIP_Ctrl", top, loc=(0.3, 0, 0.2), kind="SPHERE", size=0.03)
    C.prop(ctrl, "active", 1.0, "0 = tidak ada riak, 1 = riak penuh", 0.0, 1.0)
    C.prop(ctrl, "speed", 0.9, "Siklus per detik", 0.0, 3.0)
    C.prop(ctrl, "calm", 0.0, "0 jingga pucat, 1 biru", 0.0, 1.0)
    m = bpy.data.materials.new("MAT_Ripple"); m.use_nodes = True; m.surface_render_method = "BLENDED"; m.use_backface_culling = False
    nt, L = m.node_tree, m.node_tree.links; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); fade = attr(nt, "fade", "OBJECT"); ca = attr(nt, "calm", "OBJECT")
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"; col.inputs["A"].default_value = (1.0, 0.82, 0.6, 1); col.inputs["B"].default_value = (*CALM, 1)
    L.new(ca.outputs["Fac"], col.inputs["Factor"]); L.new(col.outputs["Result"], em.inputs["Color"]); em.inputs["Strength"].default_value = 3.0
    L.new(fade.outputs["Fac"], mx.inputs["Fac"]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    N = 5
    for i in range(N):
        r = C.prim("torus", f"RIP_Ring.{i}", top, major_radius=1.0, minor_radius=0.035, major_segments=48, minor_segments=8)
        C.assign(r, m); r.visible_shadow = False
        r["fade"] = 0.0; r["calm"] = 0.0
        # cincin menghadap arah Src->Dst: track-to Dst
        tk = r.constraints.new("TRACK_TO"); tk.target = dst; tk.track_axis = "TRACK_Z"; tk.up_axis = "UP_Y"
        ph = f"((frame/30*sp + {i / N}) % 1)"
        for ax, ch in enumerate("xyz"):
            fc = r.driver_add("location", ax); d = fc.driver; d.type = "SCRIPTED"
            for nm, ob_ in (("s", src), ("t", dst)):
                v = d.variables.new(); v.name = nm; v.type = "TRANSFORMS"; v.targets[0].id = ob_
                v.targets[0].transform_type = f"LOC_{ch.upper()}"; v.targets[0].transform_space = "WORLD_SPACE"
            v = d.variables.new(); v.name = "sp"; v.targets[0].id = ctrl; v.targets[0].data_path = '["speed"]'
            d.expression = f"s + (t - s) * {ph}"
        for ax in range(3):
            fc = r.driver_add("scale", ax); d = fc.driver; d.type = "SCRIPTED"
            v = d.variables.new(); v.name = "sp"; v.targets[0].id = ctrl; v.targets[0].data_path = '["speed"]'
            d.expression = f"0.012 + 0.05 * {ph}"
        fc = r.driver_add('["fade"]'); d = fc.driver; d.type = "SCRIPTED"
        for nm, pp in (("sp", "speed"), ("ac", "active")):
            v = d.variables.new(); v.name = nm; v.targets[0].id = ctrl; v.targets[0].data_path = f'["{pp}"]'
        d.expression = f"ac * 0.9 * sin(3.14159 * {ph})"
        fc = r.driver_add('["calm"]'); d = fc.driver; d.type = "AVERAGE"
        v = d.variables.new(); v.targets[0].id = ctrl; v.targets[0].data_path = '["calm"]'
    C.stats(top)
    C.save(A / "FX_sound_ripples.blend")


build_fear()
build_ripples()
