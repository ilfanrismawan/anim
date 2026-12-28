import am3d
import math

root = am3d.new_asset("CeramicTeapot")

# Teapot body
body_mat = am3d.mat_ceramic("BodyCeramic")
teapot_body = am3d.vessel("Body", radius=0.15, height=0.25, wall=0.004, loc=(0, 0, 0), mat=body_mat)

# Teapot spout
spout_mat = am3d.mat_ceramic("SpoutCeramic")
teapot_spout = am3d.arc("Spout", center=(0.15, -0.2, 0.125), radius=0.02, thickness=0.004, start_deg=-90, end_deg=0, plane='XZ', mat=spout_mat)
am3d.attach(teapot_spout, teapot_body)

# Teapot handle
handle_mat = am3d.mat_ceramic("HandleCeramic")
teapot_handle = am3d.arc("Handle", center=(0.15, -0.2, 0.1), radius=0.01, thickness=0.004, start_deg=-90, end_deg=0, plane='XZ', mat=handle_mat)
am3d.attach(teapot_handle, teapot_body)

# Teapot lid
lid_mat = am3d.mat_ceramic("LidCeramic")
teapot_lid = am3d.vessel("Lid", radius=0.125, height=0.05, wall=0.004, loc=(0, 0, 0.275), mat=lid_mat)
am3d.attach(teapot_lid, teapot_body)

# Adjust proportions and shape
teapot_body.scale = (1.05, 1.05, 1.05)  # Slightly increase size to make it more realistic

# Add design elements
teapot_spout.rotation_euler[2] = math.radians(30)  # Rotate spout slightly for a more natural look
teapot_handle.rotation_euler[2] = math.radians(-30)  # Rotate handle slightly for a more natural look

# Adjust lighting and shadows
bpy.context.scene.world.use_nodes = True
nodes = bpy.context.scene.world.node_tree.nodes
links = bpy.context.scene.world.node_tree.links
for node in nodes:
    if node.type == 'OUTPUT_WORLD':
        links.remove(node.inputs['Surface'].links[0])
        light_node = nodes.new('ShaderNodeEmission')
        light_node.location = (-200, 0)
        light_node.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1.0)
        light_node.inputs['Strength'].default_value = 5.0
        links.new(light_node.outputs['Emission'], node.inputs['Surface'])
        break

# Finalize
am3d.finish()