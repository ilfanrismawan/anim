"""Bounds-based original icon hit testing in rendered UI-root units."""
import importlib.util
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
def adapter():
 s=importlib.util.spec_from_file_location('ui_coords07',BASE/'scripts/07_coordinate_adapter.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def hit_region(x,y,icon):
 cx,cy=icon['position'];w,h=icon['hit_size'];r=icon['hit_radius'];qx=max(abs(x-cx)-(w/2-r),0);qy=max(abs(y-cy)-(h/2-r),0)
 return abs(x-cx)<=w/2 and abs(y-cy)<=h/2 and qx*qx+qy*qy<=r*r+1e-12

def get_icon_at_position(ui_x,ui_y):
 a=adapter()
 if ui_x is None or ui_y is None or not a.valid_ui_position(ui_x,ui_y):return None
 return next((i['id'] for i in a.config()['icons'] if hit_region(ui_x,ui_y,i)),None)
if __name__=='__main__':print('Hit testing ready:',len(adapter().config()['icons']))
