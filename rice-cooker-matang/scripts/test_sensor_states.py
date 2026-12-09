"""Numeric state test for thermo_sensor.blend: blender -b assets/thermo_sensor.blend --python test_sensor_states.py"""
import bpy, json, sys
from mathutils import Vector
O=bpy.data.objects; r=O["SENS_Root"]; sc=bpy.context.scene
def wb(o):
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]; return min(p.z for p in pts), max(p.z for p in pts)
res={}
for att,ex in ((1,0),(0.5,0),(0,0),(1,1)):
    r["attached"]=att; r["explode"]=ex
    for o in O: o.update_tag()
    sc.frame_set(1); bpy.context.view_layer.update()
    mag=wb(O["SENS_MagnetN"]); disc=wb(O["SENS_SpecialMetal"]); cap=wb(O["SENS_Cap"])
    mov=wb(O["SENS_ContactMoving"]); fix=wb(O["SENS_ContactFixed_A"])
    res[f"att{att}_ex{ex}"]={"magnet_to_disc_gap_mm":round((disc[0]-mag[1])*1000,2),"contact_gap_mm":round((mov[0]-fix[1])*1000,2),
        "pushrod_top_z":round(O["ANCHOR_PushRodTop"].matrix_world.translation.z,4),"cap_top_z":round(cap[1],4),
        "spring_scale_z":round(O["SENS_ReturnSpring"].scale.z,3),"rod_bottom_z":round(wb(O["SENS_Rod"])[0],4),"arm_rear_top_z":round(wb(O["SENS_LinkArm"])[1],4)}
print("RESULT",json.dumps(res,indent=1))
