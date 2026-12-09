"""Character QA renders for CHR_kid (studio, Eevee, no overlays in frames; labels only on the QA sheet).
  qa/character_lineup.png  front | 3/4 | side | back
  qa/character_face.png    neutral | look left | scared | eyes closed | cheeky
  qa/character_poses.png   seated (booth) | sitting on floor | pointing | scared recoil | lying
Usage: blender -b --python scripts/qa_character.py   (then the sheets are stacked with FFmpeg)"""
import sys, pathlib, math, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector, Euler
import np_pose as P
import build_shot_scenes as S

ROOT = S.PROJECT
TMP = ROOT / "qa" / "tmp_char"; TMP.mkdir(parents=True, exist_ok=True)
deg = math.radians


def studio():
    sc = S.fresh("studio")
    sc.view_settings.exposure = -0.6
    sc.eevee.taa_render_samples = 16
    sc.render.resolution_percentage = 40
    w = bpy.data.worlds.new("WORLD_QA"); sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.055, 0.07, 1)
    import np_build as C
    coll = C.collection("QA_Stage")
    fl = C.prim("plane", "QA_Floor", coll, size=12, location=(0, 0, 0))
    C.assign(fl, C.principled("QA_Floor", (0.22, 0.22, 0.24), rough=0.8))
    bd = C.prim("plane", "QA_Backdrop", coll, size=12, location=(0, 3, 3), rotation=(deg(90), 0, 0))
    C.assign(bd, C.principled("QA_Backdrop", (0.16, 0.17, 0.2), rough=0.9))
    S.area_light("LIGHT_QAKey", (1.6, -2.2, 2.4), (0, 0, 0.7), 320, (1.0, 0.93, 0.85), 1.6)
    S.area_light("LIGHT_QAFill", (-2.2, -1.6, 1.2), (0, 0, 0.7), 110, (0.75, 0.82, 1.0), 2.0)
    S.area_light("LIGHT_QARim", (-0.6, 2.2, 2.2), (0, 0, 0.9), 260, (0.6, 0.7, 1.0), 1.2)
    S.append_kid("KID")
    return sc


def shot(sc, name, loc, tgt, lens):
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    cd.lens = lens; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    out = TMP / f"{name}.png"; sc.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print("WROTE", out)
    return out


def main():
    sc = studio(); kr = bpy.data.objects["KID_Root"]
    t = Vector((0, 0, 0.62)); d = 2.3
    for i, (nm, a) in enumerate((("lineup_front", -90), ("lineup_34", -45), ("lineup_side", 0), ("lineup_back", 90))):
        shot(sc, nm, (d * math.cos(deg(a)), d * math.sin(deg(a)), 0.75), t, 50)
    face_t = Vector((0, -0.05, 1.01)); face_c = (0.05, -0.62, 1.05)
    for nm, props in (("face_neutral", {}), ("face_lookleft", {"eye_look_x": 0.8}), ("face_scared", {"brow_worry": 1.0, "mouth_open": 0.7}),
                      ("face_closed", {"eyes_open": 0.0}), ("face_cheeky", {"brow_worry": -0.7, "eye_look_x": -0.5, "eye_look_y": 0.3})):
        for k in ("eye_look_x", "eye_look_y", "brow_worry", "mouth_open"):
            kr[k] = 0.0
        kr["eyes_open"] = 1.0
        for k, v in props.items():
            kr[k] = v
        kr.location = kr.location          # tag update
        bpy.context.view_layer.update()
        shot(sc, nm, face_c, face_t, 60)
    for k in ("eye_look_x", "eye_look_y", "brow_worry", "mouth_open"):
        kr[k] = 0.0
    kr["eyes_open"] = 1.0
    shot(sc, "face_side", (0.62, -0.08, 1.04), (0, -0.06, 1.01), 60)
    shot(sc, "face_34", (0.42, -0.5, 1.06), face_t, 60)
    kr["eye_look_x"] = -0.8; shot(sc, "face_34_look", (0.42, -0.5, 1.06), face_t, 60)
    kr["eye_look_x"] = 0.0; kr["eyes_open"] = 0.72; shot(sc, "face_tired", face_c, face_t, 60)
    kr["eyes_open"] = 1.0
    # poses (same helpers the shots use)
    import np_build as C
    chair = C.prim("cube", "QA_Chair", bpy.data.collections["QA_Stage"], size=1, location=(0, 0.02, 0.235)); chair.scale = (0.4, 0.4, 0.47)
    C.assign(chair, C.principled("QA_Chair", (0.3, 0.18, 0.1), rough=0.6))
    S.seat_kid(loc=(0, 0, 0)); shot(sc, "pose_seated", (1.5, -1.6, 0.9), (0, -0.05, 0.6), 45)
    chair.hide_render = True
    S._sit_floor("KID_Rig", "KID_Root", (0, 0, 0), 0.0); shot(sc, "pose_floor", (1.3, -1.4, 0.8), (0, -0.1, 0.35), 45)
    P.reset_pose("KID_Rig"); kr.location = (0, 0, 0); kr.rotation_euler = (0, 0, 0)
    P.aim_bone("upperarm.R", (-0.15, -0.85, 0.3)); P.aim_bone("forearm.R", (-0.05, -1, 0.1)); P.aim_bone("hand.R", (0, -1, 0.05))
    for fn in ("finger2.R", "finger3.R", "finger4.R"):
        P.aim_bone(fn, (-0.4, -0.1, -1))
    kr["brow_worry"] = -0.6
    shot(sc, "pose_point", (0.9, -1.9, 0.95), (0, -0.1, 0.7), 45)
    P.reset_pose("KID_Rig"); kr["brow_worry"] = 1.0; kr["mouth_open"] = 0.8
    P.aim_bone("spine", (0, 0.25, 1)); P.aim_bone("head", (0, 0.35, 1))
    for s, sg in (("L", 1), ("R", -1)):
        P.aim_bone(f"upperarm.{s}", (0.6 * sg, -0.3, 0.2)); P.aim_bone(f"forearm.{s}", (0.1 * sg, -0.3, 1))
    shot(sc, "pose_scared", (1.2, -1.8, 0.95), (0, 0, 0.7), 45)
    P.reset_pose("KID_Rig"); kr["brow_worry"] = 0.0; kr["mouth_open"] = 0.0; kr["eyes_open"] = 0.0
    kr.rotation_euler = (deg(-90 + 8), 0, 0); kr.location = (0, -0.5, 0.12)
    shot(sc, "pose_lying", (1.3, -0.9, 1.1), (0, 0.0, 0.18), 40)


if __name__ == "__main__":
    main()
