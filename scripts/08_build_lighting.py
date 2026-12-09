"""New reusable area-light rigs. Independent per-light power and color controls."""
import bpy,math
from mathutils import Vector

def kelvin_rgb(k):
 t=max(1000,min(12000,float(k)))/100
 r=1 if t<=66 else min(1,max(0,329.698727446*(t-60)**-.1332047592/255))
 g=min(1,max(0,(99.4708025861*math.log(t)-161.1195681661)/255)) if t<=66 else min(1,max(0,288.1221695283*(t-60)**-.0755148492/255))
 b=1 if t>=66 else 0 if t<=19 else min(1,max(0,(138.5177312231*math.log(t-10)-305.0447927307)/255))
 return (r,g,b)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def build_lighting(root,ctrl,cols,w,h):
 configs={};layouts={
 'Everyday':[('LIGHT_KeyWarm',(-2.2,-1.1,4.5),1250,4500,2.8),('LIGHT_FillCool',(2.3,-.4,3.0),430,6700,3.0),('LIGHT_RimSoft',(.7,3.0,3.1),650,5000,2.5),('LIGHT_EnvironmentFill',(0,0,6),230,5600,4.0)],
 'Product':[('LIGHT_ProductSoftbox',(-2.2,-1.0,4),1150,5500,2.8),('LIGHT_ProductFill',(2.5,-1,3),550,6500,3.0),('LIGHT_ProductStripLeft',(-2.2,1.2,2),700,6000,.28),('LIGHT_ProductStripRight',(2.2,2.1,2.3),850,6200,.30)],
 'Technical':[('LIGHT_TechnicalKey',(-2,-1,3.3),650,5800,2.0),('LIGHT_TechnicalFill',(2,-.4,2.5),300,6800,2.7),('LIGHT_TechnicalRim',(.5,2.5,2.8),650,7200,1.5)],
 'Macro':[('LIGHT_MacroKey',(-1.3,-.5,2.2),380,5600,1.0),('LIGHT_MacroFill',(1.2,-.6,1.7),140,6500,1.2),('LIGHT_MacroRim',(.4,1.3,1.3),250,6500,.25)]}
 for mode,lights in layouts.items():
  col=cols['LIGHT_'+mode];rig=bpy.data.objects.new('LIGHT_Rig_'+mode,None);col.objects.link(rig);rig.parent=root;names=[]
  for name,pos,power,temp,size in lights:
   d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=rig;o.location=Vector(pos)*w;aim(o,(0,0,0));d.shape='RECTANGLE';d.size=size*w;d.size_y=(h*1.25 if 'Strip' in name or 'Rim' in name else size*w);o['power']=power*(w/1.854483)**2;o['temperature']=temp;o['base_color']=list(kelvin_rgb(temp));d.energy=o['power'];d.color=kelvin_rgb(temp)
   driver=d.driver_add('energy').driver;v=driver.variables.new();v.name='p';v.targets[0].id=o;v.targets[0].data_path='["power"]';v=driver.variables.new();v.name='i';v.targets[0].id=ctrl;v.targets[0].data_path='["lighting_intensity"]';driver.expression='max(0,p*i)';names.append(o.name)
  configs[mode]={'root':rig.name,'lights':names}
 return configs
if __name__=='__main__':print('Use build_lighting(root, control, collections, measured_width, measured_height)')
