"""Task 04 reusable controls. Local x/y are source Blender units, not normalized.
Native shader/transform drivers remain keyframeable after reopening. For keyed per-node
manual weights, call update_visualization() per frame, or install_handlers() once.
Functions discover tagged data and do not depend on material names or world positions.
"""
import bpy,json,math
from mathutils import Vector
from bpy.app.handlers import persistent

def asset_root():
 return next(o for o in bpy.data.objects if o.get('capacitive_electrode_asset',False))
def config():return json.loads(asset_root()['electrode_spec'])
def controller():return bpy.data.objects[config()['control_object']]
def _node_objects():return [bpy.data.objects[n['id']] for n in config()['nodes']]
def _weight(x,y,node,radius,strength):
 d=math.hypot(node['local_coordinate'][0]-x,node['local_coordinate'][1]-y);u=max(0.,1-d/max(radius,1e-9));return strength*u*u*(3-2*u)
def get_nearest_sensor_nodes(x,y,radius):
 """Return nodes inside a local XY radius, distance-sorted; world positions derive from root."""
 if radius<0:raise ValueError('radius must be non-negative')
 root=asset_root();c=controller();cfg=config();tx=(c['touch_x']-.5)*cfg['width'];ty=(c['touch_y']-.5)*cfg['height'];out=[]
 bpy.context.view_layer.update()
 for node in cfg['nodes']:
  p=node['local_coordinate'];d=math.hypot(p[0]-x,p[1]-y)
  if d<=radius:
   ob=bpy.data.objects[node['id']];out.append({**node,'distance':d,'world_coordinate':list(root.matrix_world@Vector(p)),'nominal_visual_highlight_weight':float(ob['nominal_visual_highlight_weight']),'touch_proximity_visualization_weight':_weight(tx,ty,node,c['touch_radius'],c['touch_strength'])})
 return sorted(out,key=lambda n:(n['distance'],n['id']))

def update_visualization(*_):
 """Deterministic metadata/manual-attribute sync; no physics or touch detection."""
 root=asset_root();cfg=config();c=controller();x=(c['touch_x']-.5)*cfg['width'];y=(c['touch_y']-.5)*cfg['height'];marker=bpy.data.objects[cfg['highlight_object']];attribute=marker.data.attributes['nominal_weight']
 for node in cfg['nodes']:
  ob=bpy.data.objects[node['id']];nominal=max(0.,min(1.,ob['nominal_visual_highlight_weight']));ob['touch_proximity_visualization_weight']=_weight(x,y,node,c['touch_radius'],c['touch_strength'])
  for i in range(node['marker_start'],node['marker_start']+node['marker_count']):attribute.data[i].value=nominal
 marker.data.update();c.update_tag();bpy.context.view_layer.update()

def highlight_tx(channel_index,strength=1.):
 cfg=config();i=int(channel_index)
 if not 0<=i<cfg['tx_count']:raise IndexError(i)
 c=controller();c[f'tx_{i:02d}_highlight']=max(0.,min(1.,strength));c.update_tag();bpy.context.view_layer.update();return bpy.data.objects[cfg['tx_objects'][i]]
def highlight_rx(channel_index,strength=1.):
 cfg=config();i=int(channel_index)
 if not 0<=i<cfg['rx_count']:raise IndexError(i)
 c=controller();c[f'rx_{i:02d}_highlight']=max(0.,min(1.,strength));c.update_tag();bpy.context.view_layer.update();return bpy.data.objects[cfg['rx_objects'][i]]
def highlight_node(tx_index,rx_index,strength=1.):
 cfg=config();node=next((n for n in cfg['nodes'] if n['tx_index']==int(tx_index) and n['rx_index']==int(rx_index)),None)
 if node is None:raise IndexError((tx_index,rx_index))
 ob=bpy.data.objects[node['id']];ob['nominal_visual_highlight_weight']=max(0.,min(1.,strength));update_visualization();return ob

def set_touch_visualization(x,y,strength=1.):
 """Set explanatory proximity falloff, in screen-local XY; this is not a physical solver."""
 cfg=config();c=controller();x=max(-cfg['width']/2,min(cfg['width']/2,float(x)));y=max(-cfg['height']/2,min(cfg['height']/2,float(y)));c['touch_x']=max(0.,min(1.,x/cfg['width']+.5));c['touch_y']=max(0.,min(1.,y/cfg['height']+.5));c['touch_strength']=max(0.,min(1.,strength));update_visualization()
 return get_nearest_sensor_nodes(x,y,c['touch_radius'])

def reset_highlights():
 cfg=config();c=controller()
 for family,count in [('tx',cfg['tx_count']),('rx',cfg['rx_count'])]:
  for i in range(count):c[f'{family}_{i:02d}_highlight']=0.
 for ob in _node_objects():ob['nominal_visual_highlight_weight']=0.
 c['touch_strength']=0.;c['grid_highlight']=0.;update_visualization()

@persistent
def _electrode_frame_update(scene,*args):
 try:update_visualization()
 except (StopIteration,KeyError):pass

def install_handlers():
 """Install once per Blender session for keyed per-node nominal attributes.
 Native TX/RX, global and touch shader controls need no handler.
 """
 for callback in list(bpy.app.handlers.frame_change_post):
  if callback.__name__=='_electrode_frame_update':bpy.app.handlers.frame_change_post.remove(callback)
 bpy.app.handlers.frame_change_post.append(_electrode_frame_update)

def remove_handlers():
 for callback in list(bpy.app.handlers.frame_change_post):
  if callback.__name__=='_electrode_frame_update':bpy.app.handlers.frame_change_post.remove(callback)
