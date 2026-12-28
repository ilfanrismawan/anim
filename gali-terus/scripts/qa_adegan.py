"""QA 3 tahap per adegan: blender -b --factory-startup -P qa_adegan.py -- <adegan> -> qa/<adegan>_{1,2,3}.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gt_api import *  # noqa
from mathutils import Vector as V
OUT = ROOT / "qa"
def baru(bg=(.02, .03, .06), k=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = "BLENDER_EEVEE"; S.render.resolution_x, S.render.resolution_y = 405, 720; S.eevee.taa_render_samples = 8
    S.view_settings.view_transform, S.view_settings.look = "AgX", "AgX - Medium High Contrast"; w = bpy.data.worlds.new("w"); w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*bg, 1); b.inputs[1].default_value = k; S.world = w
def lampu(loc, tgt, e, c=(1, .95, .88), s=1.5):
    l = bpy.data.lights.new("l", "AREA"); l.energy, l.color, l.size = e, c, s; o = bpy.data.objects.new("l", l); o.location, o.rotation_euler = loc, (V(tgt)-V(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
def foto(n, loc, tgt, lens):
    S = bpy.context.scene; c = bpy.data.cameras.new("c"); c.lens, c.clip_start = lens, .02; o = bpy.data.objects.new("c", c); S.collection.objects.link(o); o.location, o.rotation_euler = loc, (V(tgt)-V(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = o; S.frame_set(1); S.render.filepath = str(OUT/n); bpy.ops.render.render(write_still=True)
def tahap(nm, cams, fn):
    for i, v in enumerate((0, .5, 1)): fn(v); foto(f"{nm}_{i+1}.png", *cams[i])
def tokoh_semua():
    baru((.55, .56, .6), .7); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1500, 520; muat("CHR_galiterus.blend"); lampu((-3, -5, 5), (0, 0, .8), 700, s=3); lampu((4, -4, 2), (0, 0, .8), 200, s=3); bpy.ops.mesh.primitive_plane_add(size=40)
    foto("tokoh_1.png", (0, -11, 1.15), (0, 0, .92), 50)
    for P in ("BAPAK", "ANAKG", "ISTRI", "PACAR", "KAKEK", "TAMU", "LOAK", "POLISI", "PSIKO"): muka(P, "senyum" if P in ("PSIKO", "LOAK", "PACAR") else "kaget")
    pose("BAPAK", "gali"); pose("ANAKG", "nanya"); pose("PSIKO", "sembunyi_belakang"); pose("TAMU", "minum"); pose("KAKEK", "duduk"); pose("PACAR", "ngumpet"); pose("POLISI", "jelasin"); pose("ISTRI", "kaget"); pose("LOAK", "bawa"); foto("tokoh_2.png", (0, -11, 1.15), (0, 0, .92), 50)
def foto_kakek():
    baru((.32, .42, .50), 1.); tokoh("kakek"); O("KAKEK_Root").location = (0, 0, 0); muka("KAKEK", "senyum"); S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 480, 600; lampu((-1.5, -3, 2.5), (0, 0, 1.4), 90); foto("../assets/textures/foto_kakek.png", (0, -3, 1.48), (0, 0, 1.43), 85)
def pegang(P, root, loc, rot, sisi="R"):   # tempel properti ke tangan
    bpy.context.view_layer.update(); o = O(root); o.parent = O(f"{P}_Elbow_{sisi}"); o.location = loc; o.rotation_euler = [R(a) for a in rot]
def galian():
    baru(); halaman(); muat("PROP_Galian.blend"); y = -1.2
    for r_ in ("GAL_Root",): taruh(r_, (0, y, 0))
    taruh("KARPET_Root", (.15, y+1.05, .03), -14); lubangi(); tokoh("bapak", "anak"); taruh("BAPAK_Root", (-.45, y+.05, -.72), 35); pose("BAPAK", "gali"); taruh("ANAKG_Root", (.78, y-.75, .03), -60); pose("ANAKG", "nanya")
    pegang("BAPAK", "SEKOP_Root", (.0, -.07, -1.0), (0, 0, 0)); taruh("SEKOPK_Root", (1.25, y-.50, .02), 20); O("SEKOPK_Root").rotation_euler[0] = R(8); lampu((-2.5, y-3, 3), (0, y, .4), 130, (.65, .76, 1), 2); lampu((2.2, y-1.5, 2.2), (0, y, .5), 60, (1, .75, .5))
    tahap("galian", [((.35, y-3.6, 1.25), (.15, y, .62), 40), ((.5, y-3.4, 1.6), (.25, y+.3, .5), 36), ((2.6, y-.75, 1.05), (.75, y+.85, .30), 46)], lambda v: kontrol("KARPET_Root", reveal=v))
def loak():
    baru(); muat("SET_Loak.blend"); tokoh("bapak", "tukang_loak"); taruh("BAPAK_Root", (.62, -1.15, 0), 150); taruh("LOAK_Root", (-.62, .05, 0), 18); muka("LOAK", "senyum"); lampu((-1.5, -4, 3), (0, 0, 1), 170, (.80, .86, 1), 2)
    def f(v): kontrol("LOAK_SET_Root", reveal=v, poster=1); muka("BAPAK", "kaget" if v == 1 else "neutral")
    tahap("loak", [((.1, -4.9, 1.5), (0, 0, 1.25), 38), ((.1, -4.3, 1.45), (0, .3, 1.25), 40), ((-.05, -2.0, 1.35), (0, .55, 1.27), 38)], f)
def makam():
    baru(); halaman(); muat("PROP_Makam.blend"); tokoh("bapak", "pacar"); taruh("MAKAM_Root", (0, -.1, 0)); taruh("BAPAK_Root", (-.72, -1.35, 0), 25); taruh("PACAR_Root", (.72, -1.35, 0), -20); muka("PACAR", "senyum"); muka("BAPAK", "senyum"); pose("BAPAK", "bawa"); O("BUKET_Root").location = (-.45, -1.86, 1.12); O("BUKET_Root").rotation_euler = (R(28), 0, 0); lampu((-2, -5, 3), (0, -1, 1), 170, (.75, .82, 1), 2)
    tahap("makam", [((-.35, -4.0, 1.45), (-.25, -1.4, 1.30), 50), ((0, -5.0, 1.5), (0, -1, 1.0), 42), ((0, -5.2, 1.7), (0, -.4, .82), 40)], lambda v: kontrol("MAKAM_Root", reveal=v, lampu=v))
def lemari():
    baru(); muat("SET_Rumah.blend"); muat("PROP_Lemari.blend"); 
    for o in bpy.data.objects:
        if o.name.startswith(("RMH_Jam", "RMH_Rak", "RMH_Stoples", "RMH_Kompor", "RMH_Panci", "RMH_Tungku", "RMH_Laci", "RMH_Kabinet", "RMH_Meja")): o.hide_render = True
    kontrol("RUMAH_Root", malam=.75); taruh("LEMARI_Root", (0, 1.44, 0)); tokoh("pacar"); taruh("PACAR_Root", (0, 1.58, .12)); pose("PACAR", "ngumpet"); muka("PACAR", "senyum")
    tahap("lemari", [((.25, -2.9, 1.35), (.25, 1.4, 1.12), 38), ((.45, -2.6, 1.35), (.45, 1.4, 1.15), 38), ((.05, -1.6, 1.0), (.0, 1.4, .88), 38)], lambda v: kontrol("LEMARI_Root", reveal=v, turus=.25+v*.75))
def bayi():
    baru(); rumah_sakit(); muat("PROP_Bayi.blend"); muat(NISAN/"chr_pendukung"/"CHR_Pendukung_Nisan.blend", "CHR_dokter"); tokoh("bapak")
    for o in bpy.data.objects:
        if o.name.startswith(("RS_Ranjang", "RS_Kasur", "RS_Seprai", "RS_Bantal", "RS_Kaki", "RS_Roda", "RS_Sandaran", "RS_Infus")): o.hide_render = True
    taruh("BOKS_Root", (0, -.25, 0)); taruh("DETAK_Root", (0, .95, .28)); taruh("DOKTER_Root", (.82, .1, 0), -25); taruh("BAPAK_Root", (-.86, .0, 0), 35)
    def f(v): kontrol("BOKS_Root", reveal=v, halo=max(0, v*2-1)); kontrol("DETAK_Root", datar=1 if v == 1 else 0); muka("BAPAK", ("senyum", "neutral", "kaget")[int(v*2)])
    tahap("bayi", [((0, -4.4, 1.65), (0, 0, 1.2), 40), ((.1, -3.6, 1.8), (0, 0, 1.12), 42), ((0, -3.3, 1.95), (0, .1, 1.18), 38)], f)
def napas():
    baru(); rumah_sakit(); muat("PROP_AlatNapas.blend"); tokoh("kakek", "bapak"); taruh("NAPAS_Root", (0, 1.03, 0)); taruh("KAKEK_Root", (.78, .35, .93), (-90, 0, 90)); taruh("BAPAK_Root", (1.35, .15, 0), 20); pose("BAPAK", "bawa"); O("HP_Root").location = (1.12, -.36, 1.28); O("HP_Root").rotation_euler = (R(-12), 0, R(-8))
    def f(v):
        kontrol("NAPAS_Root", reveal=1 if v == 1 else 0, pompa=.9-v*.9); kontrol("HP_Root", cas=1 if v == 1 else 0); muka("BAPAK", ("neutral", "kaget", "senyum")[int(v*2)])
        if v == 1: O("HP_Root").location = (.84, .87, 1.139); O("HP_Root").rotation_euler = (R(-8), 0, R(22)); O("BAPAK_Root").location = (2.6, .6, 0)
    tahap("napas", [((.0, -3.6, 1.7), (.1, .4, 1.1), 36), ((1.12, -1.35, 1.40), (1.12, -.3, 1.28), 50), ((.98, -.20, 1.72), (.66, 1.05, .90), 34)], f)
def kopi():
    baru(); muat("SET_Rumah.blend"); muat("PROP_Kopi.blend"); muat("PROP_MejaMakan.blend", "PROP_MejaMakan"); tokoh("tamu", "bapak")
    for o in bpy.data.objects:
        if o.name.startswith("MJA_") and not o.name.startswith(("MJA_Atas", "MJA_Taplak", "MJA_Kaki")): o.hide_render = True
    for r_ in ("TOPLES_Root", "SUGUHAN_Root"): O(r_).location = (0, 0, .768)
    O("TOPLES_Root").location.y = .10; taruh("FOTO_Root", (.75, 1.45, .91)); taruh("TAMU_Root", (-.60, .78, 0), 12); pose("TAMU", "minum"); muka("TAMU", "ketawa"); taruh("BAPAK_Root", (.62, .80, 0), -12); lampu((0, -2.6, 2), (0, 0, .9), 40)
    def f(v): kontrol("TOPLES_Root", reveal=v, isi=1-.75*v); muka("BAPAK", "kaget" if v == 1 else "senyum")
    tahap("kopi", [((0, -3.1, 1.6), (0, .3, 1.18), 38), ((.05, -1.9, 1.35), (0, .2, 1.02), 40), ((0, -1.55, 1.22), (0, .3, 1.05), 38)], f)
def makan():
    baru(); muat("SET_Rumah.blend"); muat("PROP_MejaMakan.blend"); tokoh("bapak"); kontrol("RUMAH_Root", malam=1, lampu=.5); taruh("KURSIB_Root", (.42, .82, 0), 8); taruh("KURSI_Root", (-.45, .80, 0)); taruh("BAPAK_Root", (-.45, .72, .0)); pose("BAPAK", "duduk"); lampu((.5, -2.8, 2.2), (0, 0, .9), 28, (1, .8, .6))
    def f(v): kontrol("MEJA_Root", reveal=v, dingin=v); muka("BAPAK", "ketawa" if v == 1 else "neutral")
    tahap("makan", [((.0, -3.0, 1.55), (0, .3, 1.05), 38), ((.1, -2.2, 1.6), (0, .2, .98), 38), ((.05, -1.0, 1.50), (0, .02, .84), 45)], f)
def hutan():
    baru((.012, .020, .045)); muat("SET_Hutan.blend"); muat("PROP_Tiket.blend", "PROP_Lentera"); muat("PROP_Galian.blend", "PROP_Galian", "PROP_SEKOP"); tokoh("bapak", "psikopat"); taruh("GAL_Root", (.1, 1.25, 0)); lubangi("HTN_Lahan"); taruh("BAPAK_Root", (-.48, -.35, 0), 25); taruh("PSIKO_Root", (.48, -.30, 0), -18); muka("PSIKO", "senyum"); pose("PSIKO", "sembunyi_belakang"); taruh("SEKOP_Root", (.98, .62, -.05), 25)
    O("LENTERA_Root").parent = O("BAPAK_Elbow_L"); O("LENTERA_Root").location = (0, -.02, -.58); pose("BAPAK", "idle")
    def f(v):
        kontrol("GAL_Root", lampu=v, samar=1-v); muka("BAPAK", "kaget" if v == 1 else "neutral")
        h = v == 0
        for o in bpy.data.objects:
            if o.name.startswith(("TKT_", "SEKOP_D", "SEKOP_G", "SEKOP_L", "SEKOP_P")): o.hide_render = h
    tahap("hutan", [((0, -3.9, 1.5), (0, 0, 1.20), 42), ((.1, -3.0, 1.45), (.1, 0, 1.25), 42), ((.1, -4.3, 2.3), (.05, .5, .85), 38)], f)
A_ = sys.argv[sys.argv.index("--")+1:]
for a in A_: globals()[{"tokoh": "tokoh_semua"}.get(a, a)]()
