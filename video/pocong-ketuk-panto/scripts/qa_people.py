"""QA lineup for the clay cast: CHR_kid + CHR_ibu + CHR_bapak + CHR_petugas (studio, Eevee, no overlays).
Outputs qa/tmp_people/*.png ; stack with FFmpeg into qa/people_lineup.png and qa/people_faces.png.
Usage: blender -b --python scripts/qa_people.py"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import pk_build as C
import pk_pose as P

ROOT = P.PROJECT
TMP = ROOT / "qa" / "tmp_people"; TMP.mkdir(parents=True, exist_ok=True)
deg = math.radians
CAST = [("CHR_kid.blend", "CHR_kid", "KID_Root", -1.05), ("CHR_ibu.blend", "CHR_ibu", "IBU_Root", -0.35),
        ("CHR_bapak.blend", "CHR_bapak", "BPK_Root", 0.35), ("CHR_petugas.blend", "CHR_petugas", "PTG_Root", 1.05)]


def area(name, loc, tgt, e, col, size):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy, ld.color, ld.size = e, col, size
    o = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def studio():
    sc = C.reset()
    sc.render.fps_base = 1.0
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = -0.2
    sc.eevee.taa_render_samples = 16
    sc.render.resolution_percentage = 40
    w = bpy.data.worlds.new("WORLD_QA"); sc.world = w
    if w.node_tree is None:
        w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.055, 0.07, 1)
    coll = C.collection("QA_Stage")
    C.assign(C.prim("plane", "QA_Floor", coll, size=14), C.principled("QA_Floor", (0.22, 0.22, 0.24), rough=0.8))
    bd = C.prim("plane", "QA_Back", coll, size=14, location=(0, 4.5, 3), rotation=(deg(90), 0, 0))
    C.assign(bd, C.principled("QA_Back", (0.16, 0.17, 0.2), rough=0.9))
    area("K", (2.0, -3.2, 3.0), (0, 0, 1.0), 260, (1.0, 0.93, 0.85), 2.0)
    area("F", (-3.0, -2.2, 1.6), (0, 0, 1.0), 90, (0.75, 0.82, 1.0), 2.5)
    area("R", (-0.8, 2.6, 2.8), (0, 0, 1.3), 160, (0.6, 0.7, 1.0), 1.5)
    for blend, coll_name, root, x in CAST:
        P.append_collection(blend, coll_name)
        bpy.data.objects[root].location = (x, 0, 0)
    return sc


def shot(sc, name, loc, tgt, lens, res=None):
    cd = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    cd.lens = lens; cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = str(TMP / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def main():
    sc = studio()
    shot(sc, "cast_front", (0, -6.2, 1.0), (0, 0, 0.85), 40, (1920, 1080))
    shot(sc, "cast_34", (4.0, -4.8, 1.3), (0, 0, 0.85), 40, (1920, 1080))
    shot(sc, "cast_back", (-1.2, 4.2, 1.3), (0, 0, 0.85), 40, (1920, 1080))
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1080
    for _, _, root, x in CAST[1:]:
        r = bpy.data.objects[root]; hz = 1.49
        shot(sc, f"face_{root}", (x + 0.25, -0.85, hz + 0.05), (x, 0, hz), 60)


if __name__ == "__main__":
    main()
