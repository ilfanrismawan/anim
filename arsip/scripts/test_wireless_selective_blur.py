import bpy,json,time
from pathlib import Path
P=Path('D:/Anim/arsip/productions/wireless_story_v002')
bpy.ops.wm.open_mainfile(filepath='D:/Anim/arsip/productions/wireless_story_v001/wireless_story_v001.blend',load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(148);s.eevee.taa_render_samples=32;s.eevee.use_raytracing=False;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
with bpy.data.libraries.load('D:/Anim/Assets/08_cinematic_environment.blend',link=False) as (a,b):b.objects=['ENV08_OakDesktop']
desk=b.objects[0];s.collection.objects.link(desk);desk.parent=None;desk.location=(0,0,-.006);desk.scale=(.03845,)*3
for o in s.objects:o.pass_index=0 if o.name.startswith('ENV08_') else 1
beauty=s.view_layers[0];beauty.use_pass_cryptomatte_object=True;beauty.pass_cryptomatte_depth=6
tree=bpy.data.node_groups.new('REV02_BackgroundFocus','CompositorNodeTree');s.compositing_node_group=tree
tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=tree.nodes.new('CompositorNodeRLayers');rl.scene=s;rl.layer=beauty.name;outputs=[n.name for n in rl.outputs]
mask=tree.nodes.new('CompositorNodeCryptomatteV2');mask.scene=s;mask.layer_name=beauty.name+'.CryptoObject';mask.matte_id=','.join(o.name for o in s.objects if o.type in ['MESH','CURVE','FONT'] and not o.name.startswith('ENV08_'))
blur=tree.nodes.new('CompositorNodeBlur')
if hasattr(blur,'filter_type'):blur.filter_type='GAUSS'
if hasattr(blur,'size_x'):blur.size_x=blur.size_y=24
elif 'Size' in blur.inputs:
    v=blur.inputs['Size'].default_value
    try:blur.inputs['Size'].default_value=tuple(24 for _ in v)
    except TypeError:blur.inputs['Size'].default_value=24
print('BLUR_INPUTS',[(i.name,str(getattr(i,'default_value',''))) for i in blur.inputs],flush=True)
tree.links.new(rl.outputs['Image'],blur.inputs[0])
mix=tree.nodes.new('ShaderNodeMix');mix.data_type='RGBA'
tree.links.new(mask.outputs['Matte'],mix.inputs[0]);tree.links.new(blur.outputs[0],next(i for i in mix.inputs if i.name=='A' and i.type=='RGBA'));tree.links.new(rl.outputs['Image'],next(i for i in mix.inputs if i.name=='B' and i.type=='RGBA'))
out=tree.nodes.new('NodeGroupOutput');tree.links.new(next(i for i in mix.outputs if i.type=='RGBA'),out.inputs[0]);s.render.filepath=str(P/'selective_background_blur.png');t=time.perf_counter();bpy.ops.render.render(write_still=True)
(P/'selective_blur_test.json').write_text(json.dumps({'seconds':time.perf_counter()-t,'passes':outputs,'approach':'Selective background blur using object-index mask; explanatory objects stay sharp. This is a controlled shallow-depth-of-field look, not an optically exact f/1.4 simulation.'},indent=2))
