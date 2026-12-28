"""FX_light_particles: streaks of light raining onto the retina cell field (S12; also usable in S13).
Run: blender -b -P scripts/build_fx_light_particles.py  -> assets/FX_light_particles.blend (collection FX_light_particles)

Geometry Nodes (no particle cache): points scattered over the 18 x 28 m field, each falls at constant speed and wraps
from top (z 8) to the cell tops (z 1.3) using Scene Time -> fully deterministic for any frame / re-render.
Controls on CTRL_Photons:  density 0..1 (fraction of streaks shown: dusk = fewer), speed m/s, brightness.
STYLIZED: 'light = little falling streaks' is a metaphor for a 7-year-old; photons are not visible objects.
"""
import sys
import pathlib

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kw_common as C  # noqa: E402

TOP, BOTTOM = 8.0, 1.3


def gn_tree():
    g = bpy.data.node_groups.new("GN_LightRain", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for name, dv in (("density", 1.0), ("speed", 3.0)):
        s = g.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = dv
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links
    gi = N.new("NodeGroupInput"); gi.location = (-1400, 0)
    go = N.new("NodeGroupOutput"); go.location = (900, 0)
    grid = N.new("GeometryNodeMeshGrid"); grid.location = (-1200, 300)
    grid.inputs["Size X"].default_value = 18.0; grid.inputs["Size Y"].default_value = 28.0
    dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.location = (-1000, 300)
    dist.inputs["Density"].default_value = 5.0; dist.inputs["Seed"].default_value = 3
    L.new(grid.outputs["Mesh"], dist.inputs["Mesh"])
    r1 = N.new("FunctionNodeRandomValue"); r1.data_type = "FLOAT"; r1.location = (-1000, 0); r1.inputs["Seed"].default_value = 7
    cmp = N.new("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "GREATER_THAN"; cmp.location = (-800, 0)
    L.new(r1.outputs["Value"], cmp.inputs["A"]); L.new(gi.outputs["density"], cmp.inputs["B"])
    dele = N.new("GeometryNodeDeleteGeometry"); dele.domain = "POINT"; dele.location = (-600, 300)
    L.new(dist.outputs["Points"], dele.inputs["Geometry"]); L.new(cmp.outputs["Result"], dele.inputs["Selection"])
    r2 = N.new("FunctionNodeRandomValue"); r2.data_type = "FLOAT"; r2.location = (-1000, -250); r2.inputs["Seed"].default_value = 11
    r2.inputs["Max"].default_value = TOP - BOTTOM
    t = N.new("GeometryNodeInputSceneTime"); t.location = (-1000, -450)
    ma = N.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.location = (-800, -350)
    L.new(t.outputs["Seconds"], ma.inputs[0]); L.new(gi.outputs["speed"], ma.inputs[1]); L.new(r2.outputs["Value"], ma.inputs[2])
    wr = N.new("ShaderNodeMath"); wr.operation = "WRAP"; wr.location = (-600, -350)
    L.new(ma.outputs[0], wr.inputs[0]); wr.inputs[1].default_value = TOP - BOTTOM; wr.inputs[2].default_value = 0.0
    z = N.new("ShaderNodeMath"); z.operation = "SUBTRACT"; z.location = (-400, -350); z.inputs[0].default_value = TOP
    L.new(wr.outputs[0], z.inputs[1])
    cz = N.new("ShaderNodeCombineXYZ"); cz.location = (-200, -350); L.new(z.outputs[0], cz.inputs["Z"])
    sp = N.new("GeometryNodeSetPosition"); sp.location = (0, 300)
    L.new(dele.outputs["Geometry"], sp.inputs["Geometry"]); L.new(cz.outputs[0], sp.inputs["Offset"])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.location = (0, 0)
    ico.inputs["Radius"].default_value = 0.014; ico.inputs["Subdivisions"].default_value = 1
    inst = N.new("GeometryNodeInstanceOnPoints"); inst.location = (250, 300)
    L.new(sp.outputs["Geometry"], inst.inputs["Points"]); L.new(ico.outputs["Mesh"], inst.inputs["Instance"])
    inst.inputs["Scale"].default_value = (1.0, 1.0, 11.0)          # streak
    sm = N.new("GeometryNodeSetMaterial"); sm.location = (550, 300)
    L.new(inst.outputs["Instances"], sm.inputs["Geometry"])
    L.new(sm.outputs["Geometry"], go.inputs["Geometry"])
    return g, sm


def main():
    C.reset()
    root_c = C.collection("FX_light_particles")
    R = C.empty("FX_LightParticles_Root", root_c, kind="ARROWS", size=0.8)
    ctrl = C.empty("CTRL_Photons", root_c, loc=(0, -15.5, 3.0), parent=R, kind="SPHERE", size=0.25)
    C.prop(ctrl, "density", 1.0, "Porsi garis cahaya yang tampil (senja = lebih sedikit)", 0.0, 1.0)
    C.prop(ctrl, "speed", 3.0, "Kecepatan jatuh (m/dtk)", 0.0, 20.0)
    C.prop(ctrl, "brightness", 1.0, "Pengali emisi", 0.0, 3.0)
    g, sm = gn_tree()
    m = C.principled("MAT_Photon", (1, 1, 1), 0.5, emit=(1.0, 0.92, 0.75), emit_strength=10.0)
    C.drive(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", None, ctrl, "brightness", "7*var")
    sm.inputs["Material"].default_value = m
    me = bpy.data.meshes.new("FX_LightRain"); o = bpy.data.objects.new("FX_LightRain", me); root_c.objects.link(o)
    o.visible_shadow = False
    mod = o.modifiers.new("LightRain", "NODES"); mod.node_group = g
    # drive the group-input defaults through Value nodes inside the tree (node group = ID, deterministic)
    gi = next(n for n in g.nodes if n.type == "GROUP_INPUT")
    for k, name in enumerate(("density", "speed")):
        val = g.nodes.new("ShaderNodeValue"); val.name = val.label = f"CTRL_{name}"; val.location = (-1400, -300 - 150 * k)
        C.drive(val.outputs[0], "default_value", None, ctrl, name)
        for link in list(g.links):
            if link.from_node == gi and link.from_socket.name == name:
                to = link.to_socket; g.links.remove(link); g.links.new(val.outputs[0], to)
    C.keep_parent(o, R)
    R["note"] = __doc__
    C.stats(root_c)
    C.save(C.ASSETS / "FX_light_particles.blend")


main()
