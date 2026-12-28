import bpy,math
seen=set()
for a in bpy.data.actions:
    for lay in a.layers:
        for st in lay.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    if "rotation" not in fc.data_path: continue
                    q="quaternion" in fc.data_path
                    f=1.0
                    v=fc.evaluate(1)
                    for i in range(2,901):
                        w=fc.evaluate(i)
                        if abs(w-v)>(.8 if q else 2.2):
                            k=[(round(x.co.x,2),round(x.co.y,2),x.interpolation) for x in fc.keyframe_points if i-3<x.co.x<i+2]
                            print("ROT",i,a.name,fc.data_path[-40:],fc.array_index,round(v,2),round(w,2),k[:4])
                        v=w
