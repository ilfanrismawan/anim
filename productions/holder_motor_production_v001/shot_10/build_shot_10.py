import bpy, math
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT.parent / 'shot_08' / 'shot_08_full_60fps_1080.blend'
bpy.ops.wm.open_mainfile(filepath=str(SRC))
scene = bpy.context.scene
scene.frame_set(1387)

# Hide side-cutaway optics: this shot is a clean, top-down conceptual view.
for o in list(scene.objects):
    if o.name.startswith('S06_') or o.name.startswith('CAM_SHOT_08'):
        o.hide_render = True

def mat(name, color, rough=.35, metallic=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1); m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metallic
    return m

graphite=mat('S10 | anodized camera graphite',(0.035,.047,.061),.24,.72)
edge=mat('S10 | machined titanium edge',(.24,.29,.33),.22,.8)
glass=mat('S10 | coated optical glass',(.09,.25,.30),.14,.28)
sensor=mat('S10 | sensor ceramic',(.012,.023,.031),.32,.25)
gold=mat('S10 | sensor contacts',(.52,.31,.10),.25,.75)
potmat=mat('S10 | terracotta target',(.68,.25,.17),.36,.03)
leaf=mat('S10 | target foliage',(.20,.53,.32),.4,.02)
soil=mat('S10 | target soil',(.10,.065,.045),.8,0)

def cylinder(name, radius, depth, loc, material, vertices=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material)
    bevel=o.modifiers.new('Precision softened edge','BEVEL'); bevel.width=min(depth*.22,.00018); bevel.segments=3
    o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return o

def annulus(name, outer, inner, depth, z, material):
    n=128; verts=[]; faces=[]
    for zz in (-depth/2,depth/2):
        for r in (outer,inner):
            for i in range(n):
                a=2*math.pi*i/n; verts.append((r*math.cos(a),r*math.sin(a),z+zz))
    # outer wall, inner wall, top, bottom
    for i in range(n):
        j=(i+1)%n
        faces += [(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),
                  (2*n+i,2*n+j,3*n+j,3*n+i),(i,n+i,n+j,j)]
    mesh=bpy.data.meshes.new(name+' mesh'); mesh.from_pydata(verts,[],faces); mesh.materials.append(material)
    o=bpy.data.objects.new(name,mesh); scene.collection.objects.link(o)
    bevel=o.modifiers.new('Micro chamfer','BEVEL'); bevel.width=depth*.16; bevel.segments=3
    o.modifiers.new('Corner normals','WEIGHTED_NORMAL')
    return o

def uv(name, loc, scale, material, segments=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
    bpy.ops.object.shade_smooth(); return o

# Sensor substrate and four exposed gold contacts.
board=cylinder('S10 | square sensor substrate',.0069,.00034,(0,0,.1600),sensor,4)
board.rotation_euler[2]=math.pi/4
chip=cylinder('S10 | image sensor',.0048,.00016,(0,0,.16030),edge,4); chip.rotation_euler[2]=math.pi/4
for i,(x,y) in enumerate([(-.0058,-.0058),(-.0058,.0058),(.0058,-.0058),(.0058,.0058)]):
    c=cylinder('S10 | contact %02d'%i,.00042,.00012,(x,y,.16028),gold,24)

# A small, legible optical target image on the sensor; all parts move together by a reduced amount.
image=bpy.data.objects.new('S10 | stabilized target image',None); scene.collection.objects.link(image)
image.location=(0,0,.16048)
def parent_keep(o,p):
    mw=o.matrix_world.copy(); o.parent=p; o.matrix_world=mw
target_back=cylinder('S10 | image field',.00335,.00005,(0,0,.16050),mat('S10 | image field',(.12,.19,.20),.75),64); parent_keep(target_back,image)
pot=cylinder('S10 | potted target',.00070,.00115,(0,-.00165,.16115),potmat,32); parent_keep(pot,image)
soilcap=cylinder('S10 | soil in target pot',.00061,.00007,(0,-.00165,.16177),soil,32); parent_keep(soilcap,image)
stem=cylinder('S10 | target stem',.000075,.00155,(0,-.00055,.1613),leaf,16); parent_keep(stem,image)
for i,(x,y,sx,sy) in enumerate([(-.0005,.00005,.00055,.00027),(.00052,.00038,.00055,.00028),(-.00048,.0008,.00053,.00027),(.00047,.00115,.00050,.00026)]):
    l=uv('S10 | target leaf %02d'%i,(x,y,.16148),(sx,sy,.00011),leaf); parent_keep(l,image)

# Moving camera housing and compensating optical carrier shown as concentric precision rings.
housing=annulus('S10 | moving outer housing',.0101,.00865,.00125,.176,graphite)
annulus('S10 | bright machined rim',.0100,.00972,.00025,.17670,edge)
carrier=annulus('S10 | compensating lens carrier',.0072,.00535,.00105,.169,glass)
annulus('S10 | carrier retaining ring',.00745,.00712,.00035,.1697,edge)
annulus('S10 | inner optical seat',.00545,.00508,.0003,.1678,graphite)
# Fine concentric engraved detail, understated and physically plausible.
annulus('S10 | inner coated bevel',.00495,.00482,.00010,.1642,glass)

# Locked orthographic camera looking down the optical axis.
for o in list(scene.objects):
    if o.type=='CAMERA': bpy.data.objects.remove(o,do_unlink=True)
cam_data=bpy.data.cameras.new('CAMDATA_SHOT_10'); cam=bpy.data.objects.new('CAM_SHOT_10',cam_data); scene.collection.objects.link(cam)
cam_data.type='ORTHO'; cam_data.ortho_scale=.031; cam_data.lens=50
cam.location=(0,0,.38); cam.rotation_euler=(0,0,0); scene.camera=cam
cam_data.dof.use_dof=False; cam_data.clip_start=.001; cam_data.clip_end=2

# Gentle studio lighting and dark blue-gray backdrop beneath the sensor stack.
backmat=mat('S10 | midnight blue backdrop',(.018,.032,.048),.82,0)
cylinder('S10 | backdrop',.06,.0004,(0,0,.1587),backmat,128)
scene.world.color=(.025,.035,.05)
for o in list(scene.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o,do_unlink=True)
def area(name, loc, power, size, color):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,.17))-o.location).to_track_quat('-Z','Y').to_euler()
area('S10 | cool key',(.015,-.01,.32),.45,.065,(.72,.84,1.0))
area('S10 | warm edge',(-.02,.018,.29),.25,.045,(1.0,.68,.43))

# Slow explanatory sway: housing moves, carrier counters it, sensor image motion is reduced.
start,end=1807,2046
for frame,dx in [(start,-.00065),(start+40,-.00065),(start+100,.00065),(start+150,.00065),(end,-.00035)]:
    housing.location.x=dx; housing.keyframe_insert(data_path='location',frame=frame,group='Housing sway')
    carrier.location.x=-dx*.72; carrier.keyframe_insert(data_path='location',frame=frame,group='Lens compensation')
    image.location.x=dx*.16; image.keyframe_insert(data_path='location',frame=frame,group='Reduced image motion')
for act in bpy.data.actions:
    for fc in getattr(act,'fcurves',[]):
        for kp in fc.keyframe_points: kp.interpolation='BEZIER'

scene.frame_start=start; scene.frame_end=end; scene.render.engine='BLENDER_EEVEE'
scene.render.fps=60; scene.render.fps_base=1.0
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=100
if hasattr(scene,'eevee') and hasattr(scene.eevee,'taa_render_samples'): scene.eevee.taa_render_samples=32
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.render.filepath=str(ROOT/'full_frames'/'S10_')
scene['shot_id']='SHOT_10'; scene['shot_description']='Locked top-down schematic close-up: camera housing sway, counter-shifting lens carrier and reduced target-image motion on the sensor.'
scene['scientific_caveat']='Conceptual optical diagram with exaggerated motion; not a measured ray trace or reconstruction of a particular iPhone SKU.'
scene['output_spec']='1080x1920; Eevee; 60 fps; 240 frames'
scene.frame_set(start)
out=ROOT/'shot_10_full_60fps_1080.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('SHOT10_READY',out,scene.render.engine,scene.frame_start,scene.frame_end,scene.render.resolution_x,scene.render.resolution_y,scene.render.fps)
