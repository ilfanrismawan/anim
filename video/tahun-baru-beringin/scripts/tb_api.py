"""API aset tahun-baru-beringin untuk penyusun shot (di dalam Blender):
    import tb_api as T
    T.load("set"); T.load("jurig"); T.load("trio"); T.load("prop", "PROP_ApiUnggun"); T.malam()
    T.pose("JULE", "nantang", (x, y, z), rz, "ketawa");  T.pose("ABEL", "Kaku", (x, y, z), rz, mouth_open=1, nyala=1)
    T.jurig("Popolongoan", (0, 1.6, 0), melongo=1);      T.set("BRG_Root", "api", 0, f=120)
    T.gigit_nisan("JULE")          # setelah pose "gigit": pasang nisan asli ke mulut tokoh. TIDAK ada keripik nisan di video ini.
P = JULE (kerudung) | ASEP | ABEL. Pose JULE/ASEP: POSES di bawah + POSES foto-bertiga. Pose ABEL: Panik Lari Kaku Pingsan GigitNisan."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector as V
sys.path.insert(0, r"D:\Anim\video\foto-bertiga\scripts")
R = math.radians
A = Path(__file__).resolve().parent.parent / "assets"
F = {"set": A / "sets/SET_Beringin.blend", "jurig": A / "chr_jurig/CHR_JurigBeringin.blend", "akar": A / "props/PROP_AkarCengkeram.blend", "prop": A / "props/PROP_TahunBaru.blend",
     "fx": A / "fx/FX_KembangApi.blend", "nisan": A / "props/PROP_NisanTrio.blend", "abel": A / "chr_abel/CHR_Abel_TahunBaru.blend", "seri": Path(r"D:\Anim\Assets\characters\CHR_Seri.blend")}
SEMUA = {"set": ["SET_Beringin", "ENV_Luar"], "jurig": ["CHR_JurigBeringin"], "nisan": ["PROP_Nisan_JULE", "PROP_Nisan_ASEP", "PROP_Nisan_ABEL"], "abel": ["CHR_Abel"], "seri": ["CHR_jule_kerudung", "CHR_asep"],
         "fx": ["FX_Ledak_Bola", "FX_Ledak_Willow", "FX_Ledak_Cincin", "FX_Ledak_Bola2"], "akar": ["PROP_AkarCengkeram"]}
PX = {"JULE": "JULEK", "ASEP": "ASEP"}
_duduk = {"Pelvis_z": .47, "Leg_L": (R(-88), 0, R(5)), "Knee_L": (R(86), 0, 0), "Leg_R": (R(-88), 0, R(-5)), "Knee_R": (R(86), 0, 0)}
POSES = {
    "nantang": {"Spine": (R(-7), 0, 0), "Head": (R(-9), 0, R(8)), "Shoulder_L": (R(8), R(-34), 0), "Elbow_L": (0, R(78), 0), "Shoulder_R": (R(-72), 0, R(-8)), "Elbow_R": (R(-22), 0, 0)},
    "nyekes": {"Spine": (R(7), 0, 0), "Head": (R(12), 0, 0), "Shoulder_R": (R(-58), 0, R(18)), "Elbow_R": (R(-46), 0, R(12)), "Shoulder_L": (R(-52), 0, R(-20)), "Elbow_L": (R(-62), 0, R(-14))},
    "lari": {"Spine": (R(14), 0, 0), "Head": (R(-8), 0, 0), "Leg_L": (R(-48), 0, 0), "Knee_L": (R(30), 0, 0), "Leg_R": (R(34), 0, 0), "Knee_R": (R(62), 0, 0), "Shoulder_L": (R(38), 0, 0), "Elbow_L": (R(-88), 0, 0), "Shoulder_R": (R(-55), 0, 0), "Elbow_R": (R(-80), 0, 0)},
    "gorowok": {"Spine": (R(-9), 0, 0), "Head": (R(-10), 0, 0), "Shoulder_L": (R(-30), R(-62), 0), "Elbow_L": (R(-20), R(-20), 0), "Shoulder_R": (R(-96), 0, R(-8)), "Elbow_R": (R(-8), 0, 0), "Leg_L": (0, R(-9), 0), "Leg_R": (0, R(9), 0)},
    "gigit": {**_duduk, "Spine": (R(4), 0, 0), "Head": (R(7), 0, 0), "Shoulder_R": (R(-40), 0, R(8)), "Elbow_R": (R(-82), 0, R(12)), "Shoulder_L": (R(-40), 0, R(-8)), "Elbow_L": (R(-82), 0, R(-12))},
}
class _Obj:
    """bpy.data.objects yang selalu segar: referensi lama basi (crash) setelah read_factory_settings."""
    def __getitem__(self, k): return bpy.data.objects[k]
    def __iter__(self): return iter(list(bpy.data.objects))
    def get(self, k): return bpy.data.objects.get(k)
    def new(self, *a): return bpy.data.objects.new(*a)


O = _Obj()


def segar(): bpy.context.view_layer.update()


def load(kunci, *cols):
    if kunci == "trio":
        load("seri"); return load("abel")
    cols = list(cols or SEMUA[kunci])
    with bpy.data.libraries.load(str(F[kunci]), link=False) as (s, d):
        assert not set_(cols) - set_(s.collections), (cols, list(s.collections))
        d.collections = cols
        if kunci in ("jurig", "abel"): d.actions = [a for a in s.actions if "_POSE_" in a]
    for c in d.collections: bpy.context.scene.collection.children.link(c)
    if kunci == "seri": tutup_kerudung()
    if kunci == "abel": kedip_menang()
    return d.collections


set_ = set


def kedip_menang():
    """Kelopak Abel: `takut` tidak boleh membuka mata yang sedang terpejam."""
    for n in ("ABL_Lid_L", "ABL_Lid_R"):
        k = O[n].data.shape_keys.key_blocks["takut"]; k.driver_remove("value"); d = k.driver_add("value").driver; d.type = "SCRIPTED"
        for v, p in (("t", "takut"), ("b", "blink")): x = d.variables.new(); x.name = v; x.targets[0].id = O["ABEL_Root"]; x.targets[0].data_path = f'["{p}"]'
        d.expression = "t*(1-b)"
    m = bpy.data.materials.new("ABL_GarisPejam"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.012, .007, .005, 1)
    for n in ("ABL_Lid_L", "ABL_Lid_R"):                    # garis bulu mata, muncul hanya saat mata terpejam penuh
        L = O[n]; P = [v.co.copy() for v in L.data.shape_keys.key_blocks["blink"].data]; x0, x1 = min(p.x for p in P), max(p.x for p in P); R = []
        for i in range(13):
            u = i / 12; x = x0 + (x1 - x0) * (.06 + .88 * u); z = 1.497 - .013 * math.sin(math.pi * u); q = sorted(P, key=lambda p: (p.x - x) ** 2 + (p.z - z) ** 2)[:14]; R.append(V((x, min(p.y for p in q) - .0012, z)))
        V_, F = [], []
        for i, c in enumerate(R):
            for j in range(6): w = math.tau * j / 6; r = .0024 * (.45 + .55 * math.sin(math.pi * i / 12)); V_.append(c + V((0, r * math.cos(w), r * math.sin(w))))
        for i in range(12):
            for j in range(6): k = (j + 1) % 6; F.append((i * 6 + j, i * 6 + k, i * 6 + 6 + k, i * 6 + 6 + j))
        me = bpy.data.meshes.new(n + "_Garis"); me.from_pydata(V_, [], F); me.materials.append(m); o = O.new(n + "_Garis", me); L.users_collection[0].objects.link(o); o.parent = L.parent
        o.vertex_groups.new(name="head").add(range(len(V_)), 1, "REPLACE"); o.modifiers.new("Rig", "ARMATURE").object = L.parent; o.shape_key_add(name="Basis"); k = o.shape_key_add(name="pejam")
        for v in o.data.vertices: v.co.y += .05
        for v, c in zip(o.data.shape_keys.key_blocks["Basis"].data, V_): v.co = c + V((0, .05, 0))
        d = k.driver_add("value").driver; d.type = "SCRIPTED"; x = d.variables.new(); x.name = "b"; x.targets[0].id = O["ABEL_Root"]; x.targets[0].data_path = '["blink"]'; d.expression = "max(0,min(1,(b-.75)*5))"
    for n in ("KokodL0_Cahaya", "KokodR0_Cahaya"):          # nyala jari terlalu dekat ke wajah: redupkan
        if n in O:
            for d in O[n].data.animation_data.drivers: d.driver.expression = ".4*(" + d.driver.expression + ")"


def tutup_kerudung():
    """Model lama punya celah antara bingkai wajah dan kerudung Jule; ditutup cincin kain (hanya di shot, library tidak diubah)."""
    r = O.get("JULEK_HijabRim")
    if not r or O.get("JULEK_HijabIsi"): return
    N, K, a, b = 64, 16, .168, .024; vs = [((a + b * math.cos(q)) * math.cos(p), (a + b * math.cos(q)) * math.sin(p), b * math.sin(q)) for p in (math.tau * i / N for i in range(N)) for q in (math.tau * j / K for j in range(K))]
    fs = [(i * K + j, (i + 1) % N * K + j, (i + 1) % N * K + (j + 1) % K, i * K + (j + 1) % K) for i in range(N) for j in range(K)]
    me = bpy.data.meshes.new("JULEK_HijabIsi"); me.from_pydata(vs, [], fs); me.materials.append(r.data.materials[0]); me.polygons.foreach_set("use_smooth", [True] * len(fs)); o = O.new("JULEK_HijabIsi", me); r.users_collection[0].objects.link(o); o["chr"] = "JULEK"
    o.parent = r.parent; o.matrix_parent_inverse = r.matrix_parent_inverse.copy(); o.location = r.location + V((0, .020, 0)); o.rotation_euler, o.scale = r.rotation_euler, r.scale


def malam(warna=(.016, .024, .060)):
    w = bpy.data.worlds.new("Malam"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*warna, 1); bpy.context.scene.world = w


def set(root, key, v, f=None):  # noqa: A001
    o = O[root]; assert key in o, (root, key); o[key] = float(v)
    if f is not None: o.keyframe_insert(f'["{key}"]', frame=f)
    o.update_tag()


def taruh(root, loc, rz=0., sc=None):
    o = O[root]; o.location, o.rotation_euler.z = loc, R(rz)
    if sc: o.scale = (sc,) * 3
    segar(); return o


def pose(P, nama, loc=(0, 0, 0), rz=0., expr="neutral", f=None, **pr):
    if P == "ABEL":
        O["ABEL_Rig"].animation_data_create().action = bpy.data.actions["ABEL_POSE_" + nama]
        pr = {"smile": 0. if pr.get("takut") else .35, "takut": 0., "nyala": 0., "semongko": 0., "mouth_open": 0., "brow_up": 0., "blink": .1, **pr}
        for k, v in pr.items(): set("ABEL_Root", k, v, f)
        for o in O:
            if o.name.startswith("ABEL_") and o.parent == O["GEHU_Root"]: o.hide_render = o.hide_viewport = nama in ("GigitNisan", "Pingsan", "Kaku", "Panik")   # tangan dipakai: gehu disembunyikan
        return taruh("ABEL_Root", loc, rz)
    import build_characters as BC
    for k, v in POSES.items(): BC.POSES.setdefault(k, v)
    BC.apply_pose(PX[P], nama, f); BC.set_expression(PX[P], expr, f)
    return taruh(PX[P] + "_Root", loc, rz)


def jurig(nama, loc=(0, 1.6, 0), rz=0., **pr):
    O["JURIG_Rig"].animation_data_create().action = bpy.data.actions["JURIG_POSE_" + nama]
    for k, v in pr.items(): set("JURIG_Root", k, v)
    return taruh("JURIG_Root", loc, rz)


def tempel(root, induk, loc, rot=(0, 0, 0), sc=1.):
    """Tempel prop ke sendi tokoh (mis. "ASEP_Elbow_R") dengan posisi lokal sendi; telapak clay = (0, 0, -.225)."""
    from mathutils import Euler
    o = O[root]; o.parent = O[induk]; o.matrix_parent_inverse.identity(); o.location, o.rotation_euler, o.scale = loc, Euler([R(a) for a in rot]), (sc,) * 3; segar(); return o


def mulut(P):
    """Matriks dunia titik mulut tokoh (sumbu -Y = arah wajah)."""
    segar()
    if P == "ABEL":
        r = O["ABEL_Rig"]; return r.matrix_world @ r.pose.bones["head"].matrix @ r.data.bones["head"].matrix_local.inverted() @ Matrix.Translation((-.015, -.150, 1.41))
    H = O[PX[P] + "_Head"]; m = [o for o in O if o.get("chr") == PX[P] and not o.hide_render and "expr" in o and "outh" in o.name]     # hanya mulut yang tampil: objek tersembunyi matriksnya tidak dievaluasi
    assert m, P
    c = sum((o.matrix_world @ V(b) for o in m for b in o.bound_box), V()) / (8 * len(m)); M = H.matrix_world.copy(); M.translation = c; return M


GIGIT = {"JULE": 2, "ASEP": 3, "ABEL": 2}


def gigit_nisan(P, sc=.62, gigit=None, x=None, maju=.035, miring=-6):
    """Nisan asli tepat di mulut: tepi atas menyentuh bibir, bekas gigitan terakhir di depan mulut."""
    g = GIGIT[P] if gigit is None else gigit; set(f"NISAN_{P}_Root", "gigit", g)
    bx, bz = {0: (0, .70), 1: (.20, .60), 2: (.02, .66), 3: (.02, .66)}[g]
    o = O[f"NISAN_{P}_Root"]; o.parent = None; M = mulut(P)
    o.matrix_world = M @ Matrix.Rotation(R(miring), 4, "X") @ Matrix.Translation((-(bx if x is None else x) * sc, -maju - .055 * sc, -bz * sc)) @ Matrix.Scale(sc, 4)
    segar(); w = o.matrix_world.copy()
    if P == "ABEL": o.parent, o.parent_type, o.parent_bone = O["ABEL_Rig"], "BONE", "head"
    else: o.parent = O[PX[P] + "_Head"]
    segar(); o.matrix_world = w; segar(); return o
