import bpy,math,os,sys,subprocess
from mathutils import Vector
B=bpy; M=math; O=os.path.dirname(os.path.abspath(__file__))
steel=(.23,.33,.43); black=(.032,.055,.088); base=(.074,.116,.173); porcelain=(.72,.78,.78); teal=(.12,.75,.67); amber=(.92,.58,.25); violet=(.48,.38,.75)
def done(c,b):
 o=B.context.object;o.color=(*c,1)
 if b:
  m=o.modifiers.new('Machined edge','BEVEL');m.width=b;m.segments=2;o.modifiers.new('Corner normals','WEIGHTED_NORMAL')
 return o
def cube(p,s,c,b=.04):
 B.ops.mesh.primitive_cube_add(size=1,location=p);o=B.context.object;o.dimensions=s;B.ops.object.transform_apply(location=False,rotation=False,scale=True);return done(c,b)
def cyl(p,r,h,c,n=32):
 B.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=p);return done(c,.008)
def ring(p,r,w,c):
 B.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,location=p,major_radius=r,minor_radius=w);return done(c,0)
def rod(a,b,r,c):
 A=Vector(a);D=Vector(b)-A;o=cyl(A+D/2,r,D.length,c,12);o.rotation_euler=D.to_track_quat('Z','Y').to_euler();return o
def group(p=(0,0,0)):
 o=B.data.objects.new('Assembly',None);B.context.collection.objects.link(o);o.location=p;return o
def parent(o,g):
 B.context.view_layer.update();o.parent=g;o.matrix_parent_inverse=g.matrix_world.inverted();return o
def screws(xs,ys,z):
 for x in xs:
  for y in ys:
   cyl((x,y,z),.061,.025,steel,6);cube((x,y,z+.015),(.075,.009,.006),black,.002)
def k(o,prop,f):
 o.keyframe_insert(data_path=prop,frame=f)
def swing(o,axis,a,b):
 for f,v in [(1,a),(9,b),(16,b),(25,a)]:
  o.rotation_euler[axis]=v;k(o,'rotation_euler',f)
def pan(o,axis,a,b):
 for f,v in [(1,a),(9,b),(16,b),(25,a)]:
  o.location[axis]=v;k(o,'location',f)
def glass(p,r,c):
 o=cyl(p,r,.055,c,64);return o
def gear(p,r,n,c,phase=0):
 x,y,z=p;g=group(p);n4=n*4;vs=[];fs=[]
 for h in [-.13,.13]:
  for i in range(n4):
   a=i*M.tau/n4;rr=r*(1 if i%4 in (1,2) else .88);vs.append((rr*M.cos(a),rr*M.sin(a),h))
 fs=[tuple(reversed(range(n4))),tuple(range(n4,2*n4))]+[(i,(i+1)%n4,(i+1)%n4+n4,i+n4) for i in range(n4)]
 me=B.data.meshes.new('Cut tooth profile');me.from_pydata(vs,[],fs);o=B.data.objects.new('CNC cut gear',me);B.context.collection.objects.link(o);o.parent=g;B.context.view_layer.objects.active=o;done(c,.014)
 for rr,cl in [(r*.74,black),(r*.53,steel),(r*.24,porcelain)]:
  parent(ring((x,y,z+.14),rr,.024,cl),g)
 for i in range(6):
  a=M.tau*i/6;parent(cyl((x+r*.61*M.cos(a),y+r*.61*M.sin(a),z+.14),r*.075,.024,black,18),g)
 parent(cyl((x,y,z+.17),r*.18,.18,steel,12),g);g.rotation_euler.z=phase;return g
def pedestal(w,d):
 cube((0,0,.10),(w,d,.33),black,.14);cube((0,0,.31),(w-.07,d-.07,.12),base,.075)
 screws([-w/2+.2,w/2-.2],[-d/2+.2,d/2-.2],.385)
 for i in range(9):cube((-.50+i*.125,-d/2-.002,.15),(.045,.012,.036),steel,.005)
def make(t):
 if t=='modelos':
  pedestal(5.3,3.5)
  for y in [-.68,.83]:
   for x in [-1.84,1.84]:rod((x,y,.42),(x,y,.83),.075,steel)
   rod((-1.9,y,.85),(1.9,y,.85),.087,steel)
  for i in range(7):
   a=i*M.tau/7;cyl((.58*M.cos(a),.58*M.sin(a),.47),.11,.1,amber,12)
  cyl((0,0,.48),.58,.12,black);cyl((0,0,.65),.40,.23,porcelain,6)
  for y,z,col,sign in [(-.68,1.45,teal,1),(.83,1.75,violet,-1)]:
   g=group((0,y,z))
   for r,w,c in [(.76,.11,black),(.685,.035,col),(.812,.024,steel)]:
    o=ring((0,y,z),r,w,c);o.rotation_euler.x=M.pi/2;parent(o,g)
   for i in range(10):
    a=i*M.tau/10;o=cyl((.78*M.cos(a),y-.081,z+.78*M.sin(a)),.032,.025,porcelain,8);o.rotation_euler.x=M.pi/2;parent(o,g)
   parent(cube((0,y,.91),(.54,.18,.19),col),g)
   pan(g,0,sign*.85,-sign*.64)
 elif t=='eleccion':
  pedestal(5.5,3.8)
  common=[(-2,0),(-.25,0)]
  paths=[common+[ (.4,s*.17),(1.05,s*.53),(2,s*1.02)] for s in [-1,1]]
  for p in paths:
   for a,b in zip(p,p[1:]):
    for y in [-.11,.11]:rod((a[0],a[1]+y,.57),(b[0],b[1]+y,.57),.031,porcelain)
    for j in range(5):
     q=j/5;x=a[0]+q*(b[0]-a[0]);y=a[1]+q*(b[1]-a[1]);cube((x,y,.48),(.065,.41,.11),black,.012)
  g=group((-.27,0,.58));parent(rod((-.28,0,.62),(1.16,.0,.62),.051,teal),g)
  parent(cube((.56,0,.75),(.52,.28,.18),black),g);parent(cube((.56,0,.85),(.29,.12,.023),teal),g)
  swing(g,2,-.30,.30)
  for i,s in enumerate([-1,1]):
   cube((2.17,s*1.02,.52),(.42,.46,.25),steel);o=cyl((2.17,s*1.02,.67),.106,.06,[amber,teal][i]);pan(o,2,.65+i*.07,.72-i*.07)
 elif t=='clinica':
  pedestal(5.4,3.9)
  for i in range(6):
   for j in range(4):cube((-1.95+i*.78,-1.45+j*.29,.376),(.75,.27,.025),steel,.004)
  cube((0,.50,1.2),(3.94,1.64,1.64),porcelain,.045);cube((0,.47,2.06),(4.18,1.92,.19),black,.045)
  cube((-1.12,.73,2.28),(1.64,.79,.37),base);cube((-1.12,.71,2.48),(1.77,.88,.075),steel)
  for x in [-1.31,1.26]:
   cube((x,-.342,1.27),(1.0,.05,.78),black,.015)
   for i in range(3):
    for j in range(2):cube((x+(i-1)*.311,-.374,1.27+(j-.5)*.33),(.278,.038,.29),steel if i%2 else teal,.011)
  cube((0,-.364,.87),(.77,.07,1.02),black)
  g=group((-.33,-.42,.42));parent(cube((0,-.423,.88),(.63,.072,.90),steel,.021),g);parent(cube((0,-.469,1.02),(.47,.025,.5),teal,.012),g);parent(cyl((.26,-.485,.81),.035,.045,amber),g)
  swing(g,2,0,-.92)
  cube((0,-.57,1.65),(1.28,.60,.11),black);cube((0,-.87,1.65),(.54,.019,.041),teal,.005)
  for x in [-2.07,2.07]:
   cube((x,.67,.58),(.34,.55,.37),black);cyl((x,.67,.91),.14,.59,teal,9)
 elif t=='ejecucion':
  pedestal(5.9,3.9)
  train=[(-1.62,.13,.82,28,porcelain),(-.24,.13,.69,24,teal),(.91,.13,.56,20,amber),(1.75,.69,.54,20,steel)]
  for i,(x,y,r,n,col) in enumerate(train):
   cube((x,y,.48),(.62,.62,.24),black,.11);cyl((x,y,.71),.22,.4,steel)
   phase=(i%2)*M.pi/n;g=gear((x,y,1.0),r,n,col,phase)
   g.rotation_euler.z=phase;k(g,'rotation_euler',1);g.rotation_euler.z=phase+M.tau*8/n*(-1)**i;k(g,'rotation_euler',25)
   if g.animation_data and g.animation_data.action:
    for fc in g.animation_data.action.fcurves:
     for p in fc.keyframe_points:p.interpolation='LINEAR'
  for y in [-1.18,1.22]:
   rod((-2.3,y,.45),(2.33,y,.45),.054,steel)
   for x in [-2.26,-1.12,0,1.12,2.26]:cyl((x,y,.55),.12,.11,steel,6)
 elif t=='mapa':
  pedestal(5.6,4.0)
  for i in range(17):cube((-2+i*.25,-1.55,.376),(.009,.50,.008),steel,.002)
  for i in range(12):cube((1.98,-1.28+i*.231,.377),(.65,.009,.008),steel,.002)
  hub=(-1.74,0,1.08);cyl((-1.74,0,.64),.25,.55,black);cyl(hub,.31,.17,porcelain);ring((hub[0],0,1.18),.25,.018,teal)
  for i,(y,col) in enumerate([(-1.10,amber),(0,teal),(1.10,violet)]):
   g=group(hub);p=(-.57,y,.93);parent(rod(hub,p,.056,steel),g);parent(cyl(p,.19,.18,col),g)
   for dy in [-.27,.27]:
    q=(.53,y+dy,1.09);r=(1.56,y+dy,.85);parent(rod(p,q,.042,steel),g);parent(ring(q,.115,.026,col),g);parent(rod(q,r,.033,steel),g)
    parent(cube(r,(.36,.23,.13),black),g);parent(cube((r[0],r[1],r[2]+.077),(.21,.075,.036),col),g)
   swing(g,2,-.070 if i!=1 else 0,.10 if i!=1 else -.035)
def generate(t):
 B.ops.object.select_all(action='SELECT');B.ops.object.delete(use_global=False)
 cube((0,0,-.115),(200,200,.1),(.048,.071,.118),0);make(t)
 loc={'modelos': (5,-9,6.3),'eleccion':(3,-7,10),'clinica':(5,-10,5.4),'ejecucion':(4,-7,9),'mapa':(2.8,-6.8,9)}[t]
 B.ops.object.camera_add(location=loc);cam=B.context.object;cam.rotation_euler=(Vector((0,0,.8))-cam.location).to_track_quat('-Z','Y').to_euler()
 s=B.context.scene;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=8.15 if t in ('clinica','eleccion') else 7.5;s.render.engine='BLENDER_WORKBENCH'
 sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.65;sh.color_type='OBJECT';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=.9;sh.show_specular_highlight=True;sh.show_object_outline=False
 s.display.render_aa='8';s.render.resolution_x=768;s.render.resolution_y=432;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.frame_start=1;s.frame_end=24
 frames=os.path.join(O,t+'-frames');os.makedirs(frames,exist_ok=True)
 s.render.filepath=frames+'/';B.ops.render.render(animation=True)
 src=frames+'/%04d.png'
 subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-framerate','8','-i',src,'-vf','fps=24','-c:v','libx264','-threads','2','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',O+'/'+t+'.mp4'],check=True)
 subprocess.run(['ffmpeg','-v','error','-y','-i',frames+'/0010.png','-update','1','-frames:v','1','-q:v','2',O+'/'+t+'.jpg'],check=True)
if __name__=='__main__':
 for t in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['modelos','eleccion','clinica','ejecucion','mapa']:generate(t)
