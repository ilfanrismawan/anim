"""Uji gabungan: aset dipasang bersama sesuai momen naskah. blender -b -P scripts/qa_gabungan.py -- G1 ... -> qa/gabungan/<id>.png"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(1, r"D:\Anim\.agents\skills\educational-3d-director\scripts")
import tb_api as T
import compose_camera as cc
O = T.O
def mulai(*muat):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x, s.render.resolution_y = 540, 960; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.render.fps = 60; T.malam(); T.load("set")
    for m in muat: T.load(*m) if isinstance(m, tuple) else T.load(m)
def cahaya(loc, tgt, e, c, sz=1.2):
    l = bpy.data.lights.new("k", "AREA"); l.energy, l.color, l.size = e, c, sz; o = O.new("k", l); o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
def foto(n, dari, ke, lens, layar=(.5, .62)):
    s = bpy.context.scene; c = bpy.data.cameras.new("c"); o = O.new("c", c); s.collection.objects.link(o); s.camera = o; o.location, c.lens, c.clip_start = dari, lens, .02; s.frame_set(7); cc.aim_at_screen(o, V(ke), *layar); s.render.filepath = str(HERE.parent / "qa/gabungan" / f"{n}.png"); bpy.ops.render.render(write_still=True)
HG, DG = (1, .74, .50), (.55, .70, 1)
def G1():   # 0:16 Halah mitos / cekes
    mulai("trio", ("prop", "PROP_KorekKayu", "PROP_KotakKembangApi")); T.pose("JULE", "nantang", (-.55, .3, 0), 22, "ketawa"); T.pose("ASEP", "nyekes", (.45, -.1, 0), -8, "neutral"); T.pose("ABEL", "Panik", (1.05, .9, 0), -25, mouth_open=1, takut=1, blink=0)
    T.taruh("KOREK_Root", (0, 0, -5)); b = O["KOREK_Batang"]; h = O["ASEP_Hand_R"]; T.segar(); p = h.matrix_world.translation; b.parent = None; b.matrix_world = __import__("mathutils").Matrix.Translation(p + V((-.0, -.05, -.02))) @ __import__("mathutils").Matrix.Scale(2, 4); T.taruh("KOTAK_Root", (.38, -.75, .03), 12, 1.25)
    cahaya((-1.6, -2.4, 2.2), (0, .2, 1), 60, HG); foto("G1_cekes", (.1, -3.3, 1.35), (.05, .2, 1.45), 35)
def G2():   # 1:09 akar bangkit, api mengecil
    mulai("trio", "jurig"); T.set("BRG_Root", "api", .05); T.set("BRG_Root", "lampu", .08); T.jurig("Popolongoan", (0, 1.5, 0), melongo=1); T.pose("ABEL", "Panik", (-.55, -.6, 0), 178, blink=0, takut=1); T.pose("JULE", "shock", (.5, -.75, 0), 165, "kaget"); T.pose("ASEP", "shock", (1.15, -.4, 0), 150, "kaget"); cahaya((-2.4, -.8, 3.4), (0, 1.4, 2.4), 170, DG, .8); foto("G2_bangkit", (-.2, -3.9, .95), (0, 1.1, 2.75), 28, (.52, .70))
def G3():   # 1:20 kokod menyala abangku semongko
    mulai("trio", "jurig"); T.set("BRG_Root", "api", .05); T.jurig("Pegang", (.25, 1.35, 0), melongo=1); T.pose("ABEL", "Kaku", (-.1, -.35, 0), 4, nyala=1, semongko=1, mouth_open=1, takut=1, blink=0); O["JULEK_Root"].location.x = O["ASEP_Root"].location.x = 40; cahaya((-1.6, -2.2, 2.0), (0, -.3, 1.2), 26, DG); cahaya((1.8, -.6, 3.2), (.2, 1, 2.4), 55, DG); foto("G3_semongko", (-.1, -2.5, 1.25), (-.1, -.4, 1.50), 35, (.42, .60))
def G4():   # 1:06 yang megang kaki siapaha
    mulai("trio", "akar"); T.load("akar", "PROP_AkarMerayap"); T.pose("ABEL", "Lari", (0, 0, 0), 0, blink=0, takut=1, mouth_open=.8); T.pose("ABEL", "Panik", (0, 0, 0), 0, blink=0); O["JULEK_Root"].location.x = O["ASEP_Root"].location.x = 40; T.taruh("AKAR_Root", (.09, .0, .0), 0); T.taruh("RAYAP_Root", (.09, 1.2, .02), 0); cahaya((-.8, -1.1, .9), (0, 0, .15), 14, HG, .5); foto("G4_kaki", (.55, -.95, .35), (.09, .02, .16), 40, (.5, .60))
def G5():   # 1:37 00:00 kembang api, Asep gorowok
    mulai("trio", "jurig", "fx"); [T.set(f"LEDAK{i}_Root", "fase", f) for i, f in ((1, .35), (2, .5), (3, .28), (4, .6))]; [T.taruh(f"LEDAK{i}_Root", p) for i, p in ((1, (-4.6, 7, 10.5)), (2, (3.6, 8, 11.5)), (3, (-1.0, 10, 15.5)), (4, (6.2, 9, 8.2)))]; T.jurig("Tegak", (-1.1, 1.7, 0), 12, melongo=.6, alis=-1); T.pose("ASEP", "gorowok", (.55, -.6, 0), 150, "marah"); T.pose("JULE", "nantang", (1.35, -.2, 0), 160, "marah"); O["ABEL_Root"].location.x = 40; cahaya((2, -2.6, 2.6), (0, .6, 1.6), 90, HG); foto("G5_tengah_malam", (1.2, -8.2, .9), (0, 1, 4.6), 22, (.5, .50))
def G6():   # 1:58 trio ngemil batu nisan sungguhan
    mulai("trio", "nisan", ("prop", "PROP_BatangDuduk", "PROP_ApiUnggun", "PROP_TopiKerucut")); T.set("BRG_Root", "api", 1); T.taruh("BATANG_Root", (0, 0, .0)); T.taruh("UNGGUN_Root", (.0, -1.45, .02), 0, .62); T.pose("JULE", "gigit", (-.74, -.08, 0), 10, "ketawa"); T.pose("ASEP", "gigit", (0, -.08, 0), 0, "kaget"); T.pose("ABEL", "GigitNisan", (.72, -.08, 0), -10, mouth_open=.9, blink=.1, brow_up=.3); [T.gigit_nisan(P) for P in ("JULE", "ASEP", "ABEL")]
    O["TOPI_Root"].location.z = -5; cahaya((-1.2, -2.8, 2.2), (0, 0, .9), 55, HG); foto("G6_ngemil_nisan", (.0, -3.9, 1.35), (0, -.1, 1.05), 35, (.5, .60))
def G8():   # 1:32 jurig berkobar mau ngemukbang trio
    mulai("trio", "jurig"); T.set("BRG_Root", "api", .05); T.set("BRG_Root", "lampu", .1); T.jurig("Menerkam", (0, 1.4, 0), kobar=1, mukbang=1, mata=1, alis=1); T.pose("JULE", "shock", (-.75, -.7, 0), 195, "kaget"); T.pose("ASEP", "shock", (.05, -.9, 0), 180, "kaget"); T.pose("ABEL", "Panik", (.8, -.7, 0), 165, blink=0, takut=1); cahaya((-2.4, -1.2, 3.4), (0, 1.2, 2.2), 70, DG); foto("G8_jurig_berkobar", (.1, -4.4, .85), (0, 1.1, 2.7), 28, (.5, .70))
def G7():   # detail gigitan
    G6(); foto("G7_gigit_detail", (-.35, -2.1, 1.2), (-.37, -.2, 1.1), 40, (.5, .60))
for n in sys.argv[sys.argv.index("--") + 1:]: globals()[n]()
