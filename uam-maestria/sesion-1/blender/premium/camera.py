import bpy, math, sys
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'camera'
base=Path(args[1] if len(args)>1 else Path(__file__).resolve().parent / 'renders')
out=base/(mode+'_frames');out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
def mat(n,c,m=0,r=.32):
 a=bpy.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
 return a
def texture(m,scale,strength,distance):
 nt=m.node_tree; n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2.1
 b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=distance
 nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])
black=mat('Graphite brushed body',(.047,.056,.075),.77,.31)
grip=mat('Coal ridged elastomer',(.014,.019,.028),.05,.68)
silver=mat('Satin nickel',(.38,.46,.57),.84,.27)
dark=mat('Dark machined aluminum',(.06,.10,.16),.82,.27)
blue=mat('Indigo optical coating',(.025,.13,.23),.58,.15)
iris=mat('Deep violet front element',(.027,.015,.094),.65,.13)
gold=mat('Amber contact metal',(.75,.29,.07),.72,.25)
floor=mat('Indigo stage',(.036,.047,.10),.27,.42)
texture(black,186,.18,.009);texture(grip,94,.27,.015);texture(silver,272,.16,.006)
g=iris.node_tree; layer=g.nodes.new('ShaderNodeLayerWeight'); ramp=g.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.20;ramp.color_ramp.elements[0].color=(.014,.052,.073,1)
ramp.color_ramp.elements[1].position=.83;ramp.color_ramp.elements[1].color=(.157,.014,.269,1)
g.links.new(layer.outputs['Facing'],ramp.inputs[0]);g.links.new(ramp.outputs['Color'],g.nodes.get('Principled BSDF').inputs['Base Color'])
g.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.46
def finish(o,n,m,b):
 o.name=n;o.data.materials.append(m)
 if b:
  mod=o.modifiers.new('Soft machined corners','BEVEL');mod.width=b;mod.segments=5
  mod=o.modifiers.new('True highlight normals','WEIGHTED_NORMAL')
 return o
def box(n,loc,dim,m,b=.04):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,n,m,b)
def barrel(n,loc,r,d,m,front=True,b=.018):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=loc,rotation=(pi/2,0,0) if front else (0,0,0))
 o=finish(bpy.context.object,n,m,b)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
box('Camera chassis',(0,0,1.17),(3.1,1.05,1.49),black,.135)
box('Nickel top cover',(0,.01,1.87),(3.0,.99,.18),silver,.065)
box('Lower nickel rail',(0,.01,.49),(2.97,1,.11),silver,.045)
box('Front grip',(1.06,-.54,1.15),(.77,.19,1.13),grip,.075)
for i in range(13):box('Grip tread',(1.06,-.652,.66+i*.079),(.65,.069,.033),black,.012)
box('Viewfinder housing',(-1.05,-.543,1.67),(.57,.165,.29),silver,.042)
box('Viewfinder masking',(-1.05,-.644,1.67),(.44,.064,.2),dark,.036)
box('Viewfinder coated glass',(-1.05,-.681,1.67),(.35,.025,.127),blue,.022)
for x,r in [(-.93,.19),(.88,.23),(1.23,.1)]:
 barrel('Machined top dial',(x,.03,2.015),r,.13,dark,False)
 barrel('Dial polished crown',(x,.03,2.09),r*.82,.026,silver,False,.005)
for x in (-1.38,.73):
 for z in (.68,1.66):barrel('Flush fastener',(x,-.544,z),.042,.028,silver)
cx=-.28
for n,y,r,d,m in [('Lens mount',-.59,.725,.22,silver),('Outer barrel',-.78,.68,.31,dark),('Focus grip',-.99,.643,.28,grip),('Polished separator',-1.14,.636,.065,silver),('Extension',-1.24,.58,.21,black),('Face rim',-1.36,.574,.08,silver),('Face ring',-1.412,.534,.06,dark),('Blue optic seat',-1.45,.44,.035,blue)]:
 barrel(n,(cx,y,1.11),r,d,m)
for i in range(88):
 a=2*pi*i/88;o=box('Focus rib',(cx+.646*cos(a),-.986,1.11+.646*sin(a)),(.064,.218,.019),black,.008);o.rotation_euler.y=-a
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=20,location=(cx,-1.463,1.11))
o=bpy.context.object;o.scale=(.409,.087,.409);o.data.materials.append(iris)
for p in o.data.polygons:p.use_smooth=True
for radius,y,mt in [(.484,-1.455,black),(.415,-1.48,blue)]:
 bpy.ops.mesh.primitive_torus_add(major_radius=radius,minor_radius=.009,major_segments=64,minor_segments=8,location=(cx,y,1.11),rotation=(pi/2,0,0))
 bpy.context.object.data.materials.append(mt)
# Engraved indexing, recessed shell and satin concentric detail.
for j in range(38):
 a=pi*.03+j*pi*.94/37; o=box('Machined index line',(cx+.503*cos(a),-1.464,1.11+.503*sin(a)),(.039 if j%5==0 else .023,.008,.009),silver,.002);o.rotation_euler.y=-a
for x in (-1.38,.73):
 for z in (.68,1.66):
  u=box('Slotted screw recess',(x,-.565,z),(.042,.006,.008),grip,.001);u.rotation_euler.y=.71
for x in (-1.35,1.35):
 box('Dark inset shoulder',(x,.2,1.83),(.13,.45,.028),dark,.01)
for j in range(18):
 box('Metal contact under hotshoe',(j*.026-.22,.14,1.985),(.011,.21,.022),silver,.003)
box('Recessed hotshoe center',(0,.14,1.99),(.48,.16,.03),dark,.013)
for x in (-.248,.248):box('Hotshoe precision side rail',(x,.14,2.023),(.065,.29,.076),silver,.017)
box('Inset vertical fascia line',(1.517,-.472,1.16),(.036,.21,.98),dark,.014)
for j in range(11):
 box('Lateral ventilation scallop',(1.533,-.414,.74+j*.064),(.009,.12,.013),grip,.004)
def group(n):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);return o
cass=group('Film cassette');sensor=group('Sensor module')
optics=group('Exploded optical assembly')
for o in list(s.objects):
 if o.name.startswith(('Outer barrel','Focus','Polished separator','Extension','Face','Blue optic','Sphere','Torus','Machined index')):o.parent=optics
for o in [
 barrel('Film core',(0,0,.35),.283,.58,black,False),
 barrel('Film top',(0,0,.664),.29,.072,silver,False),
 barrel('Film base',(0,0,.068),.29,.069,silver,False),
 barrel('Film spindle',(0,0,.722),.106,.08,dark,False),
 box('Film leader',(.31,-.102,.35),(.37,.028,.32),gold,.016)]:
 o.parent=cass
for o in [
 box('Sensor nickel package',(0,0,.39),(.64,.19,.68),silver,.047),
 box('Sensor copper perimeter',(0,-.108,.39),(.52,.06,.55),gold,.027),
 box('Sensor die',(0,-.155,.39),(.431,.06,.43),blue,.019)]:
 o.parent=sensor
for i in range(8):
 box('Sensor gold pads',(-.22+.064*i,-.15,.147),(.04,.031,.05),gold,.007).parent=sensor
box('Seamless studio',(0,0,-.12),(200,200,.22),floor,.02)
box('Rounded product podium',(0,-.22,.27),(4.85,3.36,.42),dark,.21)
box('Pedestal seam',(0,-.22,.112),(4.82,3.32,.046),blue,.021)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,l,p,w,color,size,sy=None):
 d=bpy.data.lights.new(n,'AREA');d.energy=w;d.color=color;d.shape='RECTANGLE';d.size=size;d.size_y=sy or size
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;aim(o,p);return o
light('Neutral broad top',(-2,-3,6),(0,0,.9),740,(.82,.89,1),5.5,3)
light('Lavender back edge',(1,4,4),(0,0,1),430,(.43,.33,1),5,2)
light('Cyan left strip',(-4,0,2),(0,0,1),190,(.21,.67,1),1.3,4)
light('Amber right rim',(4,-.6,3),(0,0,1),245,(1,.58,.31),1.3,3.3)
gl=light('Optical sweep',(-2,-4,2),(cx,-1.2,1.1),80,(.59,.86,1),2,.24)
w=bpy.data.worlds.new('Ink blue ambient');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.037,.051,.14,1);w.node_tree.nodes['Background'].inputs[1].default_value=.34
d=bpy.data.cameras.new('Studio cine');cam=bpy.data.objects.new('Studio cine',d);s.collection.objects.link(cam);s.camera=cam;d.lens=52
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.sample_clamp_indirect=2.2;s.cycles.use_denoising=False;s.cycles.max_bounces=3
s.view_settings.view_transform='AgX';s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
s.render.fps=8
N=24
if len(args)>2 and args[2]=='still': N=1
for i in range(N):
 t=i*2*pi/24; q=(1-cos(t))/2
 if mode=='camera':
  cam.location=(2.55+.62*sin(t),-6.95+.14*cos(t),2.80+.27*q);target=(0,0,1.05);cass.location=(1.81,-.75,.49);sensor.location=(0,0,-2)
 elif mode=='prototipo':
  cam.location=(-3.96+.44*q,-7.55+.31*q,3.38+.18*sin(t));target=(-.02,-.09,1.07);optics.location=(0,-.78*q,.07*q);cass.location=(1.43+.49*q,-.49-.22*q,.49+.24*q);cass.rotation_euler.z=.29+.48*q;sensor.location=(0,0,-2)
 else:
  cam.location=(1.18+.31*sin(t),-7.1,2.76+.27*q);target=(0,-.15,1.03);cass.location=(1.64,-.89,.49-.97*q);sensor.location=(1.64,-.9,-.29+1.09*q);sensor.rotation_euler.z=-.28+.77*q
 aim(cam,target);gl.location=(-2+3*q,-4,2.42);aim(gl,(cx,-1.22,1.1))
 s.frame_set(i+1);s.render.filepath=str(out/('%04d.jpg'%(i+1)));bpy.ops.render.render(write_still=True)

