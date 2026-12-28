"""Pure replay of persisted input records; no bpy, hidden history or frame-only opening."""
import math

def smooth(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def evaluate(events,frame,settings,commands=()):
 target=-1;app=-1;start=None;start_frame=None;eligible=False;max_move=0.;active=False;release=None;opened=None;closing=None;reason='';last='IDLE';last_xy=None;cancel_frame=None
 records=[r for r in events if r['frame']<=frame]+[{'frame':r['frame'],'event':'_CLOSE_APP'} for r in commands if r['frame']<=frame and r['command']=='CLOSE_APP']
 for e in sorted(records,key=lambda r:r['frame']):
  t=e['frame']
  if closing is not None and t>=closing+settings['close_animation_duration']:
   app=-1;target=-1;opened=None;release=None;closing=None;active=False;eligible=False;last='IDLE'
  kind=e['event'];xy=e.get('ui');valid=bool(e.get('valid') and xy is not None);hit=e.get('target') if valid else None
  if kind=='_CLOSE_APP':
   if opened is not None and t>=opened:closing=t
   continue
  if kind=='TOUCH_BEGIN' and app<0:
   closing=None;opened=None
   target=hit if hit is not None else -1;active=valid and target>=0;eligible=active;start=xy;start_frame=t;max_move=0.;reason='' if active else 'no valid icon';release=None;cancel_frame=None;last='PRESSED' if active else 'IDLE'
  elif kind=='TOUCH_MOVE' and active:
   if valid:max_move=max(max_move,math.hypot(xy[0]-start[0],xy[1]-start[1]))
   if not valid or max_move>settings['tap_movement_threshold']:eligible=False;reason='movement threshold' if valid else 'invalid move';cancel_frame=cancel_frame or t;last='DRAGGING'
  elif kind=='TOUCH_END' and active:
   if valid:max_move=max(max_move,math.hypot(xy[0]-start[0],xy[1]-start[1]))
   accepted=eligible and valid and hit==target and max_move<=settings['tap_movement_threshold'] and t-start_frame<=settings['tap_duration_threshold']
   active=False;release=t
   if accepted:app=target;opened=t+settings['release_animation_duration'];last='RELEASED'
   else:eligible=False;cancel_frame=cancel_frame or t;last='CANCELLED';reason=reason or 'release target or duration invalid'
  elif kind=='NO_TOUCH' and active:
   active=False;eligible=False;release=t;cancel_frame=cancel_frame or t;last='CANCELLED';reason='controller contact lost without valid release'
  if valid:last_xy=xy
 # Close commands are explicit UI commands, not fabricated controller touches.
 press=0.;op=0.;cp=0.;state=last
 if active:
  state='PRESSED' if eligible else 'DRAGGING';press=smooth((frame-start_frame)/settings['press_animation_duration']) if eligible else max(0.,1-smooth((frame-cancel_frame)/settings['release_animation_duration']))
 elif opened is not None:
  press=1-smooth((frame-release)/settings['release_animation_duration']);op=smooth((frame-opened)/settings['open_animation_duration']);state='RELEASED' if frame<opened else 'OPENING' if op<1 else 'APP_OPEN'
 elif release is not None:
  press=1-smooth((frame-(cancel_frame or release))/settings['release_animation_duration']);state='CANCELLED' if frame-release<=settings['release_animation_duration'] else 'IDLE'
 if closing is not None:
  cp=smooth((frame-closing)/settings['close_animation_duration']);op*=1-cp;state='CLOSING' if cp<1 else 'IDLE'
  if cp>=1:app=-1;target=-1;press=0.
 return {'state':state,'selected_icon':target,'app_id':app,'press_progress':press,'open_progress':op,'close_progress':cp,'tap_eligible':eligible,'max_displacement':max_move,'cancel_reason':reason,'touch_position':last_xy,'opening_start':opened,'release_frame':release,'closing_start':closing}
if __name__=='__main__':print('Pure event replay evaluator ready')
