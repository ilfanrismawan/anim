import bpy,time,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path('D:/Anim/arsip/productions/wireless_story_v002');P.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='D:/Anim/arsip/productions/wireless_story_v001/wireless_story_v001.blend',load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(148);s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.image_settings.compression=15;s.eevee.taa_render_samples=32;s.eevee.use_raytracing=False
envfile='D:/Anim/Assets/08_cinematic_environment.blend'
with bpy.data.libraries.load(envfile,link=False) as (a,b):b.objects=['ENV08_OakDesktop','ENV08_SoftBeigeWall']
def place(o,dims,center,rz=0):
    s.collection.objects.link(o);o.parent=None
    bb=[Vector(c) for c in o.bound_box];lo=Vector(tuple(min(v[k] for v in bb) for k in range(3)));hi=Vector(tuple(max(v[k] for v in bb) for k in range(3)));span=hi-lo
    sc=Vector(tuple(dims[k]/span[k] for k in range(3)))
    o.matrix_world=Matrix.Translation(Vector(center))@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((*sc,1))@Matrix.Translation(-(lo+hi)*.5)
desk,wall=b.objects;place(desk,(.64,.77,.0114),(0,.05,-.0057));place(wall,(.86,.009,.5),(.165,0,.25),math.pi/2)
focus=bpy.data.objects.new('BENCH_Focus',None);s.collection.objects.link(focus);focus.location=(0,-.012,.0168)
cam=s.camera;d=cam.data;d.dof.focus_object=focus;d.dof.aperture_fstop=1.4;d.dof.aperture_blades=7
original=(cam.location.copy(),cam.rotation_euler.copy(),d.type)
results=[]
for cycle in range(3):
    for variant in ['studio_32','environment_32','environment_blur_32']:
        desk.hide_render=wall.hide_render=variant=='studio_32'
        d.type='ORTHO';cam.location=original[0];cam.rotation_euler=original[1];d.dof.use_dof=False
        if variant=='environment_blur_32':
            d.type='PERSP';d.lens=50;d.sensor_fit='VERTICAL';d.sensor_height=36
            direction=(Vector((.035,-.09,.30))-Vector(focus.location)).normalized();cam.location=Vector(focus.location)+direction*(.30*50/36)
            cam.rotation_euler=(Vector(focus.location)-cam.location).to_track_quat('-Z','Y').to_euler();d.dof.use_dof=True
        s.render.filepath=str(P/(variant+'.png'));start=time.perf_counter();bpy.ops.render.render(write_still=True)
        r={'cycle':cycle,'variant':variant,'seconds':time.perf_counter()-start,'samples':32,'raytracing':False,'fstop':1.4 if d.dof.use_dof else None};results.append(r);print('BENCHMARK',json.dumps(r),flush=True)
        (P/'benchmark_raw.json').write_text(json.dumps(results,indent=2))
(P/'benchmark_complete.json').write_text(json.dumps({'results':results,'warmup_cycle_excluded':0,'note':'Compare warmed cycles 1 and 2. Blur variant also changes camera projection to perspective, so it measures the practical setup rather than isolated DOF cost. Existing production environment was already enabled, and ray tracing was already Off.'},indent=2))
