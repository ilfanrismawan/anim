"""Pratinjau aset. sh scripts/run.sh qa_aset deyan|hantu|kecil|besar  -> qa/<grup>/NN.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
G = sys.argv[sys.argv.index("--") + 1]; OUT = ROOT / "qa" / G; OUT.mkdir(parents=True, exist_ok=True); [p.unlink() for p in OUT.glob("*.png")]
start(); s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 420, 560; s.eevee.taa_render_samples = 16
w = bpy.data.worlds.new("W"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.55, .62, .72, 1); bg.inputs[1].default_value = .45
C = newcol("QA"); cd = bpy.data.cameras.new("K"); cam = bpy.data.objects.new("K", cd); C.objects.link(cam); s.camera = cam
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(clay("QA_Lantai", (150, 170, 178), .9)); O, N = bpy.data.objects, [0]


def shot(t, lebar, az=0, el=6, f=1, lens=65, k=(), terang=1.):
    N[0] += 1; lama = [(r, a, O[r][a]) for r, a, _ in k]
    for r, a, v in k: O[r][a] = float(v); O[r].update_tag()
    s.frame_set(f); d = lebar * lens / 27; p = V(t) + V((math.sin(R(az)) * math.cos(R(el)), -math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))) * d
    cam.location, cam.rotation_euler, cd.lens = p, (V(t) - p).to_track_quat("-Z", "Y").to_euler(), lens; cd.clip_start = .01; bg.inputs[1].default_value = .45 * terang; q = max(.3, lebar)
    for i, (dd, e, c, z) in enumerate((((-1.2, -1.6, 1.6), 55, (1, .93, .84), 1.), ((1.6, -1.2, .7), 18, (.8, .9, 1), 1.4), ((.6, 1.5, 1.5), 60, (1, .95, .9), .8))):
        if f"L{i}" in O: O.remove(O[f"L{i}"])
        lamp(f"L{i}", "AREA", V(t) + V(dd) * q, t, e * q * q * terang, c, z * q, C)
    s.render.filepath = str(OUT / f"{N[0]:02d}"); bpy.ops.render.render(write_still=True)
    for r, a, v in lama: O[r][a] = v; O[r].update_tag()


def aksi(rig, n): O[rig].animation_data.action = bpy.data.actions[n]
def akt(berkas, n):  # noqa: E302
    with bpy.data.libraries.load(str(berkas), link=False) as (a, b): b.actions = [n] if n not in bpy.data.actions else []
def hp(y):  # noqa: E302
    muat(PROPS, "PROP_HP"); h = O["HP_Root"]; h.scale = (12, 12, 12); h.location = (0, y, 1.02)


if G == "deyan":
    muat(DEYAN, "CHR_Deyan_Siluman"); [akt(DEYAN, "DEYAN_POSE_" + n) for n in ("Geser", "Dompet", "Netral", "Jempol")]; r = "DEYAN_Root"; O[r]["hp"] = 0.; T_ = (0, 0, .9)
    O[r]["dompet"] = 0.; aksi("DEYAN_Rig", "DEYAN_POSE_Jempol"); shot((0, 0, 1.25), 1.3, 8, k=[(r, "jempol", 1)]); shot((.30, -.45, 1.22), .45, 5, 0, k=[(r, "jempol", 1)]); aksi("DEYAN_Rig", "DEYAN_POSE_Geser"); hp(.54)
    shot(T_, 1.9, 40); shot(T_, 1.9, 40, f=27, k=[("HP_Root", "geser", 1)]); shot(T_, 1.9, 88, f=27); shot(T_, 1.9, 0, f=27, k=[("HP_Root", "keranjang", 4)])
    O["HP_Root"].location.y = 30; aksi("DEYAN_Rig", "DEYAN_POSE_Netral")
    shot((0, 0, 1.45), .75, 15, 0, f=40, k=[(r, "kuah", 1), (r, "mie_mulut", 1), (r, "mouth_open", 1)]); shot((0, 0, 1.3), 1.2, 18, -6, f=20, k=[(r, "mie_rambut", 1), (r, "mata_merah", 1)], terang=.25)
elif G == "hantu":
    muat(HANTU, "CHR_HantuMie_Siluman"); [akt(HANTU, n) for n in ("MIE_POSE_Geser", "MIE_POSE_Nagih", "POSE_Netral")]; r = "MIE_Root"; O[r].location.z = .09; T_ = (0, 0, .85)
    shot(T_, 1.6, 12, k=[(r, "deyan", 1)]); shot((0, 0, 1.3), .7, 0, k=[(r, "deyan", 1)]); shot((0, -.1, .85), .7, 10, k=[(r, "deyan", 1)]); aksi("MIE_Rig", "MIE_POSE_Nagih"); shot((.1, -.1, .85), .9, -20, 14, k=[(r, "tas", 1)])
    aksi("MIE_Rig", "MIE_POSE_Nagih"); shot(T_, 1.6, 25, k=[(r, "tas", 1)]); aksi("MIE_Rig", "MIE_POSE_Geser"); hp(.62); O["HP_Root"].scale = (11,) * 3
    shot(T_, 1.8, 40, k=[(r, "deyan", 1)]); shot(T_, 1.8, 40, f=27, k=[(r, "deyan", 1)]); shot(T_, 1.8, 88, f=27, k=[(r, "deyan", 1)])
elif G == "kecil":
    muat(PROPS, *["PROP_" + n for n in ("SandalMini", "PenggarisGemetar", "KeretaMainan", "Mangkok", "BotolSambal", "NotaPesanan")]); NM = ("SANDAL", "PENGGARIS", "KERETA", "MANGKOK", "SAMBAL", "NOTA")
    for i, n in enumerate(NM): O[n + "_Root"].location.x = i * 3
    shot((0, 0, .02), .32, 25, 35); shot((3, 0, .25), .5, 10); shot((3, 0, .32), .28, 10, k=[("PENGGARIS_Root", "kaget", 1)]); shot((6.12, 0, .06), .5, -25, 15); shot((9, 0, .055), .26, 10, 28); shot((9, 0, .05), .26, 100, 5, k=[("MANGKOK_Root", "isi", 0)]); shot((12, 0, .10), .26, 8); shot((15.02, 0, .08), .24, 5)
else:
    muat(PROPS, "PROP_StrukPanjang", "PROP_PapanPosko", "PROP_HP"); O["STRUK_Root"].location.z = 1.05; O["PAPAN_Root"].location.x = 5; O["HP_Root"].location = (10, 0, .3); q = "STRUK_Root"
    shot((0, -.1, .55), 1.1, 30, 12, k=[(q, "panjang", .3)]); shot((0, -.1, .55), 1.1, 30, 12); shot((0, 0, .8), .40, 0, 0); shot((0, -.35, .1), .6, 0, 45); shot((5, 0, .7), 1.3, 12)
    for v in (0, 1, 4): shot((10, 0, .3), .16, 0, 0, k=[("HP_Root", "keranjang", v)])
O_ = sorted(OUT.glob("*.png")); print("QA", G, len(O_), "gambar")
