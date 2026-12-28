"""Build SET_film_studio_cinema.blend (meters, Z up, Eevee Blender 5.2.3).
Contains two clean collections:
  1) SET_film_studio_cinema (STU_Root): studio floor, dark backdrop, 2 tripod Fresnel spotlights,
     dolly track rails, film camera on dolly with open matte-box portal (SHOT_13..16 & SHOT_18)
  2) SET_cinema_theater (THE_Root): cinema auditorium, rows of red seats, glowing movie screen showing
     procedural silhouette of hopping figure (zero fake movie title text!) for SHOT_16 & SHOT_17
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from mathutils import Vector
import bpy
import pc_common as C
import pc_mats as M

deg = math.radians
C.reset()
sc = bpy.context.scene

# =========================================================================
# 1. SET_film_studio_cinema
# =========================================================================
col_stu = C.collection("SET_film_studio_cinema")
stu_root = C.empty("STU_Root", col_stu, kind="CUBE", size=0.4)
C.prop(stu_root, "spot_power", 1.0, "Studio spotlight power 0=off (SHOT_18), 1=on", 0.0, 2.0)
C.prop(stu_root, "room_warm", 0.0, "Soft warm studio house light 0..1 (SHOT_18 ending)", 0.0, 1.0)

MAT_CONCRETE = M.earth_soil("MAT_Stu_Concrete", (0.18, 0.19, 0.21), rough=0.72)
MAT_CURTAIN = M.cloth_cotton("MAT_Stu_Curtain", (0.04, 0.045, 0.06), rough=0.95)
MAT_METAL = M.principled("MAT_Stu_Metal", (0.14, 0.15, 0.17), rough=0.35, metal=0.85)
MAT_CHROME = M.principled("MAT_Stu_Chrome", (0.75, 0.77, 0.80), rough=0.22, metal=0.95)
MAT_CABLE = M.principled("MAT_Stu_Cable", (0.04, 0.04, 0.045), rough=0.5)
MAT_TAPE_YEL = M.principled("MAT_Stu_TapeYellow", (0.88, 0.72, 0.12), rough=0.6)
MAT_LENS_GLOW = M.principled("MAT_Stu_SpotlightBulb", (1.0, 0.94, 0.82), emit=(1.0, 0.94, 0.82), emit_strength=8.0)
MAT_WHITE = M.principled("MAT_Stu_White", (0.92, 0.92, 0.92), rough=0.5)
MAT_GLASS = M.principled("MAT_Stu_Glass", (0.45, 0.65, 0.85), rough=0.08, alpha=0.22, blended=True)

# Floor & Dark Backdrop Curtain
C.box("STU_Floor", col_stu, (0, 0, -0.05), (14.0, 14.0, 0.10), MAT_CONCRETE, parent=stu_root)
C.box("STU_Backdrop", col_stu, (0, 4.5, 2.2), (10.0, 0.12, 4.4), MAT_CURTAIN, parent=stu_root)
# Yellow gaffer tape X mark where actor stands
for ang in (45, -45):
    t = C.box(f"STU_MarkTape_{ang}", col_stu, (0, 0.6, 0.003), (0.42, 0.045, 0.004), MAT_TAPE_YEL, parent=stu_root)
    t.rotation_euler.z = deg(ang)

# Steel Dolly Track & Film Camera on Dolly (at Y = -2.2 facing +Y toward actor at Y=0.6)
for sx in (-0.36, 0.36):
    C.cylinder_between(f"STU_DollyRail_{'L' if sx > 0 else 'R'}", col_stu, (sx, -3.6, 0.04), (sx, -0.8, 0.04),
                       0.022, MAT_CHROME, parent=stu_root)
for ry in (-3.2, -2.5, -1.8, -1.1):
    C.box(f"STU_RailSleeper_{ry}", col_stu, (0, ry, 0.015), (0.84, 0.07, 0.028), MAT_METAL, parent=stu_root)

dolly = C.empty("STU_CameraDolly", col_stu, loc=(0, -2.15, 0.06), parent=stu_root)
C.box("STU_DollyPlatform", col_stu, (0, -2.15, 0.11), (0.82, 0.95, 0.06), MAT_METAL, parent=dolly, bev=0.01)
for wx in (-0.36, 0.36):
    for wy in (-2.5, -1.8):
        w = C.prim("cyl", f"STU_DollyWheel_{wx}_{wy}", col_stu, radius=0.045, depth=0.04,
                   location=(wx, wy, 0.065), rotation=(0, deg(90), 0), parent=dolly)
        C.assign(w, MAT_METAL)

# Tripod pedestal & Cinema Camera Body (facing +Y)
C.cylinder_between("STU_CamPedestal", col_stu, (0, -2.15, 0.14), (0, -2.15, 1.15), 0.055, MAT_METAL, parent=dolly)
cam_body = C.box("STU_CinemaCamBody", col_stu, (0, -2.15, 1.24), (0.24, 0.38, 0.22), MAT_METAL, parent=dolly, bev=0.015)
for my in (-2.26, -2.04):
    mag = C.prim("cyl", f"STU_FilmReel_{my}", col_stu, radius=0.12, depth=0.07,
                 location=(0.0, my, 1.44), rotation=(0, deg(90), 0), parent=cam_body)
    C.assign(mag, MAT_METAL)
# Lens barrel + hollow matte box portal (so SHOT_16 perspective_morph can fly right through the frame!)
C.cylinder_between("STU_CamLensBarrel", col_stu, (0, -1.96, 1.24), (0, -1.78, 1.24), 0.068, MAT_CHROME, parent=cam_body)
mb_center = (0, -1.72, 1.24)
for nm, loc, dims in (
    ("STU_MatteBox_Top", (0, -1.72, 1.335), (0.24, 0.10, 0.018)),
    ("STU_MatteBox_Bot", (0, -1.72, 1.145), (0.24, 0.10, 0.018)),
    ("STU_MatteBox_L", (-0.11, -1.72, 1.24), (0.018, 0.10, 0.19)),
    ("STU_MatteBox_R", (0.11, -1.72, 1.24), (0.018, 0.10, 0.19)),
):
    C.box(nm, col_stu, loc, dims, MAT_METAL, parent=cam_body, bev=0.004)
lens_glass = C.prim("plane", "STU_LensGlass", col_stu, size=0.14, location=(0, -1.78, 1.24),
                    rotation=(deg(90), 0, 0), parent=cam_body)
C.assign(lens_glass, MAT_GLASS)

# Iconic striped 3D Clapperboard resting on side crate (no fake text)
C.box("STU_PropCrate", col_stu, (-1.15, -1.4, 0.22), (0.48, 0.48, 0.44), MAT_METAL, parent=stu_root, bev=0.01)
clap = C.empty("PROP_Clapperboard", col_stu, loc=(-1.12, -1.4, 0.56), parent=stu_root)
C.box("Clap_Board", col_stu, (-1.12, -1.4, 0.54), (0.28, 0.02, 0.20), MAT_CABLE, parent=clap, bev=0.004)
for si in range(4):
    C.box(f"Clap_Stripe_{si}", col_stu, (-1.22 + si * 0.065, -1.4, 0.655), (0.032, 0.024, 0.032),
          MAT_WHITE, parent=clap)

# Two Tripod Fresnel Spotlights flanking the actor
for nm, sx, sy, aim_y in (("L", -2.1, -1.5, 0.6), ("R", 2.1, -1.2, 0.6)):
    sp = C.empty(f"STU_SpotTripod_{nm}", col_stu, loc=(sx, sy, 0.0), parent=stu_root)
    for ang in (0, 120, 240):
        r = deg(ang)
        C.cylinder_between(f"STU_SpotLeg_{nm}_{ang}", col_stu, (sx, sy, 0.95),
                           (sx + 0.42 * math.cos(r), sy + 0.42 * math.sin(r), 0.0), 0.016, MAT_CHROME, parent=sp)
    C.cylinder_between(f"STU_SpotMast_{nm}", col_stu, (sx, sy, 0.95), (sx, sy, 2.05), 0.022, MAT_CHROME, parent=sp)
    head = C.cylinder_between(f"STU_SpotHead_{nm}", col_stu, (sx, sy, 2.12),
                              (sx * 0.86, sy + 0.25, 2.04), 0.13, MAT_METAL, parent=sp)
    bulb = C.prim("sphere", f"STU_SpotBulb_{nm}", col_stu, radius=0.095,
                  location=(sx * 0.88, sy + 0.22, 2.05), parent=sp)
    C.assign(bulb, MAT_LENS_GLOW)

    ld = bpy.data.lights.new(f"LIGHT_StudioSpot_{nm}", type="SPOT")
    ld.color = (0.94, 0.96, 1.0) if nm == "L" else (1.0, 0.90, 0.78)
    ld.energy = 650.0
    ld.spot_size = deg(44)
    ld.spot_blend = 0.45
    lo = bpy.data.objects.new(f"LIGHT_StudioSpot_{nm}", ld)
    col_stu.objects.link(lo)
    lo.location = (sx * 0.86, sy + 0.25, 2.04)
    lo.rotation_euler = (Vector((0, aim_y, 0.9)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    C.keep_parent(lo, sp)
    fc = ld.driver_add("energy")
    d = fc.driver; d.type = "SCRIPTED"
    v = d.variables.new(); v.name = "sp"; v.type = "SINGLE_PROP"; v.targets[0].id = stu_root; v.targets[0].data_path = '["spot_power"]'
    d.expression = "650.0 * sp"

# Soft warm room fill light (for SHOT_18 when spotlights turn off)
ld_room = bpy.data.lights.new("LIGHT_StudioWarmRoom", type="AREA")
ld_room.color = (1.0, 0.86, 0.70)
ld_room.energy = 25.0
ld_room.size = 4.0
l_room = bpy.data.objects.new("LIGHT_StudioWarmRoom", ld_room)
col_stu.objects.link(l_room)
l_room.location = (0, -1.2, 3.2)
l_room.rotation_euler = (deg(18), 0, 0)
C.keep_parent(l_room, stu_root)
fc = ld_room.driver_add("energy")
d = fc.driver; d.type = "SCRIPTED"
v = d.variables.new(); v.name = "rw"; v.type = "SINGLE_PROP"; v.targets[0].id = stu_root; v.targets[0].data_path = '["room_warm"]'
d.expression = "25.0 + 140.0 * rw"

C.empty("EMPTY_studio_stage_center", col_stu, loc=(0, 0.4, 0.9), parent=stu_root, size=0.25)
C.empty("EMPTY_camera_lens_portal", col_stu, loc=mb_center, parent=stu_root, size=0.16)
C.empty("ANCHOR_ActorSpot", col_stu, loc=(0, 0.6, 0.0), parent=stu_root, size=0.22)
C.empty("ANCHOR_StoolSpot", col_stu, loc=(0, 0.0, 0.0), parent=stu_root, size=0.22)
C.stats(col_stu)

# =========================================================================
# 2. SET_cinema_theater (Placed at Y +25 m so both can live in one file cleanly if needed)
# =========================================================================
col_the = C.collection("SET_cinema_theater")
the_root = C.empty("THE_Root", col_the, loc=(0, 24.0, 0.0), kind="CUBE", size=0.4)
C.prop(the_root, "hop_phase", 0.0, "Projected silhouette vertical hop bounce 0..1", 0.0, 1.0)

MAT_THE_WALL = M.principled("MAT_The_Wall", (0.04, 0.035, 0.055), rough=0.9)
MAT_THE_SEAT = M.principled("MAT_The_RedSeat", (0.45, 0.06, 0.08), rough=0.75)
MAT_THE_SCREEN = M.principled("MAT_The_Screen", (0.72, 0.80, 0.92), rough=0.4, emit=(0.65, 0.76, 0.92), emit_strength=2.2)
MAT_THE_SILHOUETTE = M.principled("MAT_The_ScreenSilhouette", (0.03, 0.04, 0.07), rough=0.9)
MAT_BEAM = M.principled("MAT_The_ProjectorBeam", (0.75, 0.84, 1.0), emit=(0.70, 0.80, 1.0),
                        emit_strength=0.6, alpha=0.08, blended=True)

# Theater room shell
C.box("THE_Floor", col_the, (0, 24.0, -0.05), (9.0, 11.0, 0.10), MAT_THE_WALL, parent=the_root)
C.box("THE_BackWall", col_the, (0, 29.0, 2.4), (9.0, 0.15, 5.0), MAT_THE_WALL, parent=the_root)
for sx in (-4.4, 4.4):
    C.box(f"THE_SideWall_{sx}", col_the, (sx, 24.0, 2.4), (0.15, 11.0, 5.0), MAT_THE_WALL, parent=the_root)

# Glowing Cinema Screen (at Y = 28.6) with 3D-projected silhouette figure right in front of screen (zero fake text)
C.box("THE_ScreenFrame", col_the, (0, 28.75, 2.3), (5.6, 0.12, 3.3), MAT_METAL, parent=the_root, bev=0.02)
C.box("THE_ScreenCanvas", col_the, (0, 28.66, 2.3), (5.2, 0.04, 2.95), MAT_THE_SCREEN, parent=the_root)

# Projected silhouetted hopping pocong shape slightly off canvas surface (body + head + tuft)
sil_grp = C.empty("THE_ScreenSilhouetteGrp", col_the, loc=(0, 28.62, 2.10), parent=the_root)
sil_b = C.ellipsoid_between("THE_ScreenSilhouetteBody", col_the, (0, 28.62, 1.45), (0, 28.62, 2.55), 0.20,
                            MAT_THE_SILHOUETTE, parent=sil_grp)
sil_h = C.prim("sphere", "THE_ScreenSilhouetteHead", col_the, radius=0.14, location=(0, 28.62, 2.74), parent=sil_grp)
sil_t = C.prim("cone", "THE_ScreenSilhouetteTuft", col_the, vertices=12, radius1=0.09, radius2=0.03, depth=0.22,
               location=(0, 28.62, 2.94), parent=sil_grp)
for obj_s in (sil_b, sil_h, sil_t):
    obj_s.scale.y = 0.08
    C.apply_scale(obj_s)
    C.assign(obj_s, MAT_THE_SILHOUETTE)
C.drive(sil_grp, "location", 2, the_root, "hop_phase", "2.10 + 0.45 * abs(sin(var * 3.14159))")

# Soft projector cone beam stopping cleanly in front of screen
beam = C.prim("cone", "THE_ProjectorBeam", col_the, vertices=24, radius1=1.4, radius2=0.15, depth=7.2,
              location=(0, 24.3, 3.15), rotation=(deg(82), 0, 0), parent=the_root)
C.assign(beam, MAT_BEAM)

# 3 stepped rows of red theater seats
for r_idx, (ry, rz) in enumerate(((23.6, 0.0), (22.3, 0.25), (21.0, 0.50))):
    C.box(f"THE_Riser_{r_idx}", col_the, (0, ry, rz - 0.12), (7.0, 1.2, 0.25), MAT_THE_WALL, parent=the_root)
    for cx in (-1.65, -0.82, 0.0, 0.82, 1.65):
        C.box(f"THE_SeatBase_{r_idx}_{cx}", col_the, (cx, ry, rz + 0.25), (0.58, 0.52, 0.16), MAT_THE_SEAT, parent=the_root, bev=0.02)
        C.box(f"THE_SeatBack_{r_idx}_{cx}", col_the, (cx, ry - 0.22, rz + 0.62), (0.58, 0.14, 0.68), MAT_THE_SEAT, parent=the_root, bev=0.02)

# Soft screen bounce light onto audience faces
ld_scr = bpy.data.lights.new("LIGHT_CinemaScreenBounce", type="AREA")
ld_scr.color = (0.70, 0.82, 1.0)
ld_scr.energy = 160.0
ld_scr.size = 3.2
l_scr = bpy.data.objects.new("LIGHT_CinemaScreenBounce", ld_scr)
col_the.objects.link(l_scr)
l_scr.location = (0, 28.0, 2.3)
l_scr.rotation_euler = (deg(-85), 0, 0)
C.keep_parent(l_scr, the_root)

C.empty("EMPTY_cinema_screen_center", col_the, loc=(0, 28.6, 2.3), parent=the_root, size=0.25)
C.empty("EMPTY_audience_row", col_the, loc=(0, 22.3, 0.95), parent=the_root, size=0.25)
C.empty("ANCHOR_AudienceKid", col_the, loc=(0, 22.3, 0.25), parent=the_root, size=0.20)
C.stats(col_the)

C.save(C.ASSETS / "SET_film_studio_cinema.blend")

