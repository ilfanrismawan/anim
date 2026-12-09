"""Polish phase: render the earlier preview cameras (plus control sweeps) for before/after comparison.

Run:  blender --background --python scripts/polish_render.py -- <project_dir> <out_dir> <suffix> <lighting> [group]
  suffix   ""  (original files)  or "_v2" (polished files; falls back to the original if no _v2 exists)
  lighting "legacy" (world + suns copied from the old preview scripts) or "rig" (assets/preview_lighting.blend)
  group    master | mech | support | all (default all)

Cameras, targets and lenses are copied from preview_master_assets.py, preview_mechanism_assets.py and
preview_support_assets.py. Eevee only, 540x960, no overlays. Assets are appended into a throw-away scene;
nothing is saved. Material drivers saved by Blender 5.3 use socket indices (inputs[31]/inputs[4]); they are
re-pointed by socket name in memory so the controls behave the same in Blender 5.2.
"""
import json
import math
import re
import sys
import time
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PROJECT, OUT, SUFFIX, LIGHTING = Path(argv[0]).resolve(), Path(argv[1]).resolve(), argv[2], argv[3]
GROUP = argv[4] if len(argv) > 4 else "all"
OUT.mkdir(parents=True, exist_ok=True)
LOG = {"blender": bpy.app.version_string, "suffix": SUFFIX, "lighting": LIGHTING, "renders": []}
SOCKET_BY_53_INDEX = {31: "Emission Strength", 4: "Alpha"}
SKY, STUDIO, DARK = (0.55, 0.74, 0.95), (0.82, 0.86, 0.92), (0.04, 0.05, 0.08)


def asset_path(stem):
    p = PROJECT / "assets" / f"{stem}{SUFFIX}.blend"
    return p if p.is_file() else PROJECT / "assets" / f"{stem}.blend"


def fix_drivers():
    for m in bpy.data.materials:
        nt = m.node_tree
        if not nt or not nt.animation_data:
            continue
        for fc in nt.animation_data.drivers:
            mm = re.match(r'(nodes\["[^"]+"\])\.inputs\[(\d+)\]\.default_value$', fc.data_path)
            if mm and int(mm.group(2)) in SOCKET_BY_53_INDEX:
                node = nt.path_resolve(mm.group(1))
                if node.type == "BSDF_PRINCIPLED" and node.inputs[int(mm.group(2))].name != SOCKET_BY_53_INDEX[int(mm.group(2))]:
                    fc.data_path = f'{mm.group(1)}.inputs["{SOCKET_BY_53_INDEX[int(mm.group(2))]}"].default_value'


class Stage:
    def __init__(self, files, legacy_lights, legacy_world, samples=32):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = sc = bpy.context.scene
        for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                sc.render.engine = eng
                break
            except Exception:
                continue
        assert "EEVEE" in sc.render.engine
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
        sc.render.image_settings.file_format = "PNG"
        sc.eevee.taa_render_samples = samples
        self.colls = {}
        for key, (stem, names) in files.items():
            with bpy.data.libraries.load(str(asset_path(stem)), link=False) as (src, dst):
                dst.collections = list(names)
            for col in dst.collections:
                self.colls[col.name] = col
                sc.collection.children.link(col)
        fix_drivers()
        if LIGHTING == "legacy":
            sc.view_settings.view_transform = "Standard"
            w = bpy.data.worlds.new("PREVIEW_World")
            w.use_nodes = True
            self.bg = w.node_tree.nodes["Background"]
            self.bg.inputs[0].default_value = (*legacy_world, 1)
            sc.world = w
            for name, energy, rot, ang in legacy_lights:
                L = bpy.data.objects.new(f"PREVIEW_{name}", bpy.data.lights.new(f"PREVIEW_{name}", "SUN"))
                L.data.energy = energy
                if ang:
                    L.data.angle = math.radians(ang)
                L.rotation_euler = tuple(math.radians(a) for a in rot)
                sc.collection.objects.link(L)
            self.sky_ok = True
        else:
            rig = PROJECT / "assets" / "preview_lighting.blend"
            with bpy.data.libraries.load(str(rig), link=False) as (src, dst):
                dst.collections = ["PREVIEW_LightRig"]
                dst.worlds = ["PREVIEW_World_DarkNeutral", "PREVIEW_World_Sky"]
                dst.scenes = ["PREVIEW_Lighting"]
            sc.collection.children.link(dst.collections[0])
            self.world_dark, self.world_sky = dst.worlds
            ref = dst.scenes[0]
            sc.view_settings.view_transform = ref.view_settings.view_transform
            try:
                sc.view_settings.look = ref.view_settings.look
            except Exception:
                pass
            sc.view_settings.exposure = ref.view_settings.exposure
            sc.world = self.world_dark
            self.bg = None
            bpy.data.scenes.remove(ref)
        self.cam = bpy.data.objects.new("PREVIEW_Cam", bpy.data.cameras.new("PREVIEW_Cam"))
        sc.collection.objects.link(self.cam)
        sc.camera = self.cam

    def shot(self, name, show, cam_pos, target, lens, bgc=None, clip=(0.01, 500)):
        for cname, col in self.colls.items():
            col.hide_render = cname not in show
        if LIGHTING == "legacy" and bgc is not None:
            self.bg.inputs[0].default_value = (*bgc, 1)
        if LIGHTING != "legacy":
            self.scene.world = self.world_sky if bgc in (SKY,) else self.world_dark
        c = self.cam
        c.location, c.data.lens = cam_pos, lens
        c.data.clip_start, c.data.clip_end = clip
        c.rotation_euler = (Vector(target) - Vector(cam_pos)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        path = OUT / f"{name}.png"
        self.scene.render.filepath = str(path)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        LOG["renders"].append({"file": path.name, "seconds": round(time.time() - t0, 2), "exists": path.is_file()})


def setp(root, **props):
    for k, v in props.items():
        root[k] = float(v)
    root.update_tag()
    bpy.context.view_layer.update()


def place(obj, matrix):
    obj.matrix_world = matrix
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ master
def group_master():
    st = Stage({"p": ("phone_exterior", ["ASSET_Phone"]), "c": ("car_stylized", ["ASSET_Car"]), "r": ("road_set", ["ASSET_Road"])},
               [("Sun", 3.5, (52, 0, -38), 8), ("Fill", 1.0, (60, 0, 150), 0)], STUDIO)
    D = bpy.data.objects
    phone, car, start, stop = D["PHONE_Root"], D["CAR_Root"], D["ANCHOR_CarStart"], D["ANCHOR_CarStop"]
    P, CR = ["ASSET_Phone"], ["ASSET_Car", "ASSET_Road"]
    st.shot("M01_phone_front", P, (0.10, -0.30, 0.04), (0, 0, 0), 60, STUDIO, (0.005, 10))
    st.shot("M02_phone_back", P, (-0.11, 0.30, 0.05), (0, 0, 0), 60, STUDIO, (0.005, 10))
    st.shot("M03_phone_bottom_macro", P, (0.02, -0.035, -0.125), (0, 0, -0.072), 50, STUDIO, (0.002, 5))
    for v in (0.0, 0.5, 1.0):
        setp(phone, shell_opacity=v)
        st.shot(f"M04_phone_shell_opacity_{v:.1f}", P, (0.10, -0.30, 0.04), (0, 0, 0), 60, STUDIO, (0.005, 10))
    car.location = (4.0, start.location.y, 0)
    st.shot("M05_car_three_quarter", CR, (10.5, -4.6, 2.3), (4.0, 1.75, 0.7), 40, SKY)
    st.shot("M06_car_rear_three_quarter", CR, (-2.5, 7.2, 2.0), (4.0, 1.75, 0.7), 40, SKY)
    for v in (0.0, 0.5, 1.0):
        setp(car, wheel_rotation=v)
        st.shot(f"M10_car_wheel_rotation_{v:.1f}", CR, (5.6, -2.6, 0.55), (5.3, 1.0, 0.36), 35, SKY)
    setp(car, wheel_rotation=0)
    car.location = (-2.0, start.location.y, 0)
    st.shot("M07_road_wide_shot01_framing", CR, (-13.0, -9.5, 7.5), (5.0, 1.75, 0.4), 28, SKY)
    car.location = stop.location
    st.shot("M08_car_at_barrier_profile", CR, (11.5, -8.5, 1.3), (11.9, 1.75, 0.75), 45, SKY)
    st.shot("M09_road_top_down", CR, (9.0, 1.75, 26.0), (9.0, 1.76, 0.0), 35, SKY)


# ------------------------------------------------------------------ mechanism
def group_mech():
    st = Stage({"i": ("phone_interior_concept", ["ASSET_PhoneInterior"]), "a": ("sensor_accel_concept", ["ASSET_SensorAccel"]),
                "g": ("sensor_gyro_concept", ["ASSET_SensorGyro"]), "b": ("sensor_baro_concept", ["ASSET_SensorBaro"]),
                "p": ("phone_exterior", ["ASSET_Phone"])},
               [("Key", 3.0, (50, 0, -35), 0), ("Fill", 1.2, (60, 0, 150), 0)], (0.05, 0.06, 0.09), samples=48)
    D = bpy.data.objects
    INT, A, G, B, PHONE = D["PHONEINT_Root"], D["ACCEL_Root"], D["GYRO_Root"], D["BARO_Root"], D["PHONE_Root"]
    I, PH = "ASSET_PhoneInterior", "ASSET_Phone"
    setp(INT, glow_processor=1.2, glow_accel=2.5, glow_gyro=2.5, glow_baro=2.5, glow_gps=2.5, glow_mic=2.5)
    st.shot("X01_interior_alone_front", [I], (0.0, -0.33, 0.0), (0, 0, 0), 60, None, (0.005, 10))
    setp(PHONE, shell_opacity=0.18, screen_glow=0.0)
    st.shot("X02_interior_in_shell_xray_three_quarter", [I, PH], (0.11, -0.31, 0.03), (0, 0, 0), 60, None, (0.005, 10))
    setp(PHONE, shell_opacity=1.0)
    st.shot("X03_shell_solid_hides_interior", [I, PH], (0.11, -0.31, 0.03), (0, 0, 0), 60, None, (0.005, 10))
    MC, MT = (0.0, -3.9, 3.6), (0, 0, 0.15)
    BC, BT = (0.0, -3.6, 2.9), (0, 0, 0.3)
    HC = (0.0, -1.3, 4.6)  # high angle on the membrane
    for v in (0.0, 0.5, 1.0):
        setp(A, displacement=v, mass_glow=0.6 if v else 0)
        st.shot(f"X04_accel_displacement_{v:.1f}", ["ASSET_SensorAccel"], MC, MT, 28)
    for v in (0.0, 0.5, 1.0):
        setp(G, twist=v, vibration=0, ring_glow=1.0 if v else 0)
        st.shot(f"X06_gyro_twist_{v:.1f}", ["ASSET_SensorGyro"], MC, MT, 28)
    for v in (0.0, 0.5, 1.0):
        setp(G, twist=0, vibration=v, ring_glow=1.0 if v else 0)
        st.shot(f"X07_gyro_vibration_{v:.1f}", ["ASSET_SensorGyro"], MC, MT, 28)
    for v in (-1.0, 0.0, 0.5, 1.0):
        setp(B, pressure=v, membrane_glow=0.3 if v else 0)
        st.shot(f"X08_baro_pressure_{v:+.1f}", ["ASSET_SensorBaro"], BC, BT, 28)
        st.shot(f"X09_baro_high_angle_pressure_{v:+.1f}", ["ASSET_SensorBaro"], HC, (0, 0, 0.3), 30)


# ------------------------------------------------------------------ support
def group_support():
    files = {"phone": ("phone_exterior", ["ASSET_Phone"]), "int": ("phone_interior_concept", ["ASSET_PhoneInterior"]),
             "car": ("car_stylized", ["ASSET_Car"]), "road": ("road_set", ["ASSET_Road"]), "dash": ("car_interior_dash", ["ASSET_CarDash"]),
             "cut": ("car_cutaway", ["ASSET_CarCutaway"]), "ui": ("phone_ui_screens", ["ASSET_PhoneUI"]), "mini": ("mini_cars", ["ASSET_MiniCars"]),
             "fx": ("fx_schematics", ["ASSET_FX_PressureWave", "ASSET_FX_SoundRipple", "ASSET_FX_CallWave", "ASSET_FX_GpsTrail", "ASSET_FX_SignalTracers"])}
    st = Stage(files, [("Key", 3.0, (50, 0, -35), 0), ("Fill", 1.0, (60, 0, 150), 0)], DARK)
    D = bpy.data.objects
    PHONE, UI, INT, CAR, CUT = D["PHONE_Root"], D["PHONEUI_Root"], D["PHONEINT_Root"], D["CAR_Root"], D["CUT_Root"]
    UI.parent = PHONE
    INT.parent = PHONE
    D["FXSIG_Root"].parent = PHONE
    bpy.context.view_layer.update()
    PU = ["ASSET_Phone", "ASSET_PhoneUI"]
    UICAM = ((0.04, -0.30, 0.01), (0, 0, 0), 60, DARK, (0.005, 500))
    for v in (0.0, 0.5, 1.0):
        setp(UI, alert_visible=1, call_visible=0, countdown=v)
        st.shot(f"S01_ui_alert_countdown_{v:.1f}", PU, *UICAM)
    for v in (0.0, 0.5, 1.0):
        setp(UI, alert_visible=v, call_visible=0, countdown=0.5)
        st.shot(f"S01b_ui_alert_visible_{v:.1f}", PU, *UICAM)
    for v in (0.0, 0.5, 1.0):
        setp(UI, alert_visible=0, call_visible=v)
        st.shot(f"S02_ui_call_visible_{v:.1f}", PU, *UICAM)
    setp(UI, call_visible=0)
    setp(PHONE, shell_opacity=0.12)
    setp(INT, glow_processor=1.0, glow_accel=2, glow_gyro=2, glow_baro=2, glow_gps=2, glow_mic=2)
    for v in (0.0, 0.55, 1.0):
        setp(D["FXSIG_Root"], flow=v, strength=4)
        st.shot(f"S03_signal_tracers_flow_{v:.2f}", ["ASSET_Phone", "ASSET_PhoneInterior", "ASSET_FX_SignalTracers"], (0.02, -0.30, 0.0), (0, 0, 0), 60, DARK, (0.005, 500))
    setp(PHONE, shell_opacity=1.0)
    mic = D["ANCHOR_MicHole"].matrix_world.translation.copy()
    place(D["FXSOUND_Root"], Matrix.Translation(mic + Vector((0, 0, -0.006))))
    for v in (0.0, 0.35, 0.5, 1.0):
        setp(D["FXSOUND_Root"], phase=v)
        st.shot(f"S04_sound_ripple_phase_{v:.2f}", ["ASSET_Phone", "ASSET_FX_SoundRipple"], (0.03, -0.05, -0.115), tuple(mic), 50, DARK, (0.002, 5))
    mount = D["ANCHOR_PhoneMount"].matrix_world.copy()
    place(PHONE, mount)
    setp(UI, alert_visible=1, countdown=0.75)
    tgt = tuple(mount.translation)
    st.shot("S05_dash_driver_view_alert", ["ASSET_CarDash", "ASSET_Phone", "ASSET_PhoneUI"], (-0.62, -0.20, 0.30), tgt, 30, SKY)
    setp(UI, alert_visible=0, call_visible=1)
    place(D["FXCALL_Root"], Matrix.Translation(mount.translation + Vector((0, 0, 0.09))) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    for v in (0.0, 0.5, 1.0):
        setp(D["FXCALL_Root"], phase=v)
        st.shot(f"S06_dash_call_wave_phase_{v:.1f}", ["ASSET_CarDash", "ASSET_Phone", "ASSET_PhoneUI", "ASSET_FX_CallWave"], (-0.48, -0.02, 0.02), (0.046, 0.06, 0.30), 28, SKY)
    place(CUT, Matrix.Identity(4))
    setp(UI, call_visible=0)
    cut_dash = next(o for o in st.colls["ASSET_CarCutaway"].all_objects if o.name.startswith("ANCHOR_Dash")).matrix_world.translation.copy()
    place(PHONE, Matrix.Translation(cut_dash + Vector((0, 0, 0.09))) @ Matrix.Rotation(math.radians(-90), 4, "Z"))
    ws = next(o for o in st.colls["ASSET_CarCutaway"].all_objects if o.name.startswith("ANCHOR_WaveStart")).matrix_world.translation.copy()
    place(D["FXWAVE_Root"], Matrix.Translation(ws) @ Matrix.Rotation(math.radians(180), 4, "Z"))
    for v in (0.0, 0.5, 0.75, 1.0):
        setp(D["FXWAVE_Root"], travel=v, strength=0.7)
        st.shot(f"S07_cutaway_pressure_wave_travel_{v:.2f}", ["ASSET_CarCutaway", "ASSET_Phone", "ASSET_FX_PressureWave"], (0.1, -5.2, 1.25), (0.1, 0.4, 0.95), 50, SKY)
    stop = D["ANCHOR_CarStop"].matrix_world.translation.copy()
    place(CAR, Matrix.Translation(stop))
    place(D["FXGPS_Root"], Matrix.Translation(stop + Vector((-24.0, 0, 0))))
    for v in (0.0, 0.5, 1.0):
        setp(D["FXGPS_Root"], progress=v)
        st.shot(f"S08_gps_trail_progress_{v:.1f}", ["ASSET_Road", "ASSET_Car", "ASSET_FX_GpsTrail"], (stop.x - 9.0, 1.74, 34.0), (stop.x - 9.0, 1.75, 0), 32, SKY)
    for v in (0.0, 0.5, 0.85, 1.0):
        setp(D["MINI_Root"], drive=v)
        st.shot(f"S09_mini_cars_drive_{v:.2f}", ["ASSET_MiniCars"], (-3.2, -3.6, 3.4), (0, 0, 0), 30, DARK)


for name, fn in (("master", group_master), ("mech", group_mech), ("support", group_support)):
    if GROUP in (name, "all"):
        fn()
(OUT / f"render_log_{GROUP}.json").write_text(json.dumps(LOG, indent=1) + "\n", encoding="utf-8")
secs = [r["seconds"] for r in LOG["renders"]]
print("RENDER_DONE", len(secs), "max s", max(secs) if secs else 0, "all exist", all(r["exists"] for r in LOG["renders"]))
