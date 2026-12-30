"""Siluman untuk video ini = salinan CHR_HantuMie + pose geser + aksesori -> assets/chr_hantu/CHR_HantuMie_Siluman.blend. File asli tidak diubah.
Kontrol baru di MIE_Root: deyan (0/1 bando, irisan bonteng, dompet gembok), tas (0/1 tas pinggang penagih). Aksi MIE_POSE_Geser dan MIE_POSE_Nagih."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib_siluman import *  # noqa
start(); C = muat(HANTU0, "CHR_HantuMie")[0]; O = bpy.data.objects; r, rig = O["MIE_Root"], O["MIE_Rig"]
with bpy.data.libraries.load(str(HANTU0), link=False) as (src, dst): dst.actions = [a for a in src.actions if a not in bpy.data.actions]
for a in bpy.data.actions: a.use_fake_user = True
istirahat(rig); prop(r, "deyan", 0, "kesurupan Deyan: bando, bonteng di dahi, dompet gembok"); prop(r, "tas", 0, "tas pinggang penagih")
ALAT = ["DEYAN_Bando", "DEYAN_IrisanBonteng_L", "DEYAN_IrisanBonteng_R", "DEYAN_Dompet"]
with bpy.data.libraries.load(str(DEYAN0), link=False) as (src, dst): dst.objects = list(ALAT) + ["DEYAN_Rig"]
dr = next(o for o in dst.objects if o.type == "ARMATURE"); C.objects.link(dr)
with bpy.data.libraries.load(str(DEYAN0), link=False) as (src, d2): d2.actions = ["DEYAN_POSE_Dompet"]
dr.animation_data_create().action = d2.actions[0]; dr.animation_data.action_slot = d2.actions[0].slots[0]; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
DM = dr.pose.bones["hand.L"].matrix @ dr.data.bones["hand.L"].matrix_local.inverted()
for o in [x for x in dst.objects if x.type == "MESH"]:
    if o.data.shape_keys: o.shape_key_clear()
    o.animation_data_clear(); o.modifiers.clear(); o.parent = None; o.matrix_world = Matrix.Identity(4); o.hide_render = o.hide_viewport = False
    n = o.name.replace("DEYAN_", "MIE_DY_"); C.objects.link(o); vz = [v.co for v in o.data.vertices]
    if "Dompet" in n: 
        # dompet berdiri tergantung rantai di dada, supaya terbaca dari depan
        bw = dr.pose.bones["hand.L"]; o.data.transform(DM); c = sum([v.co for v in o.data.vertices], V()) / len(vz); o.data.transform(Matrix.Translation(V((0, -.262, .770)) - c)); tl = "spine"
    elif "Bando" in n: o.data.transform(Matrix.Translation((0, 0, 1.292)) @ Matrix.Diagonal((1.69, 1.72, 1.15, 1)) @ Matrix.Translation((0, 0, -1.640))); tl = "head"
    else:
        c = sum(vz, V()) / len(vz); k = 1 if c.x > 0 else -1; o.data.transform(Matrix.Translation((k * .092, -.312, 1.325)) @ Matrix.Scale(1.35, 4) @ Matrix.Translation(-c)); tl = "head"
    o.name = n; kulit(o, rig, tl); show_if(o, r, "deyan>0.5")
for x in [o for o in dst.objects if o.type != "MESH"]: bpy.data.objects.remove(x, do_unlink=True)
for x in [o for o in bpy.data.objects if o.name.startswith("DEYAN_")]: bpy.data.objects.remove(x, do_unlink=True)

G = [curve(f"x{k}", [(k * .105, -.12, .975), (k * .125, -.20, .93), (k * .110, -.262, .86), (k * .085, -.268, .815)], .0065, clayb("SH_Rantai", (196, 198, 206), .3, .05, metal=.85), C) for k in (-1, 1)]
for o in G: bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH")
kulit(T.join(G, "MIE_DY_Rantai"), rig, "spine"); show_if(O["MIE_DY_Rantai"], r, "deyan>0.5")

# tas pinggang di atas daster
KAIN, SLET, PITA = clayb("SH_TasKain", (36, 40, 54), .75, .25), clayb("SH_Slet", (240, 184, 60), .35, .05, metal=.6), clayb("SH_TasMerah", (204, 44, 40), .6)
G = [T.sph("x", (.015, -.188, .640), (.115, .052, .066), KAIN, C, None, 40), T.sph("x", (.015, -.226, .628), (.078, .026, .040), PITA, C, None, 32), T.box("x", (.015, -.2335, .672), (.15, .006, .006), SLET, C, None, .002), T.box("x", (.088, -.226, .660), (.007, .006, .026), SLET, C, None, .002)]
tl = T.tor("x", (0, 0, .650), .172, .011, KAIN, C, (0, 0, 0)); tl.scale = (1.0, .83, 1.7); G.append(tl)
for k in range(3): G.append(T.box("x", (-.045 + .040 * k, -.196 - .004 * k, .700 + .006 * k), (.062, .003, .050), clayb(f"SH_Uang{k}", ((110, 170, 110), (206, 110, 110), (110, 140, 200))[k], .7), C, None, .001, (R(12), R(-14 + 14 * k), 0)))
kulit(T.join(G, "MIE_TasPinggang"), rig, "pelvis"); show_if(O["MIE_TasPinggang"], r, "tas>0.5")


def pose(t, f):
    putar_dunia(rig, "pelvis", x=4 + 3 * t, geser=(0, .06 + .03 * t, -.12 * t + .02)); putar_dunia(rig, "spine", x=16 + 6 * t); putar_dunia(rig, "head", x=-16 - 6 * t, z=4 * math.sin(math.tau * f / 60))
    P = rig.pose.bones["pelvis"].head
    for s, k in (("L", 1), ("R", -1)): dua_ruas(rig, "upperarm." + s, "forearm." + s, P + V((k * .27, -.27, .10)), (k, .4, .1)); arah(rig, "hand." + s, (-k * .2, -.6, -.75))


def nagih(t, f):
    putar_dunia(rig, "head", x=4 * math.sin(math.tau * f / 60), z=-6)
    dua_ruas(rig, "upperarm.L", "forearm.L", (.36, -.27, .80), (1, .2, -.6)); arah(rig, "hand.L", (.15, -1, .10)); b = rig.pose.bones["hand.L"]; h = b.head.copy()
    b.matrix = Matrix.Translation(h) @ (Matrix.Rotation(R(90), 3, "Y") @ b.matrix.to_3x3()).to_4x4(); bpy.context.view_layer.update()
    dua_ruas(rig, "upperarm.R", "forearm.R", (-.20, -.16, .66), (-1, .4, 0)); arah(rig, "hand.R", (.8, -.5, .1))


rekam_geser(rig, "MIE_POSE_Geser", pose); rekam_geser(rig, "MIE_POSE_Nagih", nagih); istirahat(rig); rig.animation_data.action = bpy.data.actions["POSE_Netral"]
[bpy.data.actions.remove(a) for a in list(bpy.data.actions) if a.name.startswith("DEYAN")]
C.name = "CHR_HantuMie_Siluman"; print("QA aksi", [a.name for a in bpy.data.actions]); save(HANTU)
