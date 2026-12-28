import bpy
s=bpy.context.scene;s.frame_set(733)
for o in s.objects:
 if o.type!='MESH' or o.hide_render: continue
 v=[o.matrix_world@x.co for x in o.data.vertices]
 if not v: continue
 b=[(min(p[i] for p in v),max(p[i] for p in v)) for i in range(3)]; d=[b[i][1]-b[i][0] for i in range(3)]
 if d[0]>.2 or d[1]>.2 or abs(b[2][0]-.202)<.3 or b[2][0]>.3:
  print(o.name,'bounds',[(round(x,3),round(y,3)) for x,y in b],'hide',o.hide_render)
