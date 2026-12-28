"""24 shot naskah final -> scenes/shot_Sxx.blend (frame global 60 fps, 1080x1920, Eevee).
blender -b --factory-startup --python-exit-code 1 -P scripts/build_shots.py -- S01 S02 ...   (kosong = semua)
Arah: gapura (jalan keluar) di y=+8, kampung ke -Y. Kepala kades tertanam di KEPALA."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shot_lib import *  # noqa: E402,F403

KEPALA = (0., 2.6)
ATAS, KIRI, KANAN, TENGAH = (.5, .667), (.34, .667), (.66, .667), (.5, .6)


# ======================================================================= bersama
def deyan_angkat_kaki(tinggi, t=None, maju=.34):
    """Kaki kanan Deyan terangkat; telapak sandal setinggi 'tinggi' di depan tubuh."""
    g = O["DEYAN_Rig"]
    hip = g.pose.bones["thigh.R"].head
    a = max(-1, min(1, (hip.z - .30 - tinggi) / .29))
    aim("DEYAN", "thigh.R", (-.05, -math.sqrt(max(.02, 1 - a * a)), -a), t)
    aim("DEYAN", "shin.R", (0, -.10, -1), t)
    aim("DEYAN", "foot.R", (0, -1, -.12), t)


POSKO, LANTAI = (1.9, 3.1), .17      # titik kepala kepala desa di posko; tinggi lantai


def adegan_posko(sid):
    """Desa siang + posko KKN; kepala desa tidur telentang, ubun-ubun di bibir posko. BELUM dirender sampai kades_muncul()."""
    t0, t1 = new_scene(sid, "siang", 0)
    kx, ky = POSKO
    append(ASET / "PROP_Posko.blend", ["PROP_Posko", "PROP_PapanLarangan"])
    append(ASET / "CHR_KepalaDesa.blend", ["CHR_KepalaDesa"])
    O["POSKO_Root"].location = (kx, ky, LANTAI)
    O["PAPAN_Root"].location = (-1.25, .9, -.03)
    for o in O:                                   # pagar & pisang yang menembus posko
        if o.name.startswith(("DA_Pgr1", "DA_PgrH1")) and .9 < o.location.y < 5.6 or o.name in ("DA_PisBtg1", "DA_PisDaun1"):
            o.hide_render = o.hide_viewport = True
    me = O["DA_Rumput"].data
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if kx - 1.25 < v.co.x < kx + 1.3 and ky - .7 < v.co.y < ky + 2.2], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    r = O["BPK_Root"]
    r.rotation_euler = (R(-90), 0, R(180))         # telentang, kepala ke arah Deyan
    r.location = (kx, ky + 1.49 + .07, LANTAI + .145)
    prop("BPK", eyes_open=0, mouth_open=.25, brow_worry=0)
    for sd, sg in (("L", 1), ("R", -1)):          # tangan di atas perut
        aim("BPK", f"upperarm.{sd}", (sg * .42, .05, -1))
        aim("BPK", f"forearm.{sd}", (-sg * .75, -.62, -.25))
        aim("BPK", f"hand.{sd}", (-sg * 1, -.10, -.15))
    cast(DEYAN=((kx - .19, ky - .40, 0), 180))
    prop("DEYAN", look_y=.5, smile=.8, brow_up=.4)
    keyrig("DEYAN", t0)
    return t0, t1


def kades_muncul(t):
    """Sebelum detik t kepala desa tidak dirender sama sekali."""
    r = O["BPK_Root"]
    for x in tree(r):
        if x.type != "MESH" and x.type != "FONT" or x.animation_data and any(d.data_path == "hide_render" for d in x.animation_data.drivers):
            continue
        for f, h in ((F(t) - 1, True), (F(t), False)):
            x.hide_render = x.hide_viewport = h
            x.keyframe_insert("hide_render", frame=f)
            x.keyframe_insert("hide_viewport", frame=f)
    key(r, "location", t - 1 / 60, V(r.location) - V((0, 0, 30)), interp="CONSTANT")     # mata & kelopak memakai driver: disimpan di bawah tanah
    key(r, "location", t, V(r.location) + V((0, 0, 30)), interp="CONSTANT")
    potong(t, r)


def kades_keinjak(ti):
    """Kepala penyet saat sandal mendarat, lalu matanya melotot."""
    g = O["BPK_Rig"].pose.bones["head"]
    for t, sc in ((ti - .02, (1, 1, 1)), (ti + .07, (1.16, 1.04, .74)), (ti + .22, (1.07, 1.02, .88)), (ti + .40, (1.10, 1.02, .84))):
        g.scale = sc
        g.keyframe_insert("scale", frame=F(t))


def potong(t, *ids):
    """Lompatan jatuh DI ANTARA dua frame supaya motion blur tidak mengoles potongannya."""
    f = F(t)
    for idb in ids:
        for fc in fcurves(idb):
            ks = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            for i, kp in enumerate(ks):
                if abs(kp.co.x - f) < .01 and i:
                    kp.co.x = f - .45
                    ks[i - 1].interpolation = "CONSTANT"
            fc.update()


def kamera(*daftar):
    """[(t mulai, keys, dof, fstop)] -> beberapa kamera, berpindah lewat marker."""
    sc = bpy.context.scene
    cs = []
    for t, keys, dof, fs in daftar:
        co = cam(keys, dof, fs)
        sc.timeline_markers.new(f"K{F(t)}", frame=F(t)).camera = co
        cs.append(co)
    sc.camera = cs[0]
    return cs


# ======================================================================= S01 desa -> papan larangan -> langkah -> kepala desa keinjak
ANGKAT, INJAK = .52, .40           # tinggi telapak: terangkat, menginjak dahi


def S01():
    t0, t1 = adegan_posko("S01")
    kx, ky = POSKO
    c1, c2 = L(1, 3 / 11), L(2, 0)               # "terdapat" ; "Jangan"
    ta, ti = L(2, 2 / 7), L(2, 2.6 / 7)          # "ngetincakin": 5,70 kaki terangkat, 6,04 mendarat
    c3 = ti - .13                                 # potongan ke posko; kepala desa baru dirender di sini
    g, akhir = O["DEYAN_Rig"], V(O["DEYAN_Root"].location)
    e = 1 / 60
    jalan("DEYAN", t0, c1 - e, (.1, -3.2, 0), (.1, -2.8, 0), .62, 20)
    jalan("DEYAN", c1, c2 - e, (-.15, -1.9, 0), (-.15, .95, 0), .62, 20)
    jalan("DEYAN", c2, ta - .16, akhir - V((0, .92, 0)), akhir, .50, 20)
    f0 = ta - .16
    for b in ("thigh.L", "shin.L", "thigh.R", "shin.R"):
        aim("DEYAN", b, (0, 0, -1), f0)
        aim("DEYAN", b, (0, 0, -1), ta - .04)
    g.pose.bones["foot.R"].keyframe_insert("rotation_quaternion", frame=F(ta - .04))
    aim("DEYAN", "thigh.R", (-.05, -.55, -.83), ta + .04)
    aim("DEYAN", "shin.R", (0, .80, -.60), ta + .04)
    deyan_angkat_kaki(ANGKAT, ta + .17)
    deyan_angkat_kaki(INJAK, ti)
    deyan_angkat_kaki(INJAK, t1)
    potong(c1, O["DEYAN_Root"], g)
    potong(c2, O["DEYAN_Root"], g)
    kades_muncul(c3)
    kades_keinjak(ti)
    tk = L(2, 5 / 7)                              # "kepala": baru melek
    prop("BPK", eyes_open=0, eye_look_y=0, t=tk - .05)
    prop("BPK", eyes_open=1, eye_look_y=.6, brow_worry=0, mouth_open=.15, t=tk + .10)
    prop("BPK", brow_worry=1, mouth_open=.9, t=tk + .30)
    k = O["PL_Sarung"].data.shape_keys.key_blocks["Angin"]
    for i in range(12):
        k.value = .15 + .75 * (i % 2)
        k.keyframe_insert("value", frame=F(c1 - .3 + i * .42))
    p = V((kx, ky, LANTAI + .2))
    light("KeyPapan", "AREA", (-.2, 3.2, 2.6), (-1.0, .9, 1.4), 55, (1, .93, .82), 1)
    light("KeyKaki", "AREA", (kx - 1.5, ky - .2, 1.0), (kx, ky - .6, .1), 16, (1, .92, .8), .6)
    light("KeyKades", "AREA", p + V((-.75, 1.3, 1.25)), p, 26, (1, .92, .8), .7)
    light("IsiKades", "AREA", p + V((.8, 1.5, .9)), p + V((0, -.3, .5)), 14, (.75, .84, 1), .8)
    kaki_ = akhir + V((.19, -.12, .10))
    wajah = p + V((0, -.02, .05))
    kamera((t0, [(t0, (.9, 20.2, 5.3), (0, 6, 2.6), (.5, .56), 32), (c1, (.7, 18.6, 5.0), (0, 6, 2.6), (.5, .56), 32)], None, 2.8),
           (c1, [(c1, (-.95, 4.75, 1.38), (-1.25, .9, 1.52), (.55, .60), 34), (L(1, 7 / 11), (-1.0, 4.2, 1.42), (-1.25, .9, 1.52), (.52, .60), 34), (c2, (-1.15, 2.95, 1.55), (-1.25, .9, 1.56), (.5, .60), 36)], (-1.25, .95, 1.5), 5),
           (c2, [(c2, (kx - 1.45, ky - 1.05, .26), kaki_ - V((0, .80, 0)), (.5, .50), 50), (ta - .16, (kx - 1.35, ky - .52, .24), kaki_ + V((0, .11, 0)), (.5, .50), 62), (c3, (kx - 1.32, ky - .50, .24), kaki_ + V((0, .12, .05)), (.5, .50), 62)], kaki_, 4),   # sandal terangkat KELUAR frame
           (c3, [(c3, p + V((.10, .92, .98)), wajah, (.5, .61), 36), (tk, p + V((.09, .87, .94)), wajah, (.5, .61), 36), (tk + .25, p + V((.07, .74, .84)), wajah, (.5, .62), 36), (t1, p + V((.06, .70, .81)), wajah, (.5, .62), 36)], wajah, 5))
    simpan("S01")


# ======================================================================= S02 pulang -> jadi batu ginyal
def membatu(P, t0, t1, tinggi=2.0):
    """Batu merambat dari kaki ke kepala: semua material tokoh dicampur ke batu menurut tinggi dunia."""
    for m in {m for o in tree(O[f"{P}_Root"]) if o.type == "MESH" for m in o.data.materials if m and m.use_nodes}:
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if not out or not out.inputs["Surface"].links:
            continue
        asal = out.inputs["Surface"].links[0].from_socket
        bt = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bt.inputs["Base Color"].default_value, bt.inputs["Roughness"].default_value = BATU, .85
        geo, sep, mr, mx = (nt.nodes.new(f"ShaderNode{n}") for n in ("NewGeometry", "SeparateXYZ", "MapRange", "MixShader"))
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1, 0
        for t, z in ((t0, -.35), (t1, tinggi)):
            for n, v in (("From Min", z), ("From Max", z + .30)):
                mr.inputs[n].default_value = v
                mr.inputs[n].keyframe_insert("default_value", frame=F(t))
        nt.links.new(mr.outputs["Result"], mx.inputs[0])
        nt.links.new(asal, mx.inputs[1])
        nt.links.new(bt.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])


BATU = (.50, .43, .36, 1)


def morf(P, ginjal, t):
    """Satu mesh: Basis = tubuh (pose di detik t, disatukan voxel), shape key 'Ginjal' = titik yang sama menempel di permukaan ginjal."""
    from mathutils.bvhtree import BVHTree
    sc = bpy.context.scene
    fr = sc.frame_current
    sc.frame_set(F(t))
    dg = bpy.context.evaluated_depsgraph_get()

    def ambil(o):
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        vs, fs = [e.matrix_world @ v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons]
        e.to_mesh_clear()
        return vs, fs
    V_, F_ = [], []
    for o in tree(O[f"{P}_Root"]):
        if o.type == "MESH" and not o.hide_render:
            vs, fs = ambil(o)
            F_ += [tuple(i + len(V_) for i in q) for q in fs]
            V_ += vs
    gv, gf = ambil(ginjal)
    sc.frame_set(fr)
    me = bpy.data.meshes.new("Morf")
    me.from_pydata(V_, [], F_)
    o = O.new("Morf", me)
    sc.collection.objects.link(o)
    md = o.modifiers.new("Rm", "REMESH")
    md.mode, md.voxel_size, md.use_smooth_shade = "VOXEL", .016, True
    upd()
    halus = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = halus
    halus.materials.clear()
    halus.materials.append(ginjal.data.materials[0])
    bv = BVHTree.FromPolygons(gv, gf)
    kotak = lambda q: ([min(v[i] for v in q) for i in range(3)], [max(v[i] for v in q) for i in range(3)])  # noqa: E731
    (a0, a1), (b0, b1) = kotak([v.co for v in halus.vertices]), kotak(gv)
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="Ginjal")
    for i, v in enumerate(halus.vertices):
        q = V([b0[j] + (v.co[j] - a0[j]) / (a1[j] - a0[j]) * (b1[j] - b0[j]) for j in range(3)])
        k.data[i].co = bv.find_nearest(q)[0]
    return o


def S02():
    """'tapi' = berhenti dan kaget; 'batu' 14,56 = membatu dari kaki; 'ginyal' 15,24 = melebur jadi ginjal. Batu tidak terlihat sebelumnya."""
    t0, t1 = new_scene("S02", "sore", .007)
    cast(MANEH=((0, 3.2, 0), 180))
    g, = props("PROP_Ginyal_Maneh")
    w = TM["lines"][2]["w"]
    tp, tb, tg = w[13], w[15], w[16]
    clay_pose("MANEH", "idle", t0)
    expr("MANEH", "ketawa", t0)
    jalan("MANEH", t0, tp - .1, (0, 2.6, 0), (0, 7.4, 0), .46, 30)
    r = O["MANEH_Root"]
    expr("MANEH", "kaget", tp + .05)
    clay_pose("MANEH", "idle", tp)
    clay_pose("MANEH", "shock", tp + .25)
    membatu("MANEH", tb, tb + .46)
    getar(r, tb, tg - .24, .008, .04)
    g.location, g.rotation_euler.z, g.scale = (0, 7.4, 0), R(180), (1.5,) * 3
    tm, te = tg - .20, tg + .14
    m = morf("MANEH", next(o for o in tree(g) if "Badan" in o.name), tm)
    k = m.data.shape_keys.key_blocks["Ginjal"]
    for t, v in ((tm, 0), (te, 1)):
        k.value = v
        k.keyframe_insert("value", frame=F(t))
    hl = m.modifiers.new("Halus", "SMOOTH")          # lipatan di tengah perubahan diratakan
    hl.iterations = 25
    for t, v in ((tm, 0), (tm + .12, .6), (te - .05, .6), (te, 0)):
        hl.factor = v
        hl.keyframe_insert("factor", frame=F(t))
    show(r, t0, True)
    show(r, tm, False)
    for o, ada in ((m, ((t0, False), (tm, True), (te, False))), (g, ((t0, False), (te, True)))):
        for t, on in ada:
            show(o, t, on)
    for t, v in ((te, (1.5, 1.5, 1.5)), (te + .08, (1.62, 1.62, 1.36)), (te + .17, (1.45, 1.45, 1.57)), (te + .26, (1.5, 1.5, 1.5))):
        key(g, "scale", t, v)
    for o in tree(g):                               # muka baru terbuka sesudah wujudnya jadi
        if o is not g and "Badan" not in o.name:
            b = o.scale.copy()
            for t, k in ((te, .0001), (te + .12, 1.2), (te + .18, 1)):
                key(o, "scale", t, b * k)
    light("Key", "AREA", (1.6, 10.2, 2.4), (0, 7.4, .9), 90, (1, .8, .62), 1)
    cam([(t0, (.55, 7.2, 1.05), (0, 2.8, 1.3), (.42, .66), 32), (tp - .1, (.5, 10.3, .95), (0, 7.4, 1.3), (.42, .667), 32),
         (tg - .20, (.46, 10.15, .90), (0, 7.4, 1.3), (.42, .667), 32),
         (tg + .22, (.33, 9.6, .55), (0, 7.4, .45), (.46, .56), 36), (t1, (.25, 9.2, .5), (0, 7.4, .45), (.48, .56), 40)])
    simpan("S02")


# ======================================================================= S03 INNAMAA: batu ginyal melotot
def S03():
    t0, t1 = new_scene("S03", "sore", .007)
    g, = props("PROP_Ginyal_Maneh")
    g.location, g.rotation_euler.z = (0, 7.4, 0), R(180)
    g.scale = (1.5,) * 3
    for o in tree(g):
        if "Putih" in o.name or "Pupil" in o.name:
            b = o.scale.copy()
            for t, k in ((t0, 1), (L(4, .15), 1.45), (L(4, .9), 1.45), (t1, 1.2)):
                key(o, "scale", t, V((b.x * k, b.y, b.z * k)) if "Putih" in o.name else V((b.x * (2 - k), b.y, b.z * (2 - k))))
        if "Mulut" in o.name:
            b = o.scale.copy()
            key(o, "scale", t0, b)
            key(o, "scale", L(4, .2), V((b.x * 1.7, b.y, b.z * 2.6)))
    getar(g, L(4, .15), L(4, .95), .012, .045)
    light("Key", "AREA", (1.1, 8.9, 1.3), (0, 7.4, .5), 45, (1, .8, .62), .6)
    light("Rim", "AREA", (-1.2, 6.5, 1.4), (0, 7.4, .5), 60, (1, .45, .3), .6)
    m = V((.08, 7.2, .43))
    cam([(t0, (.1, 9.4, .5), m, (.5, .62), 45), (L(4, .18), (.08, 8.55, .46), m, (.5, .60), 45), (t1, (.08, 8.45, .46), m, (.5, .60), 45)], m, 4)
    simpan("S03")


# ======================================================================= S04 Deyan Bonteng, KKN
def S04():
    t0, t1 = new_scene("S04", "siang", 0)
    cast(DEYAN=((0, 1.2, 0), 180))
    prop("DEYAN", smile=.9, brow_up=.5, t=t0)
    keyrig("DEYAN", t0)
    jalan("DEYAN", t0, t1, (.1, -.9, 0), (.1, 1.0, 0), .62, 20)
    light("Key", "AREA", (1.6, 3.6, 2.4), (0, .6, 1.2), 90, (1, .93, .82), 1)
    cam([(t0, (-.75, 2.6, 1.05), (.1, -.9, 1.58), (.60, .70), 40), (t1, (-.55, 3.3, 1.25), (.1, 1.0, 1.58), (.60, .69), 45)], (.1, .2, 1.4), 4)
    simpan("S04")


# ======================================================================= S05 keinjak lagi, dari samping: Deyan asyik main HP
def S05():
    t0, t1 = adegan_posko("S05")
    kx, ky = POSKO
    ti = L(6, .55)                                # sama dengan cue injak_kepala di buat_sfx.py
    c = ti - .13
    g, akhir = O["DEYAN_Rig"], V(O["DEYAN_Root"].location)
    prop("DEYAN", look_x=-.6, look_y=-.2, smile=.9, brow_up=.3, mouth_open=.1, t=t0)
    jalan("DEYAN", t0, ti - .42, akhir - V((0, .75, 0)), akhir, .50, 20)
    for b in ("thigh.L", "shin.L"):
        aim("DEYAN", b, (0, 0, -1), ti - .32)
    deyan_angkat_kaki(ANGKAT, ti - .16)
    deyan_angkat_kaki(INJAK, ti)
    deyan_angkat_kaki(INJAK, t1)
    for o in O:                                   # rumah yang ditempati kamera ke-2
        if o.name.startswith("DA_R1_"):
            o.hide_render = o.hide_viewport = True
    for n in ("PK_Plang", "PK_TeksPlang"):        # menutupi kepala Deyan di kamera pertama
        for f, h in ((F(t0), True), (F(c), False)):
            O[n].hide_render = h
            O[n].keyframe_insert("hide_render", frame=f)
    kades_muncul(c)
    kades_keinjak(ti)
    prop("BPK", eyes_open=0, mouth_open=.25, brow_worry=0, t=ti)
    prop("BPK", eyes_open=1, eye_look_y=.6, brow_worry=1, mouth_open=.9, t=ti + .14)
    prop("DEYAN", look_x=-.6, look_y=-.2, smile=.8, brow_up=.3, mouth_open=.1, t=ti + .25)
    prop("DEYAN", look_x=0, look_y=-1, smile=-.4, brow_up=1, mouth_open=.7, t=ti + .50)
    kp = g.pose.bones["head"]                      # baru sadar: menunduk melihat ke bawah
    kp.keyframe_insert("rotation_quaternion", frame=F(ti + .25))
    aim("DEYAN", "head", (0, -.62, 1), ti + .50)
    aim("DEYAN", "head", (0, -.55, 1), t1)
    p = V((kx, ky, LANTAI + .2))
    h = head("DEYAN")
    light("KeyDeyan", "AREA", (kx + .9, ky + 1.0, 2.1), h, 22, (1, .93, .82), .8)
    light("KeyKades", "AREA", p + V((1.5, .2, 1.3)), p + V((0, .2, 0)), 34, (1, .92, .8), .8)
    muka1 = akhir + V((0, .0, 1.50))
    tengah = p + V((0, -.02, .42))
    kamera((t0, [(t0, (kx + .25, ky + .95, 1.55), muka1 - V((0, .75, 0)), (.5, .62), 40), (c, (kx + .25, ky + 1.10, 1.55), muka1, (.5, .62), 40)], muka1, 3.5),
           (c, [(c, (kx + 2.25, ky - 1.30, .90), tengah, (.52, .47), 27), (t1, (kx + 2.02, ky - 1.20, .86), tengah, (.52, .47), 27)], tengah, 6))
    simpan("S05")


# ======================================================================= S06 18 penderitaan jadi kejadian (s06_derita.py)
def S06():
    import s06_derita
    s06_derita.S06()

# ======================================================================= S07 kabar sampai ke trio (kantin sekolah)
def S07():
    t0, t1 = new_scene("S07", "polos", 0, (.35, .40, .48), set_=False)
    append(r"D:\Anim\video\kalo-maneh-hamil-ban-stum\assets\env_sekolah\ENV_Sekolah.blend", ["ENV_Kantin"])
    upd()
    lo = [min((o.matrix_world @ V(c))[i] for o in bpy.data.collections["ENV_Kantin"].objects if o.type == "MESH" for c in o.bound_box) for i in range(3)]
    hi = [max((o.matrix_world @ V(c))[i] for o in bpy.data.collections["ENV_Kantin"].objects if o.type == "MESH" for c in o.bound_box) for i in range(3)]
    k = O["Kantin_Konter"]
    kb = [k.matrix_world @ V(c) for c in k.bound_box]
    print("KANTIN", lo, hi, "KONTER", [min(p[i] for p in kb) for i in range(3)], [max(p[i] for p in kb) for i in range(3)])
    x, y = sum(p.x for p in kb) / 8, min(p.y for p in kb) - 1.0
    cast(JULE=((x, y - .1, 0), 0), ASEP=((x + .46, y + .30, 0), -18), ABEL=((x - .46, y + .30, 0), 20))
    clay_pose("JULE", "idle", t0, Head=(R(12), 0, 0), Spine=(R(5), 0, 0))
    hp, = props("PROP_HP")
    h = head("JULE")
    hp.location = h + V((.02, -.30, -.30))
    face_to(hp, h)
    layar(hp, "Penuh")
    for s, sg in (("L", 1), ("R", -1)):
        reach("JULE", s, hp.location + V((sg * .05, .0, -.03)), t=t0)
    clay_pose("ASEP", "idle", t0, Head=(R(10), 0, R(14)), Spine=(R(8), 0, 0))
    te = L(8, .45)
    for P in ("JULE", "ASEP"):
        expr(P, "neutral", t0)
        expr(P, "kaget", te)
    O["JULE_Head"].rotation_euler.x = R(-4)
    O["JULE_Head"].keyframe_insert("rotation_euler", frame=F(te + .2))
    expr("ASEP", "ketawa", L(8, .75))
    prop("ABEL", blink=1, smile=.2, t=t0)
    turn("ABEL", "head", x=14, y=10, t=t0)
    keyrig("ABEL", t0)
    light("HPGlow", "POINT", hp.location + V((0, .08, .04)), None, 2.2, (.7, .95, .85), .08)
    light("Key", "AREA", (x + 1.4, y - 2.2, 2.5), (x, y, 1.3), 95, (1, .93, .84), 1.2)
    light("Isi", "AREA", (x - 2, y - 1.5, 1.6), (x, y, 1.2), 35, (.75, .85, 1), 1.2)
    light("Rim", "AREA", (x - .6, y + 1.0, 2.6), (x, y, 1.4), 40, (1, .85, .7), 1)
    cam([(t0, (x - .25, y - 2.75, 1.36), h, (.5, .64), 36), (te, (x - .2, y - 2.55, 1.36), h, (.5, .65), 36), (t1, (x - .12, y - 2.25, 1.38), h, (.5, .66), 36)], h, 4)
    simpan("S07")


# ======================================================================= S08 nekat lewat gapura
def trio_jalan(t0, t1, y0, y1, x=(-.75, 0, .75), rz=0):
    xs = dict(zip(("JULE", "ABEL", "ASEP"), x))
    cast(**{P: ((xs[P], y0, 0), rz) for P in xs})
    for P in xs:
        dy = dict(JULE=0, ABEL=.35, ASEP=.1)[P] * (-1 if rz else 1)
        if P == "ABEL":
            keyrig(P, t0)
        else:
            clay_pose(P, "idle", t0)
        jalan(P, t0, t1, (xs[P], y0 + dy, 0), (xs[P], y1 + dy, 0), .5 + .03 * (P == "ASEP"), 24)


def S08():
    t0, t1 = new_scene("S08", "sore", .007)
    trio_jalan(t0, t1, 9.6, 5.8)
    expr("JULE", "ketawa", t0)
    expr("ASEP", "ketawa", t0)
    O["JULE_Shoulder_R"].rotation_euler = (R(-105), 0, R(-8))      # Jule menunjuk ke depan
    prop("ABEL", blink=.75, smile=.1, t=t0)
    light("Key", "AREA", (1.5, 3.4, 2.3), (0, 6.5, 1.2), 130, (1, .80, .62), 1.2)
    tanpa_kabut(light("Rim", "AREA", (-1.5, 11, 3), (0, 7, 1.2), 160, (1, .5, .3), 1.5))
    cam([(t0, (.55, 4.6, .55), (0, 9.6, 1.5), (.5, .54), 30), (t1, (.35, 2.6, .75), (0, 5.8, 1.45), (.5, .64), 32)], (0, 6.4, 1.2), 5)
    simpan("S08")


# ======================================================================= S09 igauan Arab: kucing kecil di taman
def S09():
    t0, t1 = new_scene("S09", "sore", .007)
    cast(ABEL=((-1.25, 4.6, 0), 12))
    prop("ABEL", blink=1, smile=.4, brow_up=-.2, t=t0)
    turn("ABEL", "head", x=8, y=-12)
    keyrig("ABEL", t0)
    n = 9
    for i in range(n + 1):
        prop("ABEL", mouth_open=.55 if i % 2 else .1, t=L(10, i / n))
    prop("ABEL", mouth_open=0, t=t1)
    napas("ABEL", t0, t1, 3, 2.0)
    append(r"D:\Anim\video\jule-ngecas-pusar\assets\chr_pendukung\CHR_Pendukung.blend", ["CHR_cat"])
    c = O["CAT_Root"]
    col = bpy.context.scene.collection
    C.cylinder("Tunggul", (-.74, 4.35, .46), (0, 0, 0), .24, .92, clay("Tunggul", (.33, .19, .10), .8, 0), None, col, .02)
    c.location, c.rotation_euler, c.scale = (-.74, 4.35, .92), (0, 0, R(-25)), (.8,) * 3
    for i in range(7):
        key(c, "location", L(10, i / 6), (-.74, 4.35, .92 + (.10 if i % 2 else 0)))
        key(c, "rotation_euler", L(10, i / 6), (0, 0, R(-25 + (16 if i % 2 else -10))))
    warna = [(.95, .25, .35), (1, .75, .1), (.9, .4, .85)]
    RN = random.Random(4)
    for k in range(26):                      # taman bunga
        x, y, h = RN.uniform(-1.9, .3), RN.uniform(3.2, 4.0), RN.uniform(.25, .75)
        C.cylinder(f"Bt{k}", (x, y, h / 2), (0, 0, 0), .006, h, clay("Batang", (.12, .32, .08), .7, 0), None, col, 0, 6)
        m = clay(f"Bunga{k % 3}", warna[k % 3], .5, .1)
        for q in range(5):
            C.sphere(f"Bg{k}{q}", (x + .032 * math.cos(q * 1.257), y - .01, h + .032 * math.sin(q * 1.257)), (.022, .012, .022), m, None, col, 0, segs=8, rings=6)
        C.sphere(f"Bp{k}", (x, y - .018, h), (.016,) * 3, clay("Putik", (1, .8, .15), .5), None, col, 0, segs=8, rings=6)
    h = head("ABEL")
    light("Key", "AREA", (.3, 2.4, 2.2), h, 75, (1, .85, .7), .8)
    light("Rim", "AREA", (-2.2, 6.0, 2.4), h, 70, (1, .5, .35), .8)
    cam([(t0, (-.95, 1.95, 1.32), h, (.31, .70), 36), (t1, (-.95, 2.15, 1.30), h, (.31, .70), 36)], h, 4)
    simpan("S09")


# ======================================================================= S10 kabut menyergap, lampu mati satu-satu
def S10():
    t0, t1 = new_scene("S10", "malam", .03)
    trio_jalan(t0, L(11, .55), 4.4, 3.1, (-.62, 0, .62))
    for P in ("JULE", "ASEP"):
        clay_pose(P, "shock", L(11, .7), Head=(R(-4), 0, R(12 if P == "JULE" else -12)))
        expr(P, "neutral", t0)
        expr(P, "kaget", L(11, .6))
    fog_key(t0, .03)
    fog_key(L(11, .35), .04)
    fog_key(L(11, .75), .17)
    mats = {}
    for i, (nm, k) in enumerate((("DA_LampuJalan2", .52), ("DA_LampuJalan1", .68), ("DA_LampuJalan0", .86))):
        l, t = O[nm].data, L(11, k)
        for tt, e in ((t0, 80), (t - .12, 80), (t - .08, 15), (t - .04, 90), (t, 0)):
            l.energy = e
            l.keyframe_insert("energy", frame=F(tt))
        b = O[nm.replace("LampuJalan", "LampuBohlam")]
        m = b.active_material.copy()
        b.material_slots[0].material = m
        s = next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
        for tt, e in ((t - .02, 30), (t, .02)):
            s.default_value = e
            s.keyframe_insert("default_value", frame=F(tt))
    s = next(n for n in bpy.data.materials["DA_Jendela"].node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    for tt, e in ((L(11, .60), 5), (L(11, .62), .02)):
        s.default_value = e
        s.keyframe_insert("default_value", frame=F(tt))
    light("RimBulan", "AREA", (1.8, 6.5, 3.6), (0, 3.4, 1.2), 95, (.45, .6, 1), 1.2)
    cam([(t0, (.5, 7.3, 1.75), (0, 4.4, 1.5), (.5, .56), 32), (t1, (.35, 6.3, 1.55), (0, 3.1, 1.5), (.5, .60), 35)])
    simpan("S10")


# ======================================================================= trio malam + HP (S11, S13, S14)
TRIO = dict(JULE=((-.55, 2.75, 0), 14), ABEL=((0, 3.0, 0), 0), ASEP=((.55, 2.75, 0), -14))


def hp_trio(t, status):
    hp, = props("PROP_HP")
    out = {}
    for P in ("JULE", "ABEL", "ASEP"):
        q = hp if P == "JULE" else dup(hp, f"HP_{P}")
        f, s = axes(P)
        h = head(P)
        q.location = h + f * .36 - s * .10 + V((0, 0, -.30))
        face_to(q, h)
        tgt = q.location + V((0, 0, -.045)) - f * .01
        if P == "ABEL":
            ik(P, "R", tgt - f * .06, (-.6, .3, -1), (.1, -.7, .7), t)
        else:
            reach(P, "R", tgt, ((-70, 0, 0), -55), t)
        layar(q, status)
        g = light(f"Layar_{P}", "POINT", q.location + (h - q.location) * .32, None, 3.2, (.6, .75, 1), .05)
        out[P] = (q, g)
    return out


def S11():
    t0, t1 = new_scene("S11", "malam", .07)
    for n in ("DA_LampuJalan0", "DA_LampuJalan1", "DA_LampuJalan2"):
        O[n].hide_render = True
    for n in ("DA_Bohlam", "DA_Jendela"):
        next(k for k in bpy.data.materials[n].node_tree.nodes if k.type == "EMISSION").inputs["Strength"].default_value = .02
    cast(**TRIO)
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0, Head=(R(12), 0, 0))
    turn("ABEL", "head", x=10)
    keyrig("ABEL", t0)
    prop("ABEL", blink=.5, smile=0, t=t0)
    hp = hp_trio(t0, "Penuh")
    for i, P in enumerate(("JULE", "ASEP", "ABEL")):
        q, g = hp[P]
        t = L(12, .40 + i * .07)
        layar(q, "Penuh", t0)
        layar(q, "Lowbat", t)
        for tt, e, c in ((t0, 3.2, (.6, .85, .9)), (t - .02, 3.2, (.6, .85, .9)), (t, 5.0, (1, .12, .06)), (L(12, .82), 3.2, (1, .12, .06)), (t1, 1.3, (1, .10, .05))):
            g.data.energy, g.data.color = e, c
            g.data.keyframe_insert("energy", frame=F(tt))
            g.data.keyframe_insert("color", frame=F(tt))
        if P != "ABEL":
            expr(P, "neutral", t0)
            expr(P, "kaget", t + .1)
    prop("ABEL", brow_up=0, t=L(12, .5))
    prop("ABEL", brow_up=1, blink=.1, mouth_open=.4, t=L(12, .6))
    light("Bulan", "AREA", (1.5, 5.0, 3.2), (0, 2.9, 1.3), 60, (.4, .55, 1), 1)
    light("Isi", "AREA", (0, .4, 2.2), (0, 2.9, 1.3), 9, (.5, .6, 1), 1.5)
    h = head("ABEL")
    q = dup(O["PROP_HP"], "HP_CloseUp")                # HP khusus sisipan, jauh dari set supaya tangan tidak menutup angka
    q.location = (0, 0, 40)
    upd()
    face_to(q, (0, -1, 40.15))
    layar(q, "Lowbat")
    light("CloseUp", "AREA", (-.5, -.5, 40.5), (0, 0, 40), 4, (.45, .6, 1), .4)
    upd()
    tc = L(12, .52)                       # potongan di dalam shot: layar 1% dari sudut pandang Jule
    hj = head("JULE")
    co = cam([(t0, (0, .55, 1.42), h, (.5, .66), 32), (tc - .017, (0, .85, 1.42), h, (.5, .66), 32),
              (tc, q.location + V((.05, -.34, .06)), q.location, (.5, .60), 45), (L(12, .70), q.location + V((.03, -.28, .05)), q.location, (.5, .60), 45),
              (L(12, .70) + .017, (.15, 1.0, 1.25), h, (.5, .66), 32), (t1, (.10, 1.25, 1.28), h, (.5, .66), 32)])
    interp_all(co, "LINEAR")
    for idb in (co, co.data):              # lompatan jatuh DI ANTARA dua frame supaya motion blur tidak mengoles potongannya
        for fc in fcurves(idb):
            for kp in fc.keyframe_points:
                x = int(round(kp.co.x))
                for a, b in ((F(tc - .017), F(tc)), (F(L(12, .70)), F(L(12, .70) + .017))):
                    if x in (a, b):
                        kp.co.x = b - .51 if x == a else b - .49
            fc.update()
    simpan("S11")


# ======================================================================= S12 kilas balik: sarapan power bank
def powerbank():
    append(r"D:\Anim\Assets\powerbank-boneka\powerbank_boneka.blend", ["PB_PowerBank"])
    r = O["PB_Root"]
    r["warna"], r["led"] = 0, 4
    r.update_tag()
    return r


def S12():
    t0, t1 = new_scene("S12", "siang", 0)
    cast(ABEL=((0, -.2, 0), 180))
    col = bpy.context.scene.collection
    C.APPLY_BOX_SCALE = True
    C.box("Meja", (0, .42, .86), (1.5, .72, .05), clay("KayuMeja", (.40, .21, .09), .5, 0), col, bevel=.012)
    C.box("Taplak", (0, .42, .888), (.62, .52, .006), clay("Taplak", (.80, .16, .14), .8, 0), col, bevel=.002)
    m, = props("PROP_Mangkok")
    m.location, m.scale = (.02, .42, .892), (1.35,) * 3
    p = powerbank()
    p.location, p.rotation_euler, p.scale = (.02, .43, .955), (R(10), R(-7), R(180)), (2.0,) * 3
    for i in range(9):
        key(p, "location", L(13, i / 8), (.02, .43, .955 + (.014 if i % 2 else 0)))
        key(p, "rotation_euler", L(13, i / 8), (R(10), R(-7 if i % 2 else 5), R(180)))
    # mukbang: tumpukan power bank warna-warni di kiri kanan mangkuk
    B = 1.95
    WR = dict(pink=(.90, .22, .42), biru=(.10, .34, .85), kuning=(.95, .66, .06), hijau=(.12, .62, .30), ungu=(.42, .20, .78), oranye=(.95, .33, .05), hitam=(.03, .03, .04), tosca=(.06, .62, .62))

    def pb(n, warna, loc, rot):
        q = dup(p, f"PB_{n}")
        q.animation_data_clear()
        q.scale = (B,) * 3
        q.location, q.rotation_euler = loc, tuple(R(a) for a in rot)
        for o in tree(q):
            if o.type == "LIGHT" or any(k in o.name for k in ("Kabel", "Pendar", "Tali")):
                o.hide_render = o.hide_viewport = True
            for sl in getattr(o, "material_slots", ()):
                if sl.material and sl.material.name.startswith("PB_Shell"):
                    mt = bpy.data.materials.get(f"Shell_{warna}")
                    if not mt:
                        mt = sl.material.copy()
                        mt.name = f"Shell_{warna}"
                        for nd in mt.node_tree.nodes:
                            if nd.type == "BSDF_PRINCIPLED":
                                for lk in list(nd.inputs[0].links):
                                    mt.node_tree.links.remove(lk)
                                nd.inputs[0].default_value = (*WR[warna], 1)
                    sl.link = "OBJECT"
                    sl.material = mt
        return q
    tb_ = .0262 * B
    for j, (x, y, ws) in enumerate(((.31, .30, ("biru", "kuning", "pink", "hijau", "ungu")), (-.31, .30, ("ungu", "oranye", "tosca", "pink")), (.24, .62, ("hitam", "oranye")), (-.24, .62, ("kuning", "biru")))):
        for i, wn in enumerate(ws):
            pb(f"T{j}{i}", wn, (x + (.012 if i % 2 else -.012), y, .888 + tb_ * (i + .5)), (-90, 0, 180 + (9, -12, 6, -8)[(i + j) % 4]))
    keyrig("ABEL", t0)
    turn("ABEL", "head", x=16)
    keyrig("ABEL", t0)
    prop("ABEL", smile=.8, blink=.1, mouth_open=0, brow_up=.3, look_y=-.8, t=t0)
    prop("ABEL", smile=.9, blink=.1, mouth_open=.15, brow_up=.6, look_y=-.8, t=L(13, .55))
    prop("ABEL", smile=.6, blink=0, mouth_open=1, brow_up=1, look_y=-.9, t=L(13, .95))
    # sendok di tangan kanan
    s = C.empty("Sendok", (0, 0, 0), None, col, .02)
    logam = C.make_glossy_mat("Logam", (.7, .7, .72), .18)
    logam.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    C.capsule("SendokGagang", (0, 0, 0), (0, 0, 0), .006, .17, logam, s, col, 1, 10)
    C.sphere("SendokKepala", (0, 0, .105), (.024, .010, .034), logam, s, col, 1)
    for t, z in ((t0, 1.12), (L(13, .5), 1.10), (L(13, .95), 1.22)):
        w = V((.26, .22, z))
        ik("ABEL", "R", w, (-.8, .2, -.8), (.2, -.8, .5), t)
        key(s, "location", t, handw("ABEL", "R") + V((-.02, .03, .05)))
        key(s, "rotation_euler", t, (R(-18), R(-28), 0))
    ql = pb("Tangan", "pink", (0, 0, 0), (0, 0, 180))   # satu lagi sudah siap di tangan kiri
    for t, z in ((t0, 1.13), (L(13, .5), 1.17), (L(13, .95), 1.13)):
        ik("ABEL", "L", (-.22, .20, z), (.8, .2, -.8), (-.1, -.7, .7), t)
        key(ql, "location", t, handw("ABEL", "L") + V((-.01, .07, .06)))
        key(ql, "rotation_euler", t, (R(8), R(12), R(172)))
    light("Key", "AREA", (1.4, 2.0, 2.2), (0, .1, 1.2), 70, (1, .93, .8), .9)
    light("Isi", "AREA", (-1.6, 1.6, 1.4), (0, .1, 1.2), 25, (.8, .88, 1), 1)
    h = head("ABEL")
    cam([(t0, (-.16, 2.40, 1.36), h, (.52, .73), 42), (L(13, .5), (-.12, 2.15, 1.34), h, (.52, .74), 42), (t1, (-.10, 1.98, 1.33), h, (.52, .75), 42)], h + V((0, .25, 0)), 6)
    simpan("S12")


# ======================================================================= S13 ngecas di puser Abel
def puser_abel(t0, colok, glow=26):
    """Cahaya pink + siluet power bank di balik kaos + tiga kabel ke tiga HP."""
    g = O["ABEL_Rig"]
    upd()
    f, s = axes("ABEL")
    p = O["ABEL_Root"].matrix_world @ V((0, -.135, .99))
    col = bpy.context.scene.collection
    m = emit("PuserPendar", (1, .16, .48), 7, .55)
    d = C.sphere("PuserPendar", p + f * -.012, (.075, .02, .075), m, None, col, 1)
    c = C.sphere("PuserInti", p + f * .002, (.026, .014, .026), emit("PuserInti", (1, .45, .7), 22), None, col, 1)
    l = light("PuserLampu", "POINT", p + f * .22, None, glow, (1, .25, .55), .1)
    for t, k in ((t0, .02), (colok - .1, .02), (colok + .25, 1.25), (colok + .6, 1)):
        for o, b in ((d, V((.075, .02, .075))), (c, V((.026, .014, .026)))):
            key(o, "scale", t, b * k)
        l.data.energy = glow * k
        l.data.keyframe_insert("energy", frame=F(t))
    return p, f


def S13():
    t0, t1 = new_scene("S13", "malam", .05)
    for n in ("DA_LampuJalan0", "DA_LampuJalan1", "DA_LampuJalan2"):
        O[n].hide_render = True
    cast(**TRIO)
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0, Head=(R(8), 0, R(-14 if P == "JULE" else 14)))
        expr(P, "kaget", t0)
        expr(P, "ketawa", L(14, .6))
    keyrig("ABEL", t0)
    prop("ABEL", blink=.2, smile=.3, brow_up=.4, t=t0)
    prop("ABEL", blink=.45, smile=.9, brow_up=.2, t=L(14, .6))
    hp = hp_trio(t0, "Lowbat")
    p, f = puser_abel(t0, L(14, .22))
    for i, P in enumerate(("JULE", "ASEP", "ABEL")):
        q, g = hp[P]
        b = q.location + V((0, 0, -.118))
        side = dict(JULE=-.12, ABEL=.03, ASEP=.12)[P]
        k = kabel(f"Kabel_{P}", [p, p + f * .10 + V((side * .4, 0, -.02)), p + f * .16 + V((side, 0, -.20)), (p + b) / 2 + V((0, -.05, -.24)), b + V((0, -.01, -.12)), b], .0065, (1, .5, .72), .5)
        k.data.bevel_factor_end = 0
        t = L(14, .22 + i * .1)
        for tt, v in ((t - .02, 0.), (t + .55, 1.)):
            k.data.bevel_factor_end = v
            k.data.keyframe_insert("bevel_factor_end", frame=F(tt))
        layar(q, "Lowbat", t0)
        layar(q, "Penuh", t + .62)
        for tt, e, c in ((t + .60, 2.0, (1, .12, .06)), (t + .62, 4.5, (.35, 1, .55))):
            g.data.energy, g.data.color = e, c
            g.data.keyframe_insert("energy", frame=F(tt))
            g.data.keyframe_insert("color", frame=F(tt))
    light("Bulan", "AREA", (1.5, 5.0, 3.2), (0, 2.9, 1.3), 60, (.4, .55, 1), 1)
    light("Isi", "AREA", (0, .4, 2.2), (0, 2.9, 1.3), 14, (.6, .65, 1), 1.5)
    cam([(t0, (.10, .35, 1.12), p, (.5, .48), 34), (L(14, .30), (.08, 1.35, 1.05), p, (.5, .52), 36), (L(14, .55), (.08, 1.25, 1.05), p, (.5, .52), 36), (t1, (.10, .05, 1.14), p, (.5, .47), 34)])
    simpan("S13")


# ======================================================================= S14 senter nyala, wajah pucat mendekat
def gelapkan():
    for n in ("DA_LampuJalan0", "DA_LampuJalan1", "DA_LampuJalan2"):
        O[n].hide_render = True
    for n in ("DA_Bohlam", "DA_Jendela"):
        next(k for k in bpy.data.materials[n].node_tree.nodes if k.type == "EMISSION").inputs["Strength"].default_value = .02


def S14():
    t0, t1 = new_scene("S14", "malam", .06)
    gelapkan()
    cast(SUNDEL=((0, -4.5, 0), 180))
    prop("SUNDEL", blink=.25, creepy_smile=.0, ghost_eyes=0, brow_angry=.2, t=t0)
    keyrig("SUNDEL", t0)
    r = O["SUNDEL_Root"]
    tn, tm = L(15, .22), L(15, .52)
    ey = 2.55
    key(r, "location", t0, (.05, -4.5, .06))
    key(r, "location", L(15, .40), (.05, -3.6, .08))
    key(r, "location", tm, (.04, .9, .05), interp="BEZIER")
    key(r, "location", tm + .45, (.03, ey - .62, .03))
    key(r, "location", t1, (.03, ey - .55, .03))
    prop("SUNDEL", creepy_smile=0, t=tm)
    prop("SUNDEL", creepy_smile=.55, t=t1)
    turn("SUNDEL", "head", y=14, t=t1)
    for i, x in enumerate((-.35, .06, .40)):
        s = spot_hp(f"Senter{i}", (x, ey - .1, 1.15), (x * .4, -4, 1.75), 0, 30)
        for t, e in ((tn + i * .12 - .02, 0), (tn + i * .12, 170), (tm + .1, 170), (tm + .5, 9)):
            s.data.energy = e
            s.data.keyframe_insert("energy", frame=F(t))
    w = light("Wajah", "AREA", (.45, ey + .1, 1.05), (0, ey - .6, 1.5), 0, (.85, .92, 1), .35)
    for t, e in ((tm, 0), (tm + .45, 5)):
        w.data.energy = e
        w.data.keyframe_insert("energy", frame=F(t))
    light("Rim", "AREA", (-.9, ey - 1.5, 2.2), (0, ey - .6, 1.4), 26, (.35, .5, 1), .6)
    e1 = V((.03, ey - .55, 1.52))
    cam([(t0, (.02, ey + .12, 1.50), (0, -4, 1.45), (.5, .60), 28), (tm, (.02, ey + .10, 1.50), (0, -2, 1.48), (.5, .62), 28), (tm + .45, (.02, ey + .06, 1.50), e1, (.5, .64), 30),
         (t1, (.02, ey + .06, 1.50), e1, (.5, .645), 30)], e1, 5)
    simpan("S14")


# ======================================================================= S15 mata putih polos, tawa
def S15():
    t0, t1 = new_scene("S15", "malam", .06)
    gelapkan()
    cast(SUNDEL=((0, 1.9, 0), 180))
    prop("SUNDEL", blink=.0, ghost_eyes=0, creepy_smile=.5, t=t0)
    prop("SUNDEL", ghost_eyes=1, creepy_smile=.6, t=L(16, .22))
    for i in range(9):
        prop("SUNDEL", mouth_open=(.9 if i % 2 else .3), creepy_smile=1, t=L(16, .45 + i * .06))
    prop("SUNDEL", mouth_open=.4, t=t1)
    turn("SUNDEL", "head", y=10)
    keyrig("SUNDEL", t0)
    b = O["SUNDEL_Rig"].pose.bones["head"]
    q = b.rotation_quaternion.copy()
    for i in range(13):
        b.rotation_quaternion = q @ Quaternion((1, 0, 0), R(3.2 if i % 2 else -2))
        b.keyframe_insert("rotation_quaternion", frame=F(L(16, .42) + i * .13))
    h = head("SUNDEL")
    light("Bawah", "AREA", h + V((.15, .55, -.45)), h, 7, (.85, .93, 1), .3)
    light("Rim", "AREA", h + V((-.6, -.6, .5)), h, 22, (.5, .3, 1), .4)
    light("Rim2", "AREA", h + V((.7, -.5, .3)), h, 14, (.3, .55, 1), .4)
    m = V((-.0, 2.05, 1.52))
    cam([(t0, (.02, 2.90, 1.48), m, (.55, .66), 60), (L(16, .4), (.02, 2.84, 1.48), m, (.55, .66), 60), (t1, (.04, 3.00, 1.40), m, (.52, .67), 54, 6)], m, 5)
    simpan("S15")


# ======================================================================= S16 menutup jalan keluar, punggung bolong
def belatung(P0, n=9, rad=.062):
    b, = props("PROP_Belatung")
    out = []
    for k in range(n):
        q = b if k == 0 else dup(b, f"Belatung{k}")
        a = k / n * math.tau + .3 * (k % 2)
        q.location = V(P0) + V((rad * math.cos(a), .012 * (k % 3) - .008, rad * math.sin(a)))
        q.rotation_euler = (R(-90), 0, a)
        q.scale = (1.15,) * 3
        out.append(q)
    return out


def S16():
    t0, t1 = new_scene("S16", "malam", .05)
    gelapkan()
    cast(SUNDEL=((0, 6.3, .06), 180))
    prop("SUNDEL", hair_reveal=0, hair_float=.1, t=t0)
    prop("SUNDEL", hair_reveal=1, hair_float=.35, t=L(17, .62))
    keyrig("SUNDEL", t0)
    r = O["SUNDEL_Root"]
    upd()
    hole = O["SUNDEL_Rig"].matrix_world @ V((0, .10, .985))
    for q in belatung(hole):
        q.parent = None
        a0 = q.rotation_euler.copy()
        for i in range(8):
            a0.z += R(9 if i % 2 else -9)
            key(q, "rotation_euler", t0 + (t1 - t0) * i / 7, a0)
    hitam = C.sphere("LubangHitam", hole + V((0, .035, 0)), (.074, .012, .074), clay("LubangHitam", (.002, .001, .002), 1, 0), None, bpy.context.scene.collection, 1)
    light("LubangKey", "AREA", hole + V((-.6, -.9, .5)), hole, 0, (.8, .88, 1), .3)
    kl = O["LubangKey"].data
    for t, e in ((L(17, .45), 0), (L(17, .72), 9)):
        kl.energy = e
        kl.keyframe_insert("energy", frame=F(t))
    light("Gerbang", "SPOT", (0, 11, 4.2), (0, 5, .6), 900, (.45, .60, 1), .25, 46)
    s = spot_hp("Senter", (.25, 2.6, 1.35), hole, 60, 26)
    light("Isi", "AREA", (-1.4, 4.2, 1.9), (0, 6.3, 1.1), 10, (.5, .65, 1), .8)
    h = V((0, 6.3, 1.5))
    cam([(t0, (.25, 1.9, 1.35), h, (.5, .60), 32), (L(17, .45), (.20, 2.7, 1.30), h, (.5, .63), 32), (L(17, .72), (.10, 5.15, 1.12), hole, (.5, .60), 42), (t1, (.08, 5.42, 1.10), hole, (.5, .60), 45)])
    simpan("S16")


# ======================================================================= S17 tangan dingin di leher Abel
def S17():
    t0, t1 = new_scene("S17", "malam", .06)
    gelapkan()
    cast(ABEL=((0, 3.0, 0), 0), SUNDEL=((.15, 3.30, .20), 0))
    keyrig("ABEL", t0)
    O["SUNDEL_Root"].scale = (1.08,) * 3
    prop("SUNDEL", ghost_eyes=1, creepy_smile=.35, blink=0, t=t0)
    prop("ABEL", blink=.45, smile=.2, brow_up=0, t=t0)
    ti = L(18, .30)
    prop("ABEL", blink=.45, brow_up=0, mouth_open=0, smile=.2, look_x=0, t=ti - .1)
    prop("ABEL", blink=0, brow_up=1, smile=0, mouth_open=0, look_x=.8, t=ti + .2)
    n = V((0, 3.0, 1.335))                       # leher Abel
    keyrig("SUNDEL", t0)
    turn("SUNDEL", "head", x=6, y=16, t=t0)
    for s, sg in (("L", 1), ("R", -1)):
        ik("SUNDEL", s, n + V((sg * .30, .10, -.12)), (sg, .2, -.2), (-sg * .3, -1, .2), t0)
        ik("SUNDEL", s, n + V((sg * .30, .06, -.10)), (sg, .2, -.2), (-sg * .3, -1, .2), ti - .5)
        ik("SUNDEL", s, n + V((sg * .150, -.055, -.02)), (sg, .1, -.45), (-sg * .62, -.75, .05), ti)
        ik("SUNDEL", s, n + V((sg * .150, -.055, -.02)), (sg, .1, -.45), (-sg * .62, -.75, .05), t1)
    for i in range(12):                          # "Jangan pulang... beliin dulu nasi koneng."
        prop("SUNDEL", mouth_open=.6 if i % 2 else .1, t=L(18, .60 + i * .034))
    prop("SUNDEL", mouth_open=0, t=t1)
    turn("ABEL", "head", x=-5, y=6, t=ti + .2)
    h = head("ABEL")
    light("Key", "AREA", h + V((-.8, -1.1, -.15)), h, 17, (.80, .90, 1), .5)
    light("Rim", "AREA", h + V((1.0, 1.0, .7)), h + V((0, .2, 0)), 45, (.40, .5, 1), .6)
    light("Pink", "POINT", V((0, 2.65, 1.0)), None, 5, (1, .25, .55), .1)
    cam([(t0, (-.12, 1.45, 1.40), h, (.42, .62), 45), (ti, (-.10, 1.55, 1.40), h, (.42, .60), 45), (t1, (-.10, 1.42, 1.43), h, (.42, .60), 45, 5)], h, 4)
    simpan("S17")


# ======================================================================= ending naskah final
URUT = ("JULE", "ABEL", "ASEP")


def tanpa_kaki(P):
    if P in RIGGED:
        for o in O:
            if any(o.name.startswith(f"ABL_{k}") for k in ("Leg_", "CelanaKaki", "KausKaki", "Sandal", "SakuCargo")):
                o.hide_render = o.hide_viewport = True
    else:
        for o in O:
            if any(o.name.startswith(f"{P}_{k}_") for k in ("Thigh", "KneeCap", "Shin", "Shoe", "Sole")):
                o.hide_render = o.hide_viewport = True


def lengan(P, kiri, kanan, t=None, lebar=8):
    """Sudut ayun lengan (derajat): 0 = turun, 90 = ke depan, 175 = lurus ke atas."""
    for s, a, sg in (("L", kiri, 1), ("R", kanan, -1)):
        if P in RIGGED:
            d = (sg * lebar / 50, -math.sin(R(a)), -math.cos(R(a)))
            aim(P, f"upperarm.{s}", d, t)
            aim(P, f"forearm.{s}", (sg * .02, -math.sin(R(a + 12)), -math.cos(R(a + 12))), t)
            aim(P, f"hand.{s}", (0, -math.sin(R(a + 12)), -math.cos(R(a + 12))), t)
        else:
            o, e = O[f"{P}_Shoulder_{s}"], O[f"{P}_Elbow_{s}"]
            o.rotation_euler, e.rotation_euler = (R(-a), R(-sg * lebar), 0), (R(-12), 0, 0)
            if t is not None:
                o.keyframe_insert("rotation_euler", frame=F(t))
                e.keyframe_insert("rotation_euler", frame=F(t))


def ayun(P, t0, t1, tengah, amp, per=.26):
    for i in range(int((t1 - t0) / (per / 2)) + 2):
        s = 1 if i % 2 else -1
        lengan(P, tengah + amp * s, tengah - amp * s, t0 + i * per / 2)


def lari_melayang(P, t0, t1, p0, p1, per=.26, amp=.05):
    n = max(2, int((t1 - t0) / (per / 2)))
    for i in range(n + 1):
        key(O[f"{P}_Root"], "location", t0 + (t1 - t0) * i / n, V(p0).lerp(V(p1), i / n) + V((0, 0, amp * (i % 2))))


def tanpa_kabut(l):
    """Lampu yang menghadap kamera tidak boleh terlihat sebagai kotak menyala di kabut."""
    l.data.volume_factor, l.visible_camera = 0, False
    return l


def kaki(y, t0, t1, x=(-.75, 0, .75), rz=180, per=.34, lompat=0.):
    """Tiga pasang kaki yang ditinggal: ujung sandal mengetuk tidak sabar."""
    append(ASET / "PROP_Kaki.blend", [f"PROP_Kaki_{P}" for P in URUT])
    for j, (P, xx) in enumerate(zip(URUT, x)):
        r = O[f"KAKI_{P}"]
        r.location, r.rotation_euler = (xx, y, 0), (0, 0, R(rz))
        o = O[f"KAKI_{P}_{'L' if j % 2 else 'R'}"]
        tt = O[f"{o.name}_Tutup"]
        tt.parent, tt.matrix_parent_inverse = o, Matrix()
        for i in range(int((t1 - t0) / (per / 2)) + 2):
            key(o, "rotation_euler", t0 + i * per / 2 + j * .05, (R(-13 if i % 2 else 0), 0, 0))
            if lompat:
                key(r, "location", t0 + i * per / 2 + j * .05, (xx, y, lompat * (i % 2)))


# ======================================================================= S18 lari terbirit-birit
def S18():
    t0, t1 = new_scene("S18", "malam", .03)
    gelapkan()
    xs = (-.80, 0, .80)
    cast(SUNDEL=((.1, .2, 0), 180), **{P: ((x, 2.2, 0), 180) for P, x in zip(URUT, xs)})
    keyrig("SUNDEL", t0)
    prop("SUNDEL", ghost_eyes=1, creepy_smile=.6, blink=0, t=t0)
    for s, sg in (("L", 1), ("R", -1)):
        aim("SUNDEL", f"upperarm.{s}", (sg * .35, -1, .05))
        aim("SUNDEL", f"forearm.{s}", (0, -1, .15))
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0, Spine=(R(9), 0, 0))
        expr(P, "kaget", t0)
    prop("ABEL", blink=0, brow_up=1, mouth_open=.8, smile=0, t=t0)
    for j, (P, x) in enumerate(zip(URUT, xs)):
        jalan(P, t0, t1, (x, 2.0 + .25 * (j == 1), 0), (x * .95, 8.9 + .3 * (j == 1), 0), .30, 42)
        ayun(P, t0 + j * .04, t1, 150, 24)
    light("Key", "AREA", (1.2, 12.4, 2.4), (0, 7.5, 1.2), 170, (1, .84, .68), 1)
    tanpa_kabut(light("Rim", "AREA", (-1.6, -.5, 3.2), (0, 4, 1.2), 160, (.42, .56, 1), 1.2))
    cam([(t0, (.45, 10.6, .75), (0, 2.6, 1.35), (.5, .60), 32), (t1, (.30, 12.2, .85), (0, 8.9, 1.35), (.5, .62), 32)], (0, 7.5, 1.2), 6)
    simpan("S18")


# ======================================================================= S19 sekitar tidak dipedulikan: badan melayang tanpa kaki
def badan_lari(t0, t1, y0, y1, rz, muka_="ketawa"):
    xs = (-.66, 0, .66)
    cast(**{P: ((x, y0, 0), rz) for P, x in zip(URUT, xs)})
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0, Spine=(R(7), 0, 0))
        expr(P, muka_, t0)
    prop("ABEL", blink=.1, brow_up=.4, mouth_open=.5, smile=.8, t=t0)
    for j, (P, x) in enumerate(zip(URUT, xs)):
        tanpa_kaki(P)
        z = .34 if P == "JULE" else 0           # rok Jule diangkat supaya terlihat kosong di bawahnya
        lari_melayang(P, t0, t1, (x, y0, z), (x, y1, z))
        ayun(P, t0 + j * .04, t1, 45, 40)
    return xs


def S19():
    t0, t1 = new_scene("S19", "malam", .02)
    badan_lari(t0, t1, 10.0, 13.6, 180)
    tr = 120.80                                     # "ternyata..."
    y = lambda t: 10.0 + 3.6 * (t - t0) / (t1 - t0)  # noqa: E731
    for P in ("JULE", "ASEP"):
        expr(P, "kaget", tr + .32)
        O[f"{P}_Head"].rotation_euler.x = 0
        O[f"{P}_Head"].keyframe_insert("rotation_euler", frame=F(tr + .05))
        O[f"{P}_Head"].rotation_euler.x = R(24)
        O[f"{P}_Head"].keyframe_insert("rotation_euler", frame=F(tr + .30))
    k = light("Key", "AREA", (1.1, y(t0) + 2.6, 2.2), (0, y(t0), 1.2), 85, (1, .86, .72), 1)
    r = light("Rim", "AREA", (-1.4, y(t0) - 1.8, 2.6), (0, y(t0), 1.0), 110, (.42, .56, 1), 1)
    for o in (k, r):
        b = V(o.location)
        key(o, "location", t0, b, interp="LINEAR")
        key(o, "location", t1, b + V((0, 3.6, 0)), interp="LINEAR")
    a = lambda t, d, z: (.12, y(t) + d, z)  # noqa: E731
    co = cam([(t0, a(t0, 3.0, 1.42), (0, y(t0), 1.45), (.5, .64), 34), (tr, a(tr, 2.9, 1.42), (0, y(tr), 1.45), (.5, .64), 34),
              (tr + .30, a(tr + .30, 4.0, .62), (0, y(tr + .30), 1.45), (.5, .72), 32), (t1, a(t1, 4.2, .58), (0, y(t1), 1.45), (.5, .72), 32)])
    interp_all(co, "LINEAR")
    simpan("S19")


# ======================================================================= S20 kakinya masih berdiri di gapura
def S20():
    t0, t1 = new_scene("S20", "malam", .035)
    cast(SUNDEL=((.55, 5.2, 0), 180))
    kaki(7.2, t0, t1, x=(-.58, 0, .58))
    keyrig("SUNDEL", t0)
    prop("SUNDEL", ghost_eyes=1, creepy_smile=0, blink=0, t=t0)
    turn("SUNDEL", "head", x=22, y=-4, t=t0)
    turn("SUNDEL", "head", y=-18, z=8, t=L(21, .75))
    light("Key", "AREA", (1.2, 10.2, 1.6), (0, 7.2, .4), 75, (1, .86, .70), .8)
    tanpa_kabut(light("Rim", "AREA", (-1.6, 4.4, 2.4), (0, 7.2, .4), 110, (.42, .56, 1), .8))
    tanpa_kabut(light("KeyHantu", "AREA", (-.4, 7.4, 2.4), (.55, 5.2, 1.4), 26, (.7, .8, 1), .6))
    cam([(t0, (.28, 10.0, .42), (0, 7.2, .42), (.5, .47), 32), (L(21, .55), (.25, 10.6, .45), (0, 7.2, .42), (.5, .45), 32), (t1, (.20, 13.0, .55), (0, 7.2, .42), (.5, .385), 30)], (0, 7.2, .4), 8)
    simpan("S20")


# ======================================================================= S21 badan balik lagi, kaki melonjak
def S21():
    t0, t1 = new_scene("S21", "malam", .03)
    xs = badan_lari(t0, t1, 12.6, 9.0, 0, "kaget")
    kaki(6.4, t0, t1, per=.36, lompat=.12)
    for P, x in zip(URUT, xs):
        ayun(P, t0, t1, 95, 14)
    light("Key", "AREA", (1.6, 13.4, 2.8), (0, 9, 1), 120, (1, .86, .70), 1)
    tanpa_kabut(light("Rim", "AREA", (-1.4, 4.6, 3.0), (0, 8.5, 1), 170, (.42, .56, 1), 1))
    light("KeyKaki", "AREA", (.9, 8.3, 1.3), (0, 6.4, .3), 26, (1, .86, .70), .6)
    cam([(t0, (.35, 15.2, 1.05), (0, 8.0, 1.5), (.5, .60), 32), (t1, (.25, 12.9, .95), (0, 8.0, 1.5), (.5, .60), 32)], (0, 8.4, .9), 6)
    simpan("S21")


# ======================================================================= S22–S24 pulang: Desa Anu di atas kepala
YB, MINI = -13.0, .30        # posisi trio di mulut gang kontrakan; skala desa mini


MAJU = dict(JULE=.06, ASEP=.06, ABEL=-.36)     # Abel selalu selangkah di depan (S22-S25)


def tangan_kepala(t):
    """Pose tangan yang sama di S22-S25: terbaca santai, ternyata menahan desa."""
    for P in ("JULE", "ASEP"):
        lengan(P, 172, 172, t, 38)
    h = head("ABEL")
    for sd, sg in (("L", 1), ("R", -1)):
        ik("ABEL", sd, h + V((sg * .20, .0, .20)), (sg, -.15, -.1), (-sg * .25, 0, 1), t)


def pulang(sid, muka_, beban=True, xs=(-.70, .02, .70), lebar=8, tegak=False):
    """Mulut gang kontrakan, malam. Trio tanpa kaki duduk di lantai menjunjung satu desa utuh. Semua ikut empty BEBAN."""
    t0, t1 = new_scene(sid, "polos", 0, (.020, .032, .075), set_=False)
    append(r"D:\Anim\Assets\pocong-ketuk-panto\assets\SET_gang.blend", ["SET_gang"])
    rend = dict(JULE=0, ABEL=0, ASEP=0) if tegak else dict(JULE=-.42, ABEL=-.56, ASEP=-.56)
    cast(**{P: ((x, YB + MAJU[P], rend[P]), 0) for P, x in zip(URUT, xs)})
    for P in ("JULE", "ASEP"):
        clay_pose(P, "idle", t0, Head=(R(-4), 0, 0))
        expr(P, muka_, t0)
    for P in URUT:
        if not tegak:
            tanpa_kaki(P)
        lengan(P, 172, 172, t0, lebar)
    # rok Jule melipat di lantai
    if not tegak:
        O["JULE_Skirt"].scale.z = .55
    upd()
    zt = max(handw(P, s).z for P in URUT for s in "LR") + .07
    tangan_kepala(t0)                              # tinggi desa dihitung dari lengan lurus, lalu tangan ke kepala
    append(ASET / "SET_DesaMini.blend", ["SET_DesaMini"])
    d = O["DM_Root"]
    d.scale, d.rotation_euler = (MINI,) * 3, (0, 0, R(180))
    O["DM_Bongkah"].scale.z = .42
    for i in range(16):
        O[f"DM_Akar{i}"].hide_render = True
    d.location = (0, YB + 1.75, zt + .27)
    b = O.new("BEBAN", None)
    bpy.context.scene.collection.objects.link(b)
    upd()
    for o in (d, *(O[f"{P}_Root"] for P in URUT)):
        mw = o.matrix_world.copy()
        o.parent = b
        o.matrix_world = mw
    # hantunya ikut, berdiri di jalan desa sambil melambai; kaki-kaki mereka juga di sana
    m = bpy.context.scene
    upd()
    atas = d.matrix_world.translation.z
    light("KeyTrio", "AREA", (1.5, YB - 2.6, 1.9), (0, YB, .8), 60, (1, .86, .70), 1)
    light("IsiTrio", "AREA", (-1.8, YB - 2.2, .7), (0, YB, .7), 22, (.55, .68, 1), 1)
    light("Rim", "AREA", (-2.4, YB + 3.4, 4.2), (0, YB + .5, 1.6), 190, (.42, .56, 1), 1.4)
    if not beban:                                  # sebelum "melainkan": desa tidak dirender sama sekali
        for o in tree(d):
            o.hide_render = o.hide_viewport = True
        return t0, t1, b, atas, zt
    for i in range(22):                            # remah tanah jatuh, baru sesudah twist
        rn = random.Random(i)
        c = C.sphere(f"Remah{i}", (0, 0, -9), (.012 + rn.random() * .016,) * 3, clay("DM_TanahSisi", (.20, .11, .055), .95, 0, .05), None, m.collection, 0, segs=8, rings=6)
        x, y, tt = rn.uniform(-1.4, 1.4), YB - rn.uniform(.05, .4), 134.9 + rn.random() * (t1 - 134.9 - .4)
        key(c, "location", tt - .02, (x, y, -9), interp="CONSTANT")
        key(c, "location", tt, (x, y, zt - .02), interp="QUAD")
        key(c, "location", tt + .42, (x, y, .02))
    return t0, t1, b, atas, zt


def seret(b, t0, t1, jarak, langkah=.62, amp=.03):
    """Maju tersendat: diam, hentak, diam."""
    n = max(1, int(round((t1 - t0) / langkah)))
    for i in range(n):
        a = t0 + (t1 - t0) * i / n
        y0, y1 = -jarak * i / n, -jarak * (i + 1) / n
        key(b, "location", a, (0, y0, 0))
        key(b, "location", a + langkah * .30, (0, y0, -amp * .3))
        key(b, "location", a + langkah * .55, (0, y1, amp))
        key(b, "location", a + langkah * .72, (0, y1, 0))


def S22():
    """Pulang, sebatas pinggang, kamera dari atas: latar lantai & dinding gang, TANPA langit, supaya "di atas kepala" tidak pernah terlihat kosong."""
    t0, t1, b, atas, zt = pulang("S22", "ketawa", False, (-.36, .0, .27), tegak=True)
    for P in ("JULE", "ASEP"):                      # lebih ke belakang supaya wajahnya lewat di atas siku Abel
        O[f"{P}_Root"].location.y = YB + .55
        muka(P, 9)
    kec = bpy.data.collections.new("Bukan_Abel")    # lampu wajah Jule/Asep tidak boleh membakar rambut Abel yang lewat di dekatnya
    for o in tree(O["ABEL_Root"]):
        if o.type == "MESH":
            kec.objects.link(o)
    for q in kec.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    for P in ("JULE", "ASEP"):
        O[f"Key_{P}"].light_linking.receiver_collection = kec
    prop("ABEL", blink=.1, smile=.9, mouth_open=.3, t=t0)
    n = 8                                           # langkah biasa: naik turun halus
    for i in range(n + 1):
        key(b, "location", t0 + (t1 - t0) * i / n, (.012 * (1 if i % 4 < 2 else -1), -1.0 * i / n, .028 * (i % 2)))
    b.location = (0, 0, 0)
    h = head("ABEL")
    for sd, sg in (("L", 1), ("R", -1)):            # telapak di belakang kepala: tidak ada tangan yang "memegang udara"
        ik("ABEL", sd, h + V((sg * .13, .10, -.02)), (sg * .55, -.6, -.45), (-sg * .7, .5, .4), t0)
    muka("ABEL", 8)
    for P in URUT:                                  # lampu wajah ikut berjalan, terangnya tetap
        O[f"Key_{P}"].parent = b
    cam([(t0, (h.x + .10, h.y - 2.10, 2.24), h, (.5, .52), 62), (t1, (h.x + .06, h.y - 3.10, 2.24), h + V((0, -1.0, 0)), (.5, .52), 63)], None)
    simpan("S22")


def keringat(P, t0, t1, n=4):
    hh = head(P)
    for i in range(n):
        c = C.sphere(f"Keringat{i}", (0, 0, -9), (.011, .011, .017), C.make_glossy_mat("Keringat", (.45, .75, .95), .08), None, bpy.context.scene.collection, 1, segs=10, rings=8)
        sx, tt = (-1, 1)[i % 2] * .15, t0 + (t1 - t0 - .5) * i / n
        key(c, "location", tt - .02, (0, 0, -9), interp="CONSTANT")
        key(c, "location", tt, hh + V((sx, -.19, .10)))
        key(c, "location", tt + .6, hh + V((sx * 1.15, -.21, -.18)))
        key(c, "location", tt + .62, (0, 0, -9))


def sendiri(P):
    """Close-up satu tokoh: dua lainnya disembunyikan supaya tidak mengintip di tepi frame."""
    for q in URUT:
        if q != P:
            show(O[f"{q}_Root"], None, False)


def S23():
    """'Hanya saja...' : senyum Jule hilang, curiga."""
    t0, t1, b, atas, zt = pulang("S23", "ketawa", False, lebar=38)
    sendiri("JULE")
    expr("JULE", "neutral", 128.50)
    expr("JULE", "cemberut", 128.95)
    o = O["JULE_Head"]
    for t, z, y in ((t0, 0, 0), (128.75, 0, 0), (129.05, 10, 7), (t1, 10, 8)):
        o.rotation_euler = (R(-4), R(y), R(z))
        o.keyframe_insert("rotation_euler", frame=F(t))
    h = head("JULE")
    muka("JULE", 7)
    cam([(t0, (-.42, YB - 1.58, 1.62), h, (.42, .57), 62), (t1, (-.46, YB - 1.40, 1.58), h, (.42, .57), 62)], h + V((0, -.15, 0)), 4)
    simpan("S23")


def S24():
    """'kali ini terasa berat sekali': Asep menahan, lalu melotot di 'berat'."""
    t0, t1, b, atas, zt = pulang("S24", "neutral", False, lebar=38)
    sendiri("ASEP")
    tb = 130.28
    expr("ASEP", "marah", 129.70)
    expr("ASEP", "kaget", tb)
    h = head("ASEP")
    key(b, "location", t0, (0, 0, 0))
    key(b, "location", tb - .06, (0, 0, 0))
    key(b, "location", tb + .10, (0, 0, -.07))
    b.location = (0, 0, -.07)
    getar(b, tb + .14, t1, .006, .045)
    keringat("ASEP", t0 + .1, t1, 5)
    muka("ASEP", 7, side=-.7)
    cam([(t0, (.93, YB - 1.38, 1.46), h, (.56, .57), 60), (tb, (.92, YB - 1.30, 1.44), h, (.56, .57), 60), (tb + .14, (.90, YB - 1.14, 1.38), h + V((0, 0, -.05)), (.56, .60), 56),
         (t1, (.90, YB - 1.08, 1.36), h + V((0, 0, -.05)), (.56, .60), 56)], h + V((0, -.15, 0)), 4)
    simpan("S24")


def S25():
    """Muka datar Abel, tidak ada petunjuk. Di "melainkan" kamera ZOOM OUT: satu desa di atas kepala mereka."""
    t0, t1, b, atas, zt = pulang("S25", "kaget")
    tr = 134.32                                     # "melainkan"
    for t, kw in ((t0, dict(blink=.35, brow_up=0, look_y=0)), (133.30, dict(blink=.35, brow_up=0, look_y=0)), (133.42, dict(blink=.25, brow_up=.3, look_y=-1)),
                  (133.84, dict(blink=.25, brow_up=.3, look_y=-1)), (133.96, dict(blink=0, brow_up=1, look_y=0)), (t1, dict(blink=0, brow_up=1, look_y=0))):
        prop("ABEL", smile=0, mouth_open=0, look_x=0, t=t, **kw)
    # penumpang: hantu melambai + tiga pasang kaki menari di jalan desa
    cast(SUNDEL=((0, 0, 0), 0))
    keyrig("SUNDEL", t0)
    prop("SUNDEL", ghost_eyes=1, creepy_smile=1, blink=0, t=t0)
    ns, = props("PROP_NasiBungkus") if False else (None,)
    r = O["SUNDEL_Root"]
    r.scale = (MINI * 1.25,) * 3
    r.location = (-.25 * MINI, YB + 1.75 - 8.7 * MINI, atas + .02)
    for i in range(14):
        aim("SUNDEL", "upperarm.R", (-.9, -.1, .75), tr + i * .24)
        aim("SUNDEL", "forearm.R", (-.25 if i % 2 else .45, -.1, 1), tr + i * .24)
    kaki(0, tr - .5, t1, x=(0, 0, 0), rz=0, per=.40, lompat=0)
    for P, x in zip(URUT, (-1.2, .62, 1.22)):
        k = O[f"KAKI_{P}"]
        k.scale = (MINI * 1.25,) * 3
        k.location = (x * MINI, YB + 1.75 - 8.8 * MINI, atas + .02)
    upd()
    for o in (r, *(O[f"KAKI_{P}"] for P in URUT)):
        mw = o.matrix_world.copy()
        o.parent = b
        o.matrix_world = mw
    g = V((0, YB + 1.75 - 8 * MINI, atas + 3.42 * MINI))
    light("KeyDesa", "AREA", (1.6, YB - 3.4, atas + 1.9), (0, YB + .2, atas + .5), 330, (1, .84, .66), 1)
    for j, x in enumerate((-.55, .55)):
        light(f"LampuDesa{j}", "POINT", (x, YB + 1.2 + j * .9, atas + .75), None, 32, (1, .55, .22), .03, parent=b)
    pusat, h = V((0, YB, (atas + .15))), head("ABEL")
    cam([(t0, (.02, YB - 1.86, 1.20), h, (.5, .64), 82), (tr - .02, (.02, YB - 1.72, 1.20), h, (.5, .64), 84),
         (tr + .22, (.08, YB - 3.0, 1.02), h, (.5, .60), 40),
         (tr + .85, (.25, YB - 6.5, 1.30), pusat, (.5, .56), 38), (t1, (.20, YB - 7.0, 1.45), pusat, (.5, .56), 38)])
    simpan("S25")


if __name__ == "__main__":
    want = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []
    for sid in want or list(TM["shots"]):
        globals()[sid]()
