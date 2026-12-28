"""Verified Task06 bottom-left normalized -> display-local XY -> UI-root XY."""
import bpy,json,math
from mathutils import Vector

def root():return next(o for o in bpy.data.objects if o.get('touch_response_ui_asset',False))
def config():return json.loads(root()['ui_spec'])
def point_in_polygon(x,y,polygon):
 inside=False
 for a,b in zip(polygon,polygon[1:]+polygon[:1]):
  ax,ay=a[:2];bx,by=b[:2];cross=(x-ax)*(by-ay)-(y-ay)*(bx-ax)
  if abs(cross)<1e-9 and min(ax,bx)-1e-9<=x<=max(ax,bx)+1e-9 and min(ay,by)-1e-9<=y<=max(ay,by)+1e-9:return True
  if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:inside=not inside
 return inside

def controller_to_ui(x,y):
 c=config()
 if x is None or y is None or not math.isfinite(float(x)) or not math.isfinite(float(y)) or not 0<=x<=1 or not 0<=y<=1:return {'valid':False,'ui_x':None,'ui_y':None}
 local=Vector(((x-.5)*c['width'],(y-.5)*c['height'],c['surface_offset']))
 if not point_in_polygon(local.x,local.y,c['outline']):return {'valid':False,'ui_x':None,'ui_y':None}
 world=bpy.data.objects[c['screen_reference']].matrix_world@local;ui=root().matrix_world.inverted()@world
 return {'valid':True,'ui_x':ui.x,'ui_y':ui.y,'screen_local':list(local),'world':list(world)}

def valid_ui_position(x,y):
 c=config();world=root().matrix_world@Vector((x,y,0));p=bpy.data.objects[c['screen_reference']].matrix_world.inverted()@world
 return point_in_polygon(p.x,p.y,c['outline'])
if __name__=='__main__':print(controller_to_ui(.5,.5))
