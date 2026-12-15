import bpy, math, sys, os
from math import pi,sin,cos
from mathutils import Vector
from pathlib import Path
ARGS=sys.argv[sys.argv.index('--')+1:]
dest=Path(ARGS[0]); keys=ARGS[1:] or ['evidencia','eleccion','proceso','entorno','fuerzas','recursos','vrio','diamante','sintesis']
dest.mkdir(parents=True,exist_ok=True)
pal={'bg':(.022,.055,.073),'base':(.055,.135,.155),'edge':(.126,.25,.235),'gold':(.92,.64,.24),'mint':(.33,.72,.52),'sky':(.26,.55,.72),'ivory':(.89,.83,.66),'copper':(.77,.36,.25),'shade':(.13,.23,.27)}
mats={}
def material(name):
 if name not in mats:
  m=bpy.data.materials.new(name);m.diffuse_color=(*pal[name],1)
  m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Base Color'].default_value=(*pal[name],1)
  p.inputs['Roughness'].default_value=.33
  p.inputs['Metallic'].default_value=.28 if name in ('gold','sky','copper') else .08
  mats[name]=m
 return mats[name]
def apply(name,color,bev=0):
 o=bpy.context.object;o.name=name;o.data.materials.append(material(color))
 if bev:
  b=o.modifiers.new('Fillets','BEVEL');b.width=bev;b.segments=3
  o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def cube(name,location,dimensions,color,bev=.06):
 bpy.ops.mesh.primitive_cube_add(size=1,location=location)
 o=bpy.context.object;o.dimensions=dimensions;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return apply(name,color,bev)
def cyl(name,loc,radius,depth,color,vertices=52):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc)
 return apply(name,color,min(.05,depth/4))
def ball(name,loc,r,color):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=loc)
 o=apply(name,color)
 for p in o.data.polygons:p.use_smooth=True
 return o
def torus(name,loc,r,t,color):
 bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,location=loc,major_radius=r,minor_radius=t)
 return apply(name,color)
def rod(name,a,b,r,color):
 a,b=Vector(a),Vector(b);v=b-a
 o=cyl(name,(a+b)*.5,r,v.length,color,22);o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('Z','Y')
 return o
def arrow(a,b,r,color):
 a,b=Vector(a),Vector(b);d=(b-a).normalized()
 rod('Trayectoria',a,b-d*.23,r,color)
 bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r*3.2,radius2=0,depth=.28,location=b-d*.13)
 o=apply('Punta',color);o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y')
 return o
def key(o,property,frame,value):
 setattr(o,property,value);o.keyframe_insert(data_path=property,frame=frame)
def pulse(o,d=.2,offset=0):
 pos=o.location.copy();sc=o.scale.copy()
 for f in (1,9,17,25,33):
  factor=1+d*sin(2*pi*(f-1)/32+offset)
  key(o,'scale',f,tuple(s*factor for s in sc))
  key(o,'location',f,(pos.x,pos.y,pos.z+.07*sin(2*pi*(f-1)/32+offset)))
def orbit(o,r,z,phase=0,turn=1):
 for f in range(1,34,4):
  a=phase+turn*2*pi*(f-1)/32
  key(o,'location',f,(r*cos(a),r*sin(a),z))
def glide(o,pts):
 for f,p in zip((1,9,17,25,33),pts):key(o,'location',f,p)
def layout(which):
 if which=='evidencia':
  h=[.32,1.32,.61,1.76,.98]
  for i,z in enumerate(h):
   x=(i-2)*.70
   b=cube('Indicador',(x,.0,.17+z/2),(.48,.75,z),'gold' if i==3 else 'mint')
   pulse(b,.092,i*.54)
  for y in [-1.42,1.37]:rod('Regla',(-2.05,y,.17),(2.05,y,.17),.025,'edge')
  orb=ball('Punto de observación',(0,-1.20,1.35),.14,'gold')
  glide(orb,[(-2,-1.20,.54),(0,-1.20,1.5),(2,-1.20,1.90),(0,-1.20,1.50),(-2,-1.20,.54)])
 elif which=='eleccion':
  origin=(0,-1.9,.19); center=(0,-.42,.19)
  rod('Punto de partida',origin,center,.067,'ivory')
  for i,x in enumerate([-1.58,1.58]):
   col='gold' if i else 'shade'
   arrow(center,(x,1.28,.19),.061,col)
   cyl('Alternativa',(x,1.46,.31),.44,.31,col)
  token=ball('Elección',(0,-1.75,.42),.19,'gold')
  glide(token,[(0,-1.75,.42),(0,-.42,.42),(1.58,1.46,.65),(0,-.42,.42),(0,-1.75,.42)])
 elif which=='proceso':
  stations=[(-1.35,-1.03),(1.35,-1.03),(1.35,1.03),(-1.35,1.03)]
  for i,(x,y) in enumerate(stations):
   xx,yy=stations[(i+1)%4]
   s=cyl('Etapa',(x,y,.27),.46,.28,['mint','gold','sky','copper'][i]);pulse(s,.19,i*pi/2)
   arrow((x*.83,y*.83,.18),(xx*.76,yy*.76,.18),.038,'ivory')
  token=ball('Seguimiento',(-1.35,-1.03,.72),.17,'gold')
  glide(token,[(x,y,.63) for x,y in (stations+stations[:1])])
 elif which=='entorno':
  c=ball('Entorno',(0,0,1.14),.81,'sky');pulse(c,.06)
  for j,col in enumerate(['mint','gold','copper','sky','ivory','mint']):
   a=j*pi/3;x,y=1.66*cos(a),1.66*sin(a)
   cyl('Factor',(x,y,.26),.25,.23,col,6)
   s=ball('Señal',(x,y,.58),.12,col)
   pulse(s,.25,a)
  torus('Análisis externo',(0,0,.19),1.66,.025,'edge')
  orbit(ball('Prioridad',(0,0,.90),.12,'gold'),1.66,.90)
 elif which=='fuerzas':
  c=cyl('Sector',(0,0,.59),.62,.92,'mint',6);pulse(c,.07)
  for j,col in enumerate(['mint','gold','copper','sky','ivory']):
   a=j*2*pi/5+pi/2; x,y=2*cos(a),2*sin(a)
   arrow((x,y,.21),(.82*cos(a),.82*sin(a),.21),.040,col)
   s=ball('Presión',(x,y,.42),.17,col)
   glide(s,[(x,y,.42),(.74*x,.74*y,.53),(.49*x,.49*y,.59),(.74*x,.74*y,.53),(x,y,.42)])
 elif which=='recursos':
  for i,(x,y,h,col) in enumerate([(-1.48,-.61,.55,'gold'),(-.15,-.61,.88,'mint'),(1.25,-.61,1.14,'sky'),(.40,.71,.52,'copper')]):
   o=cube('Recurso',(x,y,.17+h/2),(.73,.78,h),col)
   glide(o,[(x,y,.17+h/2),(.73*x,.73*y,.53+h/2),(x*.63,y*.21,.73+h/2),(.73*x,.73*y,.53+h/2),(x,y,.17+h/2)])
  cube('Plataforma de capacidades',(0,.12,.19),(3.02,2.25,.22),'edge')
  torus('Capacidad',(0,0,1.60),1.18,.032,'ivory')
 elif which=='vrio':
  for i,(x,y,col) in enumerate([(-.76,-.78,'mint'),(.76,-.78,'gold'),(.76,.78,'sky'),(-.76,.78,'copper')]):
   tile=cube('Criterio',(x,y,.30),(1.03,1.03,.33),col)
   pulse(tile,.14,i*pi/2)
   s=ball('Comprobación',(x,y,.62),.13,col);pulse(s,.27,i*pi/2)
  orbit(ball('Evaluación',(0,0,.87),.12,'ivory'),1.1,.87,pi/4)
  torus('Prueba conjunta',(0,0,.17),1.37,.029,'edge')
 elif which=='diamante':
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.97,location=(0,0,1.48))
  d=apply('Diamante territorial','sky')
  for f in (1,9,17,25,33):key(d,'rotation_euler',f,(.27,.34,2*pi*(f-1)/32))
  stations=[(-1.50,0),(0,-1.49),(1.50,0),(0,1.49)]
  for i,(x,y) in enumerate(stations):
   col=['mint','gold','sky','copper'][i]
   rod('Vínculo territorial',(x,y,.22),(0,0,.29),.035,col)
   pulse(cyl('Condición',(x,y,.28),.35,.24,col,6),.19,i*pi/2)
 elif which=='sintesis':
  for i,col in enumerate(['sky','mint','gold']):
   x=(i-1)*1.13
   panel=cube('Ficha de análisis',(x,.35,.90),(.96,.20,1.43),col)
   glide(panel,[(x,.35,.90),(x*.85,.35,1.03+i*.16),(x*.67,.35,1.12+i*.14),(x*.85,.35,1.03+i*.16),(x,.35,.90)])
   for line in range(3):
    rod('Dato',(x-.29,.22,.55+line*.23),(x+.28,.22,.55+line*.23),.018,'base')
  orb=ball('Hallazgo',(0,-.64,.68),.16,'gold');pulse(orb,.25)
def light(name,type,location,color,energy,size):
 bpy.ops.object.light_add(type=type,location=location)
 l=bpy.context.object;l.name=name;l.data.energy=energy;l.data.color=color
 if type=='AREA':l.data.shape='DISK';l.data.size=size
 l.rotation_euler=(Vector((0,0,0))-l.location).to_track_quat('-Z','Y').to_euler()
def scene(which):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene
 s.render.engine=os.environ.get('UAM_BLENDER_ENGINE','BLENDER_WORKBENCH')
 s.render.resolution_x=624;s.render.resolution_y=390;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.render.fps=12;s.frame_start=1;s.frame_end=32;s.render.threads_mode='FIXED';s.render.threads=2
 s.view_settings.view_transform='Standard'
 sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.35;sh.curvature_valley_factor=1.02;sh.show_specular_highlight=True;sh.background_type='WORLD';s.display.render_aa='8'
 if s.render.engine=='CYCLES':
  s.cycles.samples=7;s.cycles.use_denoising=True
  s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.13,.19,.24,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.44
  light('Key','AREA',(2,-4,7),(1,.81,.55),720,5)
  light('Fill','AREA',(-3,4,5),(.46,.73,1),850,5)
 cube('Fondo',(0,0,-.27),(200,200,.12),'bg')
 cyl('Podio',(0,0,-.11),2.65,.23,'base')
 torus('Borde del podio',(0,0,.027),2.57,.025,'edge')
 for j in range(24):
  a=j*2*pi/24;rod('Graduación',(2.41*cos(a),2.41*sin(a),.022),(2.48*cos(a),2.48*sin(a),.022),.015,'edge')
 layout(which)
 bpy.ops.object.camera_add()
 cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=7.7
 for f in range(1,34,4):
  a=.08*sin((f-1)*2*pi/32)
  vec=Vector((5.10*cos(a)+7.2*sin(a),-7.20*cos(a)+5.1*sin(a),5.40))
  key(cam,'location',f,vec)
  key(cam,'rotation_euler',f,(Vector((0,0,.40))-vec).to_track_quat('-Z','Y').to_euler())
 s.frame_set(1)
 return s
for which in keys:
 s=scene(which); folder=dest/which;folder.mkdir(exist_ok=True);s.render.filepath=str(folder/'frame-')
 if os.environ.get('UAM_TEST')=='1':bpy.ops.render.render(write_still=True)
 else:bpy.ops.render.render(animation=True)
