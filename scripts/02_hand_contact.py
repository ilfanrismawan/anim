"""Reusable hand/display contact helpers; no permanent phone constraint.
XY and clearance use the prepared screen's local Blender units. Positive clearance
retracts outward. Call align_hand_contact(..., xy=(x,y), clearance=0.02).
Use actual SCREEN_Center matrix when present; otherwise manifest attachment frame.
"""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix

def _manifest(path=None):
 p=Path(path) if path else Path(__file__).resolve().parents[1]/'asset_manifest.json'
 return json.loads(p.read_text())

def screen_frame(manifest_path=None):
 ob=bpy.data.objects.get('SCREEN_Center')
 if ob:return ob.matrix_world.copy()
 return Matrix(_manifest(manifest_path)['attachment_points']['SCREEN_Center']['matrix_world'])

def _skin_points(rig):
 skin=bpy.data.objects[rig['skin_object']];dg=bpy.context.evaluated_depsgraph_get();ev=skin.evaluated_get(dg);mesh=ev.to_mesh()
 try:return skin,[ev.matrix_world@v.co for v in mesh.vertices]
 finally:ev.to_mesh_clear()

def align_hand_contact(rig=None,xy=(0.,0.),clearance=0.02,compression=0.,manifest_path=None,validate=True):
 """Translate rig to place its evaluated fingertip support vertex above display.
 Preserves rig orientation/pose. Refresh after FK/IK, rotation or compression changes.
 Supports arbitrary positions on the actual display polygon; rejects out-of-screen XY,
 negative clearance, and poses that would let another hand part penetrate the screen.
 Returned matrices/vertices are evaluated after skin deformation, not bone estimates.
 """
 rig=rig or bpy.data.objects['HAND_Rig'];data=_manifest(manifest_path);frame=screen_frame(manifest_path);inv=frame.inverted()
 w=data['screen_dimensions']['width'];h=data['screen_dimensions']['height'];x,y=map(float,xy)
 if clearance<0:raise ValueError('clearance must be non-negative')
 if abs(x)>w/2 or abs(y)>h/2:raise ValueError('Target is outside screen bounds')
 # Rounded display polygon validation when the working phone is present.
 body=bpy.data.objects.get(data['screen_geometry']['object'])
 if body and body.type=='MESH':
  from mathutils.bvhtree import BVHTree
  face=body.data.polygons[data['screen_geometry']['polygon_index']]
  vs=[inv@(body.matrix_world@body.data.vertices[i].co) for i in face.vertices]
  bvh=BVHTree.FromPolygons(vs,[list(range(len(vs)))]);nearest=bvh.find_nearest(Vector((x,y,0)))
  if nearest[3] is None or nearest[3]>1e-4:raise ValueError('Target is outside rounded display polygon')
 skin=bpy.data.objects[rig['skin_object']];skin.data.shape_keys.key_blocks['Index_TipCompression'].value=max(0.,min(1.,compression))
 bpy.context.view_layer.update();skin,points=_skin_points(rig)
 ids=list(skin['index_distal_vertex_ids']);normal=frame.to_3x3().col[2].normalized()
 idx=min(ids,key=lambda i:points[i].dot(normal))
 contact=bpy.data.objects['FINGER_TouchPoint'];contact.parent=skin;contact.parent_type='VERTEX';contact.parent_vertices=(idx,0,0);contact.matrix_parent_inverse=Matrix.Identity(4);contact.matrix_basis=Matrix.Identity(4)
 desired=frame@Vector((x,y,clearance));delta=desired-points[idx];rig.matrix_world.translation+=delta
 bpy.context.view_layer.update();skin,points=_skin_points(rig)
 candidate=[inv@v for v in points];penetration=min((v.z for v in candidate if abs(v.x)<=w/2 and abs(v.y)<=h/2),default=clearance)
  # Nails follow the distal bones independently, so include their evaluated shells.
 all_height=penetration
 for ob in bpy.data.objects:
  if ob.type!='MESH' or ob==skin or ob.find_armature()!=rig:continue
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
  try:
   for vertex in me.vertices:
    q=inv@(ev.matrix_world@vertex.co)
    if abs(q.x)<=w/2 and abs(q.y)<=h/2:all_height=min(all_height,q.z)
  finally:ev.to_mesh_clear()
 if validate and all_height < -1e-4:
  rig.matrix_world.translation-=delta;bpy.context.view_layer.update()
  raise ValueError('Pose causes screen penetration; curl/reposition non-index fingers or increase clearance. Alignment rolled back.')
 actual=inv@points[idx]
 return {'target_xy':[x,y],'clearance':clearance,'compression':compression,'contact_vertex':idx,'actual_screen_local':list(actual),'alignment_error':(actual-Vector((x,y,clearance))).length,'minimum_skin_height_inside_screen_bounds':penetration,'minimum_all_hand_meshes_height':all_height,'normal_world':list(normal)}

def retract_hand(distance,rig=None,manifest_path=None):
 """Move away from display along +normal without adding a phone constraint."""
 if distance<0:raise ValueError('Retraction distance must be non-negative')
 rig=rig or bpy.data.objects['HAND_Rig'];rig.matrix_world.translation+=screen_frame(manifest_path).to_3x3().col[2].normalized()*distance;bpy.context.view_layer.update()

