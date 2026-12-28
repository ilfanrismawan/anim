import am3d
import math
from mathutils import Vector
import bmesh

root = am3d.new_asset("SideTable")

# Materials
table_mat = am3d.mat_wood(name="TableWood", light=(0.45, 0.27, 0.13), dark=(0.22, 0.12, 0.05), rough=0.55, grain_axis='Z')
leg_mat = am3d.mat_wood(name="LegWood", light=(0.45, 0.27, 0.13), dark=(0.22, 0.12, 0.05), rough=0.55, grain_axis='Z')
drawer_mat = am3d.mat_wood(name="DrawerWood", light=(0.45, 0.27, 0.13), dark=(0.22, 0.12, 0.05), rough=0.55, grain_axis='Z')

# Table top
table_top = am3d.box(name="TableTop", size=(0.5, 0.3, 0.01), loc=(0, 0, 0.15), mat=table_mat, bevel=0.01)
am3d.attach(table_top, root)

# Legs
leg_length = 0.4
leg_radius = 0.02
leg_offset = 0.2
leg1 = am3d.rod(name="Leg1", p0=(-leg_offset, -leg_offset, 0), p1=(0, 0, leg_length), radius=leg_radius, mat=leg_mat, parent=table_top)
leg2 = am3d.rod(name="Leg2", p0=(leg_offset, -leg_offset, 0), p1=(0, 0, leg_length), radius=leg_radius, mat=leg_mat, parent=table_top)
leg3 = am3d.rod(name="Leg3", p0=(-leg_offset, leg_offset, 0), p1=(0, 0, leg_length), radius=leg_radius, mat=leg_mat, parent=table_top)
leg4 = am3d.rod(name="Leg4", p0=(leg_offset, leg_offset, 0), p1=(0, 0, leg_length), radius=leg_radius, mat=leg_mat, parent=table_top)

# Drawer
drawer_width = 0.2
drawer_height = 0.1
drawer_depth = 0.05
drawer_loc = (0, 0, 0.15)
drawer = am3d.box(name="Drawer", size=(drawer_width, drawer_height, drawer_depth), loc=drawer_loc, mat=drawer_mat, bevel=0.01)
am3d.attach(drawer, table_top)

# Anchor points
am3d.anchor("ANCHOR_Drawer", loc=(0, 0, 0.15 + drawer_height / 2), parent=drawer)

# Adjust table top to rest on the ground
table_top.location.z = 0.0

# Remove degenerate faces
table_top_mesh = table_top.data
bmesh_table_top = bmesh.from_mesh(table_top_mesh)
bmesh.ops.remove_doubles(bmesh_table_top, verts=bmesh_table_top.verts, dist=1e-6)
bmesh.ops.triangulate(bmesh_table_top, faces=bmesh_table_top.faces)
bmesh_table_top.to_mesh(table_top_mesh)
table_top_mesh.update()

am3d.finish()