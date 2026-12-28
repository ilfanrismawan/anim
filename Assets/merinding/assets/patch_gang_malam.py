import bpy
import math
from pathlib import Path

ASSET_PATH = Path(r"D:\Anim\video\merinding\assets\gang_malam_set.blend")

def main():
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    env_col = bpy.data.collections.get("ENV_GangMalam") or bpy.context.scene.collection

    # 1. Gagang pintu sederhana pada Door_Leaf
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.014, depth=0.14, location=(-1.26, 4.86, 1.02), rotation=(0.0, math.radians(90), 0.0))
    handle = bpy.context.active_object
    handle.name = "Door_Handle"
    mat_metal = bpy.data.materials.get("Mat_DarkMetal")
    if mat_metal:
        handle.data.materials.append(mat_metal)
    for c in list(handle.users_collection):
        c.objects.unlink(handle)
    env_col.objects.link(handle)

    # 2. LED indikator merah kecil di kotak trafo (<= 0.8 W)
    mat_led = bpy.data.materials.new("Mat_TrafoLED")
    if mat_led.node_tree is None:
        mat_led.use_nodes = True
    nt = mat_led.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.15, 0.08, 1.0)
    em.inputs["Strength"].default_value = 6.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(-0.66, 13.18, 2.38))
    led = bpy.context.active_object
    led.name = "Trafo_LED"
    led.data.materials.append(mat_led)
    for c in list(led.users_collection):
        c.objects.unlink(led)
    env_col.objects.link(led)

    bpy.ops.object.light_add(type="POINT", location=(-0.60, 13.10, 2.38))
    l_led = bpy.context.active_object
    l_led.name = "Light_Trafo_LED"
    l_led.data.energy = 0.6
    l_led.data.color = (1.0, 0.15, 0.08)

    # 3. Rim light ujung gang agar kotak trafo & dinding belakang terbaca jelas
    bpy.ops.object.light_add(type="AREA", location=(0.25, 11.8, 3.4), rotation=(math.radians(40), 0.0, 0.0))
    l_end = bpy.context.active_object
    l_end.name = "Light_AlleyEnd_Rim"
    l_end.data.energy = 42.0
    l_end.data.color = (0.55, 0.72, 1.0)
    l_end.data.size = 1.8

    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH))
    print(f"[OK] Patched & saved: {ASSET_PATH}")

if __name__ == "__main__":
    main()
