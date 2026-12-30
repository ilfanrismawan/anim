"""Penyusun adegan siluman-mie-ayam: kamera dan cahaya dari scene_nisan, lapisan animasi dari anim_lib, pose tokoh dicampur dari aksi (GERAK) lalu dibakar.
Koordinat dunia: teras posko, lantai z=.12 (F), halaman z=0, depan -Y, X+ = kanan layar. Titik tangan memakai ruang rig tokoh."""
import json, math, random, re, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Quaternion as Q, Vector as V
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, r"D:\Anim\video\jule-nyemil-batu-nisan\scripts")
import scene_nisan as SN  # noqa: E402
from scene_nisan import CC, O, R, T, kamera, lampu, langit, segar, taruh  # noqa: E402,F401
import anim_lib as AL  # noqa: E402
from anim_lib import G, GTR, HIT, K, RIAK, SIN, getar, kam, prop, remah, tempel  # noqa: E402,F401
SN.PLAN = {s["id"]: s for s in json.loads((ROOT / "shot_plan.json").read_text(encoding="utf8"))["shots"]}; SN.BOLEH = ("TRS_", "TRSb_")
LIBR = Path(r"D:\Anim\Assets"); AS = LIBR / "siluman-mie-ayam/assets"; F = .12
FILE = {"DEYAN": (AS / "chr_deyan/CHR_Deyan_Siluman.blend", "CHR_Deyan_Siluman"), "MIE": (AS / "chr_hantu/CHR_HantuMie_Siluman.blend", "CHR_HantuMie_Siluman"), "WOWO": (LIBR / "ketika-maneh-jadi-mie-ayam/assets/pak_wowo/CHR_PakWowo.blend", "CHR_PakWowo"),
        **{f"TMN{i}": (AS / "chr_teman/CHR_TemanKKN.blend", f"CHR_Teman{i}") for i in (1, 2, 3)}}
PROPS, LIBUR, TERAS = AS / "props/PROP_Siluman.blend", AS / "props/PROP_Liburan.blend", LIBR / "langkahi-dulu/assets/SET_Teras.blend"
HANGAT, PUTIH, HIJAU, MERAH, BIRU = (1, .84, .64), (1, .96, .9), (.25, 1, .42), (1, .10, .05), (.42, .58, 1)
GERAK, KURVA = {}, {}


def panjang(sid): p = SN.PLAN[sid]; return p["end_frame"] - p["start_frame"] + 1  # noqa: E702,E704


def mulai():
    SN.baru(); AL.mulai(); GERAK.clear(); KURVA.clear(); random.seed(7)


def muat(berkas, *cols, tautkan=True):
    with bpy.data.libraries.load(str(berkas), link=False) as (a, b):
        assert not [c for c in cols if c not in a.collections], (cols, a.collections); b.collections = list(cols)
    if tautkan:
        for c in b.collections: bpy.context.scene.collection.children.link(c)
    segar(); return b.collections


def isi(root, **k):
    for a, v in k.items():
        assert a in O(root), (root, a); O(root)[a] = float(v)
    O(root).update_tag(); segar()


# ---------- tokoh
def tokoh(*P):
    for p in P:
        f, c = FILE[p]; muat(f, c)
        with bpy.data.libraries.load(str(f), link=False) as (a, b): b.actions = [x for x in a.actions if x not in bpy.data.actions and (not x.startswith("TMN") or x.startswith(p))]
        r = O(p + "_Rig")
        if r.animation_data: r.animation_data.action = None; [setattr(t, "mute", True) for t in r.animation_data.nla_tracks]
        for b in r.pose.bones: b.rotation_mode = "QUATERNION"
    if "DEYAN" in P: isi("DEYAN_Root", dompet=0, hp=0)
    if "MIE" in P: isi("MIE_Root", nyala=1)


def kurva(nama):
    if nama not in KURVA:
        a, D = bpy.data.actions[nama], {}
        for fc in a.layers[0].strips[0].channelbags[0].fcurves:
            m = re.match(r'pose\.bones\["(.+?)"\]\.(\w+)', fc.data_path)
            if m: D.setdefault(m[1], {}).setdefault(m[2], {})[fc.array_index] = fc
        KURVA[nama] = D
    return KURVA[nama]


def baca(nama, u):
    H = {}
    for b, d in kurva(nama).items():
        r, l = d.get("rotation_quaternion", {}), d.get("location", {})
        H[b] = (Q([r[i].evaluate(u) if i in r else float(i == 0) for i in range(4)]).normalized(), V([l[i].evaluate(u) if i in l else 0. for i in range(3)]))
    return H


def P_(nama, u=1): h = baca(nama, u); return lambda t: h  # noqa: E702,E704
def L_(nama, laju=1., fase=0.): return lambda t: baca(nama, 1 + (((t - 1) * laju + fase) % 60))  # noqa: E704
def W_(nama, *k): f = K(*k, e="l"); return lambda t: baca(nama, f(t))  # noqa: E702,E704


def setel(P, src, t=1):
    r = O(P + "_Rig"); h = src(t)
    for b in r.pose.bones:
        q, l = h.get(b.name, (Q(), V())); b.matrix_basis = Matrix.LocRotScale(l, q, None)
    segar()


def rekam(P):
    r = O(P + "_Rig"); h = {b.name: (b.matrix_basis.to_quaternion(), b.matrix_basis.to_translation()) for b in r.pose.bones}; return lambda t: h


def arah(r, tulang, d):
    b = r.pose.bones[tulang]; q = (b.matrix.to_3x3() @ V((0, 1, 0))).rotation_difference(V(d).normalized()); h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ (q.to_matrix() @ b.matrix.to_3x3()).to_4x4(); segar()


def ubah(P, src, t=1, **k):
    """Pose baru dari src: L/R=(titik pergelangan, kutub siku, arah telapak), tulang lain = arah, mis. head=(0,-.3,1). Nama tulang memakai _ untuk titik."""
    setel(P, src, t); r = O(P + "_Rig"); B = r.pose.bones
    for a in ("spine", "chest", "neck", "head"):
        if a in k: arah(r, a, k[a])
    for s in "LR":
        if s in k:
            tuju, kutub, hd = k[s]; at, bw = "upperarm." + s, "forearm." + s; h = B[at].head.copy(); L1, L2 = B[at].length, B[bw].length; d = V(tuju) - h; n = min(d.length, L1 + L2 - .002); d.normalize()
            p = V(kutub) - d * V(kutub).dot(d); p.normalize(); ca = max(-1, min(1, (L1 * L1 + n * n - L2 * L2) / (2 * L1 * n))); q = h + d * L1 * ca + p * L1 * math.sqrt(max(0, 1 - ca * ca))
            arah(r, at, q - h); arah(r, bw, h + d * n - B[bw].head)
            if hd: arah(r, "hand." + s, hd)
    return rekam(P)


def gerak(P, *k):
    """k = (frame, sumber pose). Di antara dua kunci dicampur halus."""
    k = [(1, k[0])] if callable(k[0]) else list(k); GERAK[P] = [k, {}]; setel(P, k[0][1])


def tb(P, tulang, **k):
    """Tambahan putaran (derajat) di sumbu dunia rig: x = mengangguk, y = miring, z = menoleh."""
    for s, f in k.items(): GERAK[P][1].setdefault(tulang, []).extend((s, q) for q in AL.daftar(f))


def campur(P, t):
    k = GERAK[P][0]
    if t <= k[0][0]: return k[0][1](t)
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b:
            w = AL.halus((t - a) / (b - a)); A, B = x(t), y(t); H = {}
            for n in set(A) | set(B):
                p, q = A.get(n, (Q(), V())), B.get(n, (Q(), V())); H[n] = (p[0].slerp(q[0], w), p[1].lerp(q[1], w))
            return H
    return k[-1][1](t)


def bakar(n):
    AL.bakar(n); fr = sorted(set(range(1, n + 1, 2)) | {n})
    for P, (k, tam) in GERAK.items():
        r = O(P + "_Rig"); H = [campur(P, t) for t in fr]; I = {b.name: b.bone.matrix_local.to_quaternion() for b in r.pose.bones}
        for b in r.pose.bones:
            q0, qs, ls = None, [], []
            for t, h in zip(fr, H):
                q, l = h.get(b.name, (Q(), V())); q = q.copy()
                for s, f in tam.get(b.name, []): q = q @ Q(I[b.name].inverted() @ V({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[s]), R(f(t)))
                if q0 and q.dot(q0) < 0: q = -q
                q0 = q; qs.append(q); ls.append(l)
            for i in range(4): AL.tulis(r, f'pose.bones["{b.name}"].rotation_quaternion', i, fr, [q[i] for q in qs])
            if any(l.length > 1e-6 for l in ls):
                for i in range(3): AL.tulis(r, f'pose.bones["{b.name}"].location', i, fr, [l[i] for l in ls])
    bpy.context.scene.frame_set(1)


def titik(P, tulang, p=(0, 0, 0)):
    """Titik dunia dari posisi istirahat p (ruang rig) yang ikut tulang, pada pose saat ini."""
    segar(); r = O(P + "_Rig"); return r.matrix_world @ r.pose.bones[tulang].matrix @ r.data.bones[tulang].matrix_local.inverted() @ V(p)


MATA = {"DEYAN": (0, -.20, 1.56), "MIE": (0, -.17, 1.20), "WOWO": (0, -.15, 1.24), "TMN1": (0, -.19, 1.57), "TMN2": (0, -.19, 1.57), "TMN3": (0, -.19, 1.57)}
def mata(P): return titik(P, "head", MATA[P])  # noqa: E302,E704


def pegang(anak, P, tulang): AL.tempel_tulang(anak, P, tulang)  # noqa: E704


def kedip(P, *fs, dasar=None):
    r = O(P + "_Root"); b = float(r["blink"]) if dasar is None else dasar; prop(P + "_Root", "blink", lambda t: max([b] + [1 - abs(t - q) / 5 for q in fs]))


def bicara(P, *rentang, amp=.6, per=11):
    """Mulut membuka-menutup selama rentang kata [(a, b), ...]."""
    def f(t):
        for a, b in rentang:
            if a <= t <= b: return amp * min(1, (t - a) / 4, (b - t) / 5) * (.55 + .45 * math.sin(t / per * 6.283 + math.sin(t * .21)))
        return 0.
    prop(P + "_Root", "mouth_open", f)


def jerit(P, f):
    """Izinkan mouth_open dan brow_up sampai 2,4 supaya mulut bisa menganga lebar."""
    for o in bpy.data.objects:
        k = getattr(o.data, "shape_keys", None) if o.type == "MESH" and o.name.startswith(P) else None
        if k and k.animation_data:
            for d in k.animation_data.drivers:
                if "mouth_open" in d.driver.expression or "brow_up" in d.driver.expression or any(v.targets[0].data_path in ('["mouth_open"]', '["brow_up"]') for v in d.driver.variables): k.path_resolve(d.data_path.rsplit(".", 1)[0]).slider_max = 3.
        if k and o.name.endswith(("_Mouth", "_Teeth")):
            # ujung bibir turun supaya mulut terbuka membentuk O, bukan senyum
            s = o.shape_key_add(name="Jerit"); X = [v.co.x for v in k.key_blocks[0].data]; cx = (min(X) + max(X)) / 2; w = max(X) - cx
            for v in s.data: q = (v.co.x - cx) / w; v.co.z -= .052 * q * q; v.co.x = cx + (v.co.x - cx) * .86
            AL.lapis(k, 'key_blocks["Jerit"].value', -1, f, mutlak=True)


def napas(P, ph=0., amp=1.): tb(P, "spine", x=SIN(.8 * amp, 170, ph=ph)); tb(P, "head", y=SIN(1.1 * amp, 230, ph=ph + .2), z=SIN(1.3 * amp, 310, ph=ph))  # noqa: E702,E704


# ---------- benda
def pusaran():
    """Portal HP: cincin hijau berputar yang gelap di tepi, bukan hijau rata."""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        nt = m.node_tree; mx = next((x for x in nt.nodes if x.type == "MIX" and nt.animation_data and any("portal" in d.driver.expression and x.name in d.data_path for d in nt.animation_data.drivers)), None)
        if not mx: continue
        N = nt.nodes.new; uv, mp, wv, no, ad, rp, gr, mu = N("ShaderNodeUVMap"), N("ShaderNodeMapping"), N("ShaderNodeTexWave"), N("ShaderNodeTexNoise"), N("ShaderNodeVectorMath"), N("ShaderNodeValToRGB"), N("ShaderNodeValToRGB"), N("ShaderNodeMix")
        uv.uv_map = "UVMap"; mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = (-.5, -1.02, 0), (1, 2.04, 1)
        wv.wave_type, wv.rings_direction = "RINGS", "SPHERICAL"; wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value, wv.inputs["Detail"].default_value, wv.inputs["Detail Scale"].default_value = 1.5, 5.5, 3, 1.6
        wv.inputs["Phase Offset"].driver_add("default_value").driver.expression = "frame*0.11"
        e = rp.color_ramp.elements; e[0].color, e[1].color = (.002, .05, .012, 1), (.03, .50, .10, 1); e.new(.86).color = (.02, .26, .05, 1); e[2].color = (.32, .95, .30, 1)
        ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; ge = gr.color_ramp.elements; ge[0].position, ge[0].color, ge[1].position, ge[1].color = .25, (1, 1, 1, 1), 1.0, (.10, .16, .12, 1)
        mu.data_type, mu.blend_type = "RGBA", "MULTIPLY"; mu.inputs[0].default_value = 1
        L = nt.links.new; L(uv.outputs[0], mp.inputs[0]); L(mp.outputs[0], wv.inputs["Vector"]); L(wv.outputs["Fac"], rp.inputs[0]); L(mp.outputs[0], ln.inputs[0]); L(ln.outputs["Value"], gr.inputs[0]); L(rp.outputs[0], mu.inputs[6]); L(gr.outputs[0], mu.inputs[7]); L(mu.outputs[2], mx.inputs[7]); [nt.nodes.remove(x) for x in (no, ad)]


def hp(x, y=.54, sc=12, lantai=F, **k):
    if "HP_Root" not in bpy.data.objects: muat(PROPS, "PROP_HP"); pusaran()
    taruh("HP_Root", (x, y, lantai + .085 * sc)); O("HP_Root").scale = (sc,) * 3; isi("HP_Root", **k)


GESER = lambda laju, fase=0., dari=0: (lambda t: dari + sum((lambda x: x * x * (3 - 2 * x))(max(0, min(1, (((t - 1) * laju + fase + 1) - 60 * i - 27) / 11))) for i in range(40)))  # noqa: E731  video HP ikut pose Geser
_K = {}


def mangkok(n, loc=(0, 0, 0), sc=1., induk=None):
    """Mangkok berupa instance koleksi, jadi boleh banyak."""
    c = next((x for x in bpy.data.collections if x.name == "PROP_Mangkok"), None) or muat(PROPS, "PROP_Mangkok", tautkan=False)[0]
    e = bpy.data.objects.new(n, None); e.instance_type, e.instance_collection = "COLLECTION", c; bpy.context.scene.collection.objects.link(e)
    if induk: e.parent = O(induk)
    e.location, e.scale = loc, (sc,) * 3; segar(); return e


# ---------- tempat dan cahaya
def teras(waktu="sore"):
    muat(TERAS, "SET_Teras"); siang = waktu != "malam"; O("TERAS_Root")["siang"] = float(siang); O("TERAS_Root").update_tag(); segar()
    for n in ("TRS_Matahari", "TRS_Kunci", "TRS_Isi"):
        d = O(n).data; dr = d.animation_data
        for path in ("energy", "color"):
            if dr:
                for i in range(3 if path == "color" else 1):
                    d.driver_remove(path, i) if path == "color" else d.driver_remove(path)
        d.energy = {"sore": (2.6, 26, 12), "pagi": (3.4, 34, 20), "malam": (.10, 0, 2)}[waktu][("TRS_Matahari", "TRS_Kunci", "TRS_Isi").index(n)]
        d.color = {"sore": (1, .80, .56), "pagi": (1, .95, .84), "malam": (.45, .6, 1)}[waktu]
    if waktu == "malam":
        m = bpy.data.materials.new("JendelaMalam"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.012, .02, .05, 1), .15; o = O("TRS_JendelaLangit"); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
        for m in {x.material for o in bpy.data.objects if o.name.startswith("TRS_") and o.type in ("MESH", "CURVE") for x in o.material_slots if x.material}:      # dinding malam lebih gelap supaya tokoh menonjol
            b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None); s = b and b.inputs["Base Color"]
            if not b or m.get("gelap"): continue
            m["gelap"] = 1; h = m.node_tree.nodes.new("ShaderNodeHueSaturation"); h.inputs["Value"].default_value = .45; h.inputs["Color"].default_value = s.default_value
            if s.links: m.node_tree.links.new(s.links[0].from_socket, h.inputs["Color"])
            m.node_tree.links.new(h.outputs[0], s)
        langit((.010, .016, .036), (.006, .010, .026), 1.)
    else: langit((.95, .66, .42) if waktu == "sore" else (.62, .78, .95), (.42, .52, .80) if waktu == "sore" else (.35, .60, .95), .38 if waktu == "sore" else .30)
    for n, c in (("TRS_LangitBidang", 0), ("TRS_LangitDepan", 0)): O(n).hide_render = O(n).hide_viewport = True            # pakai langit dunia supaya tepi bidang tidak kelihatan


def tiga(t, az=-35, key=26, kc=HANGAT, rim=36, rc=PUTIH, isi_=6, ic=(.7, .8, 1), r=1.7):
    SN.tiga(t, az, key, kc, rim, rc, isi_, ic, r)


def nyala(o, f): AL.lapis(o.data, "energy", -1, f, mutlak=True)  # noqa: E704


def gambar(sid, fs, sub, skala, sampel):
    s = bpy.context.scene; s.render.resolution_percentage = skala; s.eevee.taa_render_samples = sampel; d = ROOT / "qa" / sub; d.mkdir(parents=True, exist_ok=True)
    s.render.image_settings.file_format = "PNG"; s.render.use_persistent_data = True
    for f in fs: s.frame_set(f); s.render.filepath = str(d / f"{sid}_{f:04d}"); bpy.ops.render.render(write_still=True)
