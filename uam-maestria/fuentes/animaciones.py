'''Animaciones docentes originales. Ejecutar en Blender 4.3:
blender -b --python animaciones.py -- 2 /ruta/de/salida
Cada modo produce una secuencia PNG. Video: ffmpeg -framerate 12 -i %04d.png
  -c:v libx264 -crf 23 -pix_fmt yuv420p escena.mp4
'''
import bpy,sys,math,os
from mathutils import Vector
from math import sin,cos,pi
num=int(sys.argv[sys.argv.index('--')+1]); dest=sys.argv[sys.argv.index('--')+2]
os.makedirs(dest,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=False
s.render.threads_mode='FIXED'; s.render.threads=3
s.render.resolution_x=352; s.render.resolution_y=264; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.fps=12
s.frame_start=1; s.frame_end=36; s.render.filepath=dest+'/'
s.world.color=(.22,.29,.27)
s.view_settings.view_transform='AgX'
def material(n,color,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.28;return m
navy=material('Petróleo',(.014,.08,.082),.35); jade=material('Jade',(.076,.43,.33),.35)
gold=material('Latón',(.83,.47,.13),.57); sage=material('Salvia',(.35,.67,.52),.28)
dark=material('Fondo',(.013,.033,.038)); warm=material('Hoja',(.66,.63,.46),.18)
def finish(o,m,b=.08):
 o.data.materials.append(m)
 if b:
  mod=o.modifiers.new('Canto suave','BEVEL');mod.width=b;mod.segments=3
  o.modifiers.new('Normales','WEIGHTED_NORMAL')
 return o
def box(loc,dim,m,b=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object
 o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return finish(o,m,b)
def cyl(loc,r,depth,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth,location=loc)
 return finish(bpy.context.object,m,.035)
def torus(loc,r,m):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.032,location=loc,major_segments=48,minor_segments=8)
 return finish(bpy.context.object,m,0)
def ball(loc,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=24,ring_count=12)
 obj=finish(bpy.context.object,m,0)
 for p in obj.data.polygons:p.use_smooth=True
 return obj
def line(a,b,r,m):
 d=Vector(b)-Vector(a)
 o=cyl((Vector(a)+Vector(b))/2,r,d.length,m);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def animate(o,prop,fun):
 for f in range(1,38,3):
  setattr(o,prop,fun((f-1)*2*pi/36));o.keyframe_insert(data_path=prop,frame=f)
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
box((0,0,-.58),(200,200,.36),dark)
cyl((0,0,-.22),2.5,.33,navy);torus((0,0,-.042),2.32,gold)
if num==2:
 # Cruce de dos alternativas; la esfera dorada elige el camino que sube.
 paths=[[(-1.75,-1.05,.18),(-.75,-.38,.2),(.18,.48,.36),(1.25,1.1,.63)],
        [(-.75,-.38,.2),(.22,-.8,.22),(1.47,-.83,.29)]]
 for p in paths:
  for i,q in enumerate(p):
   cyl((q[0],q[1],q[2]/2),.25,q[2],jade if p==paths[0] else navy)
   if i:line(p[i-1],q,.05,gold if p==paths[0] else sage)
 o=ball(paths[0][0],.145,gold)
 def route(t):
  n=(1-cos(t))/2*2.999; i=int(n); a=Vector(paths[0][i]); b=Vector(paths[0][i+1]); v=a.lerp(b,n-i); return (v.x,v.y,v.z+.22)
 animate(o,'location',route)
elif num==3:
 # Tres hitos enlazados. El pulso solo pasa al siguiente cuando se abre.
 pts=[(-1.38,-.4,.24),(0,.0,.56),(1.38,.39,.91)]
 for i,(x,y,z) in enumerate(pts):
  box((x,y,z/2),(1,.91,z),[navy,jade,jade][i]);torus((x,y,z+.08),.29,gold)
  if i:line(pts[i-1],pts[i],.049,sage)
  o=ball((x,y,z+.23),.12,gold)
  animate(o,'location',lambda t,x=x,y=y,z=z,i=i:(x,y,z+.21+.17*(1+sin(t-i*1.63))))
else:
 # Cuatro perspectivas y una relación a comprobar, no una promesa causal.
 for i in range(4):
  a=pi/4+i*pi/2;x,y=1.04*cos(a),1.04*sin(a)
  cyl((x,y,.19),.46,.38,navy)
  z=[.63,.86,1.06,.75][i];o=box((x,y,.39+z/2),(.22,.22,z),[sage,jade,gold,warm][i])
  animate(o,'scale',lambda t,i=i:(1,1,1+.15*sin(t-i*1.33)))
 torus((0,0,.16),1.85,gold)
 marker=ball((1.85,0,.17),.105,gold)
 animate(marker,'location',lambda t:(1.85*cos(t),1.85*sin(t),.169))
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(5.6,-7.2,5.9));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=5.6;aim(cam,(0,0,.12));s.camera=cam
for pos,power,size,color in [((-2,-3,7),500,5,(1,.84,.64)),((3,4,5),650,4,(.52,.89,1)),((-2,3,2),170,4,(.65,1,.72))]:
 bpy.ops.object.light_add(type='AREA',location=pos)
 o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,.1))
bpy.ops.render.render(animation=True)
