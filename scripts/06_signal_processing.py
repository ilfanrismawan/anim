"""Pure normalized educational signal processing; no Apple algorithm or units claimed."""
def compare_baseline(response,baseline=1.,maximum_drop=.65):
 change=max(0.,min(1.,float(response)))*maximum_drop
 return {'baseline':baseline,'current':baseline-change,'change':change,'convention':'positive change = baseline - current'}

def weighted_centroid(records,width,height,node_floor=.005,minimum_total=.08):
 meaningful=[(r,max(0.,r['change'])) for r in records if r['change']>=node_floor]
 total=sum(v for r,v in meaningful)
 if total<minimum_total:return {'valid':False,'x_local':None,'y_local':None,'x_normalized':None,'y_normalized':None,'total_weight':total,'meaningful_nodes':len(meaningful)}
 x=sum(v*r['local_coordinate'][0] for r,v in meaningful)/total;y=sum(v*r['local_coordinate'][1] for r,v in meaningful)/total
 return {'valid':True,'x_local':x,'y_local':y,'x_normalized':x/width+.5,'y_normalized':y/height+.5,'total_weight':total,'meaningful_nodes':len(meaningful)}

def preview_event(frame,stage,estimate,start,end):
 """Explicit presentation window; no hidden history and no OS input driver.
 Sensor validity gates detection. BEGIN/MOVE/END are scheduled for the technical demo.
 """
 detected=bool(estimate['valid'] and stage>=6 and start<=frame<=end)
 state='TOUCH_BEGIN' if detected and frame==start else 'TOUCH_MOVE' if detected else 'TOUCH_END' if frame==end+1 and estimate['valid'] else 'NO_TOUCH'
 has_coordinates=bool(estimate['valid'] and state!='NO_TOUCH')
 return {'touch_detected':detected,'touch_x':estimate['x_normalized'] if has_coordinates else None,'touch_y':estimate['y_normalized'] if has_coordinates else None,'input_state':state,'coordinates_valid':has_coordinates,'semantics':'explicit preview window gated by valid centroid; not a production edge detector'}
