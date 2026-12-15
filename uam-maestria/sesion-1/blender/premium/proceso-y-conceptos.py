import bpy, sys, math, os, subprocess, shutil
from mathutils import Vector
from math import sin,cos,pi
O=os.path.dirname(os.path.abspath(__file__))
N=(.072,.105,.158); B=(.11,.15,.21); T=(.29,.62,.60); G=(.73,.53,.31); V=(.48,.43,.66); W=(.75,.73,.66); S=(.32,.40,.46); C=(.32,.17,.11)
def col(o,c):o.color=(*c,1);return o
def box(p,d,c,e=.035,r=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=r
 if e:
  m=o.modifiers.new('Machined edges','BEVEL');m.width=e;m.segments=3;m=o.modifiers.new('Weighted facets','WEIGHTED_NORMAL')
 return col(o,c)
def cyl(p,r,h,c,r2=None):
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=r if r2 is None else r2,depth=h,location=p);o=bpy.context.object
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return col(o,c)
def sphere(p,d,c):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=p);o=bpy.context.object;o.scale=d
 for f in o.data.polygons:f.use_smooth=True
 return col(o,c)
def line(pts,r,c,cyc=False):
 cu=bpy.data.curves.new('Precision profile','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for a,b in zip(sp.points,pts):a.co=(*b,1)
 sp.use_cyclic_u=cyc;o=bpy.data.objects.new('Profile',cu);bpy.context.collection.objects.link(o);return col(o,c)
def ring(p,r,t,c,axis='z'):
 x,y,z=p;return line([(x+r*cos(i*pi/32),y+(r*sin(i*pi/32) if axis=='z' else 0),z+(r*sin(i*pi/32) if axis=='y' else 0)) for i in range(64)],t,c,True)
def shell(p,profile,c):
 x,y,z=p; n=64; vs=[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z+h) for h,r in profile for i in range(n)]
 fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
 m=bpy.data.meshes.new('Turned section');m.from_pydata(vs,[],fs);o=bpy.data.objects.new('Turned section',m);bpy.context.collection.objects.link(o)
 for f in m.polygons:f.use_smooth=True
 return col(o,c)
def pin(x,y,z): 
 cyl((x,y,z),.067,.045,S);box((x,y,z+.027),(.071,.011,.006),N,.002,.4)
def base():
 box((0,0,-.12),(4.7,2.73,.21),N,.09);box((0,0,.014),(4.58,2.61,.083),B,.08)
 for x in [-2.1,2.1]:
  for y in [-1.16,1.16]:pin(x,y,.067)
 for i in range(29):
  x=(i-14)*.12;box((x,-1.245,.058),(.009,.067 if i%5==0 else .033,.005),S,.001)
def draw(n):
 if n=='pistas':
  for j,c in enumerate((T,G,V)):
   x=(j-1)*1.32;y=.23*(1-abs(j-1))
   box((x,y,.19),(1.06,.8,.26),N);box((x,y,.33),(.88,.63,.026),S,.013)
   for q in (-.40,.40):pin(x+q,y-.28,.36)
   for k in range(4):
    r=.47-k*.031; ring((x,y-.1+k*.087,1.04),r,.023 if k<2 else .013,c if k>1 else S,'y')
   lens=sphere((x,y+.12,1.04),(.31,.066,.31),c);ball=sphere((x,y-.187,1.04),(.043,.04,.043),W)
   for k in range(24):
    a=k*pi/12;line([(x+cos(a)*r,y-.145,1.04+sin(a)*r) for r in [.398,.444 if k%4==0 else .424]],.006,W)
   box((x,y+.13,.56),(.11,.20,.52),S,.02)
   anim.append(lambda a,o=ball,x=x,y=y,j=j:setattr(o,'location',(x+.225*cos(a+j*1.7),y-.187,1.04+.225*sin(a+j*1.7))))
 if n=='proceso':
  coords=[(-1.72,-.43),(-.91,.37),(0,-.35),(.92,.47),(1.75,-.16)]
  pts=[]
  for j,(x,y) in enumerate(coords):
   if j:pts.append((x,coords[j-1][1],.114))
   pts.append((x,y,.114));box((x,y,.14),(.56,.56,.16),N);box((x,y,.231),(.46,.46,.045),S,.027);cyl((x,y,.267),.168,.04,N)
   ring((x,y,.294),.168,.013,(T,G,V)[j%3]);s=sphere((x,y,.301),(.114,.114,.020),S)
   for q in range(3):box((x+.11*(q-1),y-.216,.261),(.042,.022,.008),G,.002)
   anim.append(lambda a,o=s,j=j: setattr(o,'color',(*(T if cos(a-j*1.15)>.62 else S),1)))
  line(pts,.034,N);line([(x,y,z+.018) for x,y,z in pts],.012,T)
  orb=sphere(pts[0],(.075,.075,.06),G)
  def run(a):
   u=(1-cos(a))*.5*(len(pts)-1); i=min(len(pts)-2,int(u)); f=u-i
   orb.location=Vector(pts[i]).lerp(Vector(pts[i+1]),f)+Vector((0,0,.17))
  anim.append(run)
 if n=='cafeteria':
  # Layered counter, compact machine, controls and ceramic cup.
  box((-.7,.39,.24),(1.97,1.43,.35),N);box((-.7,.38,.72),(1.68,.28,1.26),N);box((-.7,.16,1.39),(1.9,1.11,.47),B,.10);box((-.7,-.417,1.42),(1.74,.055,.29),S)
  box((-.68,-.44,1.42),(.49,.035,.137),N,.02)
  for x in [-1.29,-1.11,-.94,.02]:cyl((x,-.45,1.42),.055,.06,G).rotation_euler.x=pi/2
  for i in range(13):box((-1.53+i*.14,-.48,.429),(.043,.49,.013),S,.006)
  cyl((-.67,-.31,1.11),.26,.18,G);cyl((-.67,-.31,1.0),.14,.11,S);line([(-.67,-.31,1.06),(-.67,-.85,1.06)],.067,N)
  for x,y,z,k in [(-.65,-.30,.46,.75),(.99,-.34,.12,1.0)]:
   cyl((x,y,z),.43*k,.055,T); shell((x,y,z),[(0,.16*k),(.08*k,.24*k),(.28*k,.30*k),(.41*k,.31*k),(.41*k,.282*k),(.32*k,.265*k),(.10*k,.17*k)],W)
   ring((x,y,z+.402*k),.298*k,.013,G);cyl((x,y,z+.335*k),.27*k,.018,C);ring((x,y,z+.348*k),.20*k,.009,G)
   line([(x+(.33+.145*cos(i*pi/24))*k,y,z+(.25+.13*sin(i*pi/24))*k) for i in range(48)],.043*k,W,True)
   for j in range(2):
    wisps=[]
    for q in range(8):wisps.append(sphere((x,y,z+.42),(.026,.022,.031),S))
    def steam(a,oo=wisps,x=x,y=y,z=z,k=k,j=j):
     for q,o in enumerate(oo):
      t=(q/8+a/(2*pi)+j*.23)%1;o.location=(x+sin(t*6+a+j)*.10*t+(j-.5)*.12,y+.07*t,z+.42*k+t*.50);sz=.008+.023*sin(pi*t);o.scale=(sz,sz*.55,sz*1.4)
    anim.append(steam)
 if n=='tiempo':
  for z in [.18,1.81]:
   box((0,0,z),(2.10,1.53,.20),N,.10);box((0,0,z+.11),(1.95,1.41,.045),G,.028)
   for x in [-.84,.84]:
    for y in [-.57,.57]:pin(x,y,z+.144)
  for x in [-.84,.84]:
   for y in [-.57,.57]:
    cyl((x,y,1.00),.042,1.53,S);cyl((x,y,.41),.083,.23,B);cyl((x,y,1.58),.083,.23,B)
  pp=[(.27,.43),(.32,.49),(.42,.5),(.53,.43),(.69,.29),(.91,.105),(1.00,.055),(1.10,.105),(1.32,.29),(1.47,.43),(1.59,.50),(1.69,.49),(1.75,.43)]
  for i in range(12):
   a=i*pi/6;line([(r*cos(a),r*sin(a),z) for z,r in pp],.009,(.39,.54,.62))
  for z,r in pp[::2]:ring((0,0,z),r,.008,S)
  g=cyl((0,0,.44),.385,.28,G,.025);h=cyl((0,0,1.59),.16,.18,G,.405)
  def grains(a):
   u=(1-cos(a))*.5;g.scale.z=.65+.85*u;g.location.z=.32+.11*g.scale.z;h.scale.z=1.2-.65*u;h.location.z=1.68-.09*h.scale.z
  anim.append(grains)
  for j in range(8):
   o=sphere((0,0,1),(.015,.014,.020),G)
   anim.append(lambda a,o=o,j=j:setattr(o.location,'z',1.21-.70*((a/(2*pi)*3+j/8)%1)))
 if n=='glosario':
  for j,(x,y,z,r,c) in enumerate([(-.55,.11,.20,-.12,V),(.24,-.12,.42,.13,T),(-.23,.08,.69,-.06,G)]):
   def local(u,v,w):return (x+u*cos(r)-v*sin(r),y+u*sin(r)+v*cos(r),z+w)
   box(local(0,0,.04),(2.57,1.45,.16),W,.026,r)
   box(local(0,.0,-.072),(2.70,1.57,.077),c,.034,r)
   box(local(0,-.731,.04),(2.64,.105,.24),c,.045,r)
   for i in range(4):box(local(-1.18+i*.76,-.791,.043),(.075,.029,.18),G,.007,r)
   for i in range(11):box(local(0,.731,.002+i*.012),(2.40,.008,.003),S,.001,r)
   top=[box(local(0,0,.161),(2.70,1.57,.078),c,.028,r)]
   for u in [-1.16,1.16]:top.append(box(local(u,0,.204),(.015,1.24,.008),W,.002,r))
   for v in [-.62,.62]:top.append(box(local(0,v,.204),(2.31,.014,.009),W,.002,r))
   for k in range(3):top.append(box(local(0,.12-k*.16,.204),(.82-k*.17,.021,.014),N,.004,r))
   if j==2:
    pivot=bpy.data.objects.new('Cover hinge',None);bpy.context.collection.objects.link(pivot);pivot.location=local(0,-.71,.161)
    bpy.context.view_layer.update()
    for o in top:
     world=o.matrix_world.copy();o.parent=pivot;o.matrix_world=world
    anim.append(lambda a,o=pivot,r=r:setattr(o,'rotation_euler',(.62*(1-cos(a))*.5,-r*.25*(1-cos(a)),0)))
    tab=box(local(.74,.78,.115),(.19,.23,.025),V,.009,r)
    anim.append(lambda a,o=tab,y=tab.location.y:setattr(o.location,'y',y+.15*(1-cos(a))*.5))
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for n in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['pistas','proceso','cafeteria','tiempo','glosario']):
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;anim=[];base();draw(n)
 z={'proceso':.34,'pistas':.66,'tiempo':.8,'cafeteria':.73,'glosario':.53}[n]
 bpy.ops.object.camera_add(location=(3.3,-6.8,3.45 if n!='proceso' else 5.2));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=5.88;s.camera=cam
 s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='OBJECT';sh.show_cavity=True;sh.cavity_type='BOTH';sh.cavity_ridge_factor=1.3;sh.cavity_valley_factor=1.45;sh.show_shadows=True;sh.show_specular_highlight=True
 sh.background_type='WORLD';s.world=bpy.data.worlds.new('Midnight');s.world.color=(.0052,.0097,.0369);s.display.render_aa='FXAA';s.view_settings.view_transform='Standard'
 s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
 t=os.path.join(O,'.'+n);os.makedirs(t,exist_ok=True)
 for i in range(24):
  a=i*2*pi/24
  for f in anim:f(a)
  cam.location.x=3.3+.17*sin(a);aim(cam,(0,0,z));s.render.filepath=os.path.join(t,f'{i:04}.jpg');bpy.ops.render.render(write_still=True)
 shutil.copyfile(t+'/0007.jpg',os.path.join(O,n+'.jpg'))
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-threads','1','-framerate','8','-i',t+'/%04d.jpg','-vf','fps=24,scale=in_range=full:out_range=limited,format=yuv420p','-threads','1','-c:v','libx264','-crf','19','-color_range','tv','-movflags','+faststart','-an',os.path.join(O,n+'.mp4')],check=True)
 shutil.rmtree(t);print('VERIFIED',n,flush=True)
