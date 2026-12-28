"""Komposisi kamera 9:16 untuk Blender: rule of thirds, safe zone TikTok, overlay QA.

Dipakai sebagai modul di skrip build shot:
    import sys; sys.path.append(r"D:\\Anim\\.agents\\skills\\educational-3d-director\\scripts")
    import compose_camera as cc
    cc.setup_guides(cam)
    cc.aim_at_screen(cam, head_pos, *cc.UPPER_RIGHT)   # target jatuh di titik sepertiga atas kanan

Atau dari CLI (Blender background):
    blender -b file.blend -P compose_camera.py -- --check --targets Head,Phone --frames 1,120
    blender -b -P compose_camera.py -- --overlay in.png out.png

Koordinat layar ternormalisasi mengikuti world_to_camera_view: x 0=kiri 1=kanan, y 0=bawah 1=atas.
Lihat references/composition-framing.md untuk alasan angka-angkanya.
"""
import math
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

# ---------------------------------------------------------------- peta frame 1080x1920
THIRD = 1.0 / 3.0
UPPER_LEFT = (THIRD, 2 * THIRD)
UPPER_RIGHT = (2 * THIRD, 2 * THIRD)
LOWER_LEFT = (THIRD, THIRD)
LOWER_RIGHT = (2 * THIRD, THIRD)
CENTER = (0.5, 0.5)
PHI_UPPER_LEFT = (0.382, 0.618)
PHI_UPPER_RIGHT = (0.618, 0.618)

# zona (x0, y0, x1, y1) ternormalisasi, y dari bawah
ZONE_TOP_UI = (0.0, 0.917, 1.0, 1.0)          # tab Following/For You
ZONE_SUBTITLE = (0.0, 0.234, 1.0, 0.323)      # subtitle channel y=1385 px, font 84
ZONE_CAPTION = (0.0, 0.0, 1.0, 0.22)          # caption, username, musik
ZONE_BUTTONS = (0.87, 0.22, 1.0, 0.635)       # kolom like/komen/share
SAFE_SUBJECT = (0.06, 0.34, 0.86, 0.91)       # tempat mata/objek kunci boleh berada

BAD_ZONES = {
    "UI atas": ZONE_TOP_UI,
    "pita subtitle": ZONE_SUBTITLE,
    "caption bawah": ZONE_CAPTION,
    "tombol kanan": ZONE_BUTTONS,
}


def _in(zone, x, y):
    return zone[0] <= x <= zone[2] and zone[1] <= y <= zone[3]


# ---------------------------------------------------------------- viewport guides
def setup_guides(cam, scene=None):
    """Tampilkan grid sepertiga, golden, dan safe area di viewport kamera (tidak ikut render)."""
    scene = scene or bpy.context.scene
    cd = cam.data
    cd.show_composition_thirds = True
    cd.show_composition_center = True
    cd.show_composition_golden = False
    cd.show_safe_areas = True
    cd.passepartout_alpha = 0.85
    # title safe kira-kira mengikuti zona UI TikTok (persen dari tepi)
    scene.safe_areas.title = (0.13, 0.08)
    scene.safe_areas.action = (0.06, 0.04)
    return cam


# ---------------------------------------------------------------- proyeksi tanpa depsgraph update
def _frame_box(cam, scene):
    """Kembalikan (minx, maxx, miny, maxy, z) bidang frame kamera di ruang lokal, sudah termasuk shift."""
    pts = cam.data.view_frame(scene=scene)
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    return min(xs), max(xs), min(ys), max(ys), pts[0].z


def _project(cam, scene, world_pt, rot_quat=None, loc=None):
    """Proyeksi titik dunia ke (u, v, depan_kamera) memakai lokasi/rotasi yang diberikan."""
    loc = Vector(loc if loc is not None else cam.location)
    q = rot_quat if rot_quat is not None else cam.matrix_world.to_quaternion()
    local = q.inverted() @ (Vector(world_pt) - loc)
    minx, maxx, miny, maxy, z = _frame_box(cam, scene)
    if cam.data.type == "ORTHO":
        sx, sy = local.x, local.y
    else:
        if local.z >= -1e-6:
            return None, None, False
        s = z / local.z                      # skala ke bidang view_frame
        sx, sy = local.x * s, local.y * s
    u = (sx - minx) / (maxx - minx)
    v = (sy - miny) / (maxy - miny)
    return u, v, True


def aim_at_screen(cam, target, u=UPPER_RIGHT[0], v=UPPER_RIGHT[1], scene=None, roll_deg=0.0,
                  iterations=12, tol=0.002):
    """Putar kamera (lokasi tetap) supaya titik `target` jatuh di (u, v) layar, horizon tetap datar.

    Pengganti look_at(): look_at selalu menaruh target di tengah frame.
    roll_deg: dutch angle opsional, diterapkan setelah komposisi (target tetap dikoreksi).
    Mengembalikan (u, v) akhir hasil proyeksi.
    """
    scene = scene or bpy.context.scene
    target = Vector(target)
    loc = Vector(cam.location)
    d = target - loc
    q = d.to_track_quat("-Z", "Y")               # target di tengah, horizon datar
    roll = Quaternion((0.0, 0.0, 1.0), math.radians(roll_deg))
    minx, maxx, miny, maxy, z = _frame_box(cam, scene)
    fz = -z
    for _ in range(iterations):
        cu, cv, ok = _project(cam, scene, target, q @ roll, loc)
        if not ok:
            break
        du, dv = cu - u, cv - v
        if abs(du) < tol and abs(dv) < tol:
            break
        # selisih layar -> selisih sudut
        ax_cur = math.atan((minx + cu * (maxx - minx)) / fz)
        ax_des = math.atan((minx + u * (maxx - minx)) / fz)
        ay_cur = math.atan((miny + cv * (maxy - miny)) / fz)
        ay_des = math.atan((miny + v * (maxy - miny)) / fz)
        yaw = ax_cur - ax_des          # target terlalu kanan -> putar kamera ke kanan (negatif di Z dunia)
        pitch = ay_cur - ay_des        # target terlalu atas -> dongakkan kamera (positif di X lokal)
        q = Quaternion((0.0, 0.0, 1.0), -yaw) @ q
        q = q @ Quaternion((1.0, 0.0, 0.0), pitch)
    final = q @ roll
    mode = cam.rotation_mode
    if mode == "QUATERNION":
        cam.rotation_quaternion = final
    elif mode == "AXIS_ANGLE":
        ax, ang = final.to_axis_angle()
        cam.rotation_axis_angle = (ang, ax.x, ax.y, ax.z)
    else:
        e = final.to_euler(mode, cam.rotation_euler)   # kompatibel dengan key sebelumnya (tanpa spin)
        cam.rotation_euler = e
    cu, cv, _ = _project(cam, scene, target, final, loc)
    return cu, cv


def key_composed(cam, frame, loc, target, u, v, lens=None, roll_deg=0.0, scene=None):
    """Keyframe kamera bergerak: lokasi + rotasi hasil aim_at_screen (+ lensa opsional)."""
    cam.location = loc
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=frame)
    aim_at_screen(cam, target, u, v, scene=scene, roll_deg=roll_deg)
    cam.keyframe_insert("location", frame=frame)
    path = {"QUATERNION": "rotation_quaternion", "AXIS_ANGLE": "rotation_axis_angle"}.get(
        cam.rotation_mode, "rotation_euler")
    cam.keyframe_insert(path, frame=frame)


def distance_for_height(cam, subject_height_m, frame_fraction, scene=None):
    """Jarak kamera agar subjek setinggi `subject_height_m` mengisi `frame_fraction` tinggi frame.

    Contoh: kepala clay ~0.28 m, CU mengisi 0.45 frame -> distance_for_height(cam, 0.28, 0.45).
    """
    scene = scene or bpy.context.scene
    minx, maxx, miny, maxy, z = _frame_box(cam, scene)
    frame_h_at_1m = (maxy - miny) / -z
    return subject_height_m / (frame_fraction * frame_h_at_1m)


# ---------------------------------------------------------------- cek komposisi
def _bbox_world(obj):
    return [obj.matrix_world @ Vector(c) for c in obj.bound_box]


def check_object(cam, obj, scene=None, point="center"):
    """Laporan komposisi satu objek. point: 'center' | 'top' (mis. kepala) | 'origin'."""
    scene = scene or bpy.context.scene
    q = cam.matrix_world.to_quaternion()
    loc = cam.matrix_world.translation
    corners = _bbox_world(obj)
    if point == "origin":
        p = obj.matrix_world.translation
    else:
        c = sum(corners, Vector()) / 8.0
        p = c if point == "center" else Vector((c.x, c.y, max(v.z for v in corners)))
    u, v, ok = _project(cam, scene, p, q, loc)
    issues = []
    if not ok:
        return {"obj": obj.name, "u": None, "v": None, "issues": ["di belakang kamera"]}
    proj = [_project(cam, scene, c, q, loc) for c in corners]
    vis = [(a, b) for a, b, f in proj if f]
    if vis:
        us = [a for a, _ in vis]
        vs = [b for _, b in vis]
        if min(us) < 0 or max(us) > 1 or min(vs) < 0 or max(vs) > 1:
            issues.append("terpotong tepi frame (cek sendi/tangent)")
        for edge, val in (("kiri", min(us)), ("kanan", 1 - max(us)), ("bawah", min(vs)), ("atas", 1 - max(vs))):
            if 0 <= val < 0.012:
                issues.append(f"tangent: tepi objek menempel tepi {edge}")
        h = max(vs) - min(vs)
    else:
        h = 0.0
    if not (0 <= u <= 1 and 0 <= v <= 1):
        issues.append("titik utama di luar frame")
    for name, zone in BAD_ZONES.items():
        if _in(zone, u, v):
            issues.append(f"titik utama di zona {name}")
    if not _in(SAFE_SUBJECT, u, v) and 0 <= u <= 1 and 0 <= v <= 1:
        issues.append("di luar zona aman subjek")
    pts = {"atas-kiri": UPPER_LEFT, "atas-kanan": UPPER_RIGHT, "bawah-kiri": LOWER_LEFT,
           "bawah-kanan": LOWER_RIGHT, "tengah": CENTER}
    near, dist = min(((k, math.hypot(u - a, v - b)) for k, (a, b) in pts.items()), key=lambda t: t[1])
    if near == "tengah" and dist < 0.05:
        issues.append("subjek tepat di tengah: tulis alasan (simetri/konfrontasi) atau pindah ke sepertiga")
    return {"obj": obj.name, "u": round(u, 3), "v": round(v, 3), "tinggi_frame": round(h, 3),
            "titik_terdekat": f"{near} ({dist:.3f})", "issues": issues}


def check_scene(targets, frames=None, scene=None, point="center"):
    scene = scene or bpy.context.scene
    frames = frames or [scene.frame_start]
    report = []
    for f in frames:
        scene.frame_set(f)
        cam = scene.camera
        if cam is None:
            report.append({"frame": f, "error": "scene tanpa kamera"})
            continue
        lens = f"{cam.data.lens:.0f}mm" if cam.data.type == "PERSP" else "ortho"
        rows = []
        for name in targets:
            obj = bpy.data.objects.get(name)
            if obj is None:
                rows.append({"obj": name, "issues": ["objek tidak ditemukan"]})
                continue
            rows.append(check_object(cam, obj, scene, point))
        report.append({"frame": f, "camera": cam.name, "lens": lens,
                       "tinggi_kamera_m": round(cam.matrix_world.translation.z, 2), "targets": rows})
    return report


def print_report(report):
    bad = 0
    for r in report:
        if "error" in r:
            print(f"[frame {r['frame']}] {r['error']}")
            bad += 1
            continue
        print(f"[frame {r['frame']}] {r['camera']} {r['lens']} tinggi {r['tinggi_kamera_m']} m")
        for t in r["targets"]:
            pos = f"({t.get('u')}, {t.get('v')})" if t.get("u") is not None else "-"
            tag = "OK " if not t["issues"] else "CEK"
            print(f"   {tag} {t['obj']:<24} pos {pos:<16} {t.get('titik_terdekat', '')}  "
                  f"tinggi {t.get('tinggi_frame', '-')}")
            for i in t["issues"]:
                print(f"        - {i}")
                bad += 1
    print(f"\n{bad} catatan komposisi.")
    return bad


# ---------------------------------------------------------------- overlay QA (tanpa PIL, pakai numpy Blender)
def overlay_png(src, dst):
    """Gambar grid sepertiga, pita subtitle, dan zona UI TikTok di atas render PNG."""
    import numpy as np
    img = bpy.data.images.load(src, check_existing=False)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)   # baris 0 = bawah

    def tint(zone, rgb, a):
        x0, y0, x1, y1 = int(zone[0] * w), int(zone[1] * h), int(zone[2] * w), int(zone[3] * h)
        reg = px[y0:y1, x0:x1, :3]
        px[y0:y1, x0:x1, :3] = reg * (1 - a) + np.array(rgb) * a

    tint(ZONE_TOP_UI, (0.2, 0.4, 1.0), 0.30)
    tint(ZONE_CAPTION, (0.2, 0.4, 1.0), 0.30)
    tint(ZONE_BUTTONS, (0.2, 0.4, 1.0), 0.30)
    tint(ZONE_SUBTITLE, (1.0, 0.85, 0.1), 0.30)
    t = max(2, w // 360)
    for fx in (THIRD, 2 * THIRD):
        x = int(fx * w)
        px[:, x - t // 2:x + t // 2 + 1, :3] = (1.0, 0.2, 0.2)
    for fy in (THIRD, 2 * THIRD):
        y = int(fy * h)
        px[y - t // 2:y + t // 2 + 1, :, :3] = (1.0, 0.2, 0.2)
    cx, cy = w // 2, h // 2
    px[cy - t:cy + t, cx - 6 * t:cx + 6 * t, :3] = (1, 1, 1)
    px[cy - 6 * t:cy + 6 * t, cx - t:cx + t, :3] = (1, 1, 1)
    px[..., 3] = 1.0
    out = bpy.data.images.new("overlay_out", w, h, alpha=True)
    out.pixels.foreach_set(px.ravel())
    out.filepath_raw = dst
    out.file_format = "PNG"
    out.save()
    print(f"overlay -> {dst}")


# ---------------------------------------------------------------- CLI
def _cli(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="compose_camera.py")
    ap.add_argument("--check", action="store_true", help="cek komposisi target pada kamera aktif")
    ap.add_argument("--targets", default="", help="nama objek dipisah koma")
    ap.add_argument("--frames", default="", help="frame dipisah koma (default frame_start)")
    ap.add_argument("--point", default="center", choices=["center", "top", "origin"])
    ap.add_argument("--overlay", nargs=2, metavar=("IN_PNG", "OUT_PNG"))
    a = ap.parse_args(argv)
    code = 0
    if a.overlay:
        overlay_png(*a.overlay)
    if a.check:
        targets = [t.strip() for t in a.targets.split(",") if t.strip()]
        frames = [int(f) for f in a.frames.split(",") if f.strip()] or None
        code = 1 if print_report(check_scene(targets, frames, point=a.point)) else 0
    return code


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if args:
        sys.exit(_cli(args))
