#!/usr/bin/env python3
"""Original silent didactic 3D loops for Planeación Estratégica, UAM."""
import bpy, math, os, sys, subprocess
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))
NAV=(.045,.075,.37); TUR=(.025,.60,.65); PUR=(.38,.055,.68); AMB=(.93,.61,.065)
ICE=(.71,.82,.9); WHITE=(.92,.92,.90); TEAL=(.075,.40,.48)
def obj(color, bevel=.09):
    o=bpy.context.object;o.color=(*color,1)
    if bevel:
        m=o.modifiers.new('Rounded edges','BEVEL');m.width=bevel;m.segments=3
        m=o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    o.parent=root
    return o
def cube(x,y,z,w,d,h,c,b=.09):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.dimensions=(w,d,h)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return obj(c,b)
def ball(x,y,z,r,c, stretch=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=10,radius=r,location=(x,y,z));o=obj(c,0);o.scale=stretch;return o
def cyl(x,y,z,r,h,c,n=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h,location=(x,y,z));return obj(c,.045)
def link(a,b,r,c):
    A=Vector(a);B=Vector(b);P=(A+B)*.5;o=cyl(*P,r,(B-A).length,c,12);o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler();return o
def ring(x,y,z,r,w,c):
    bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=10,location=(x,y,z),major_radius=r,minor_radius=w);return obj(c,0)
def text(txt,x,y,z,c,size=.85):
    bpy.ops.object.text_add(location=(x,y,z),rotation=(math.pi/2,0,0))
    o=bpy.context.object;o.data.body=txt;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=size;o.data.extrude=.055;o.data.bevel_depth=.025
    return obj(c,0)
def cone(x,y,z,a,b,h,c):
    bpy.ops.mesh.primitive_cone_add(vertices=28,radius1=a,radius2=b,depth=h,location=(x,y,z));return obj(c,.025)
def node(x,y,z,c,r=.29):
    cyl(x,y,z-.20,r,.16,NAV);ball(x,y,z,r,c,(1,1,.72))
def path(points, colors):
    for i,(a,b) in enumerate(zip(points,points[1:])):link(a,b,.085,colors[i%len(colors)])
    for i,(x,y,z) in enumerate(points):node(x,y,z,colors[i%len(colors)],.23)
def sheet(x,y,z,c,a=0):
    o=cube(x,y,z,.85,.60,.12,c);o.rotation_euler.z=a
    for k in range(2):cube(x-.08,y+(k-.5)*.16,z+.075,.40,.051,.027,WHITE,.012)
def human(x,y,z,c):
    ball(x,y,z+.27,.20,c,(.82,.8,1.15));ball(x,y,z+.59,.115,ICE)
    link((x-.07,y,z+.1),(x-.14,y,z-.04),.075,c);link((x+.07,y,z+.1),(x+.14,y,z-.04),.075,c)
def gear(x,y,z,r,c,n=9):
    cyl(x,y,z,r,.25,c);cyl(x,y,z+.140,r*.32,.05,NAV)
    for j in range(n):
        a=j*math.tau/n;o=cube(x+(r-.01)*math.cos(a),y+(r-.01)*math.sin(a),z,r*.42,r*.34,.22,c,.045);o.rotation_euler.z=a
GOLD=(.56,.35,.108); BRASS=(.76,.54,.22); DARK=(.032,.046,.09); STEEL=(.13,.18,.27); EDGE=(.28,.35,.44); BONE=(.74,.77,.72); CYAN=(.115,.47,.53); PLUM=(.25,.16,.38); LIGHT=(.37,.67,.71); BLK=(.018,.025,.045)
def ellipse(x,y,z,w,d,h,c,n=64):
    o=cyl(x,y,z,1,h,c,n);o.scale.x=w;o.scale.y=d;return o
def screw(x,y,z,r=.05):
    cyl(x,y,z,r,.025,BRASS,12);o=cube(x,y,z+.014,r*1.26,.018,.008,BLK,.003);o.rotation_euler.z=(x-y)*2.3
def dial(x,y,z,r,n=60,col=EDGE,longcol=BRASS):
    for i in range(n):
        a=i*math.tau/n;long=i%5==0
        o=cube(x+r*math.cos(a),y+r*math.sin(a),z,.145 if long else .083,.022 if long else .013,.022,longcol if long else col,.004);o.rotation_euler.z=a
def label(s,x,y,z,c=BRASS,t=.15,front=False):
    o=text(s,x,y,z,c,t);o.data.extrude=.004;o.data.bevel_depth=.002
    if not front:o.rotation_euler=(0,0,0)
    return o
def tube(points,r,c):
    for a,b in zip(points,points[1:]):link(a,b,r,c)
    for p in points[1:-1]:ball(*p,r,c)
def detail_bar(x,y,z,w,c,count=4):
    for j in range(count):cube(x,y+j*.079,z,w*(1-.08*j),.018,.014,c,.004)
def group():
    o=bpy.data.objects.new('Animated component',None);bpy.context.scene.collection.objects.link(o);o.parent=root;return o
def adopt(o,objs):
    for child in objs:child.parent=o
def shell(stamp):
    for z,r,c in [(.08,1.68,BLK),(.16,1.64,STEEL),(.245,1.56,GOLD),(.315,1.54,DARK)]:
        cyl(0,0,z,r,.11,c,108)
    for r,c in [(1.32,STEEL),(1.185,EDGE),(.83,CYAN),(.58,STEEL)]:
        ring(0,0,.38,r,.009,c)
    dial(0,0,.390,1.44,72)
    for i in range(6):
        a=i*math.tau/6;screw(1.25*math.cos(a),1.25*math.sin(a),.391,.042)
    label(stamp,0,-1.245 if stamp.startswith('PLANEACIÓN') else -1.02,.399,BONE,.083)
def render_theme(theme):
    updates=[]
    if theme=='pregunta':
        shell('DIAGNÓSTICO  /  01')
        for i in range(3):ring(0,0,.40+i*.015,.41+i*.105,.008,BRASS if i==1 else EDGE)
        g=group()
        q=text('?',0,.14,1.36,BRASS,2.38);q.data.extrude=.118;q.data.bevel_depth=.027
        q2=text('?',0,-.04,1.36,BONE,2.38);q2.data.extrude=.014;q2.data.bevel_depth=.011
        # Deep brass extrusion plus a brushed pale face, set as one component.
        adopt(g,[q,q2])
        for i in range(8):
            a=i*math.tau/8+.1;ball(.90*math.cos(a),.90*math.sin(a),.41,.035,LIGHT if i in (2,5,6) else BRASS)
        updates.append(lambda a: (setattr(g.location,'z',.10*math.sin(a)),setattr(g.rotation_euler,'z',.16*math.sin(a))))
    elif theme=='portada':
        shell('PLANEACIÓN ESTRATÉGICA  /  UAM')
        cyl(0,0,.425,1.09,.090,STEEL,96);cyl(0,0,.493,1.066,.075,GOLD,96)
        cyl(0,0,.548,1.02,.064,BLK,96);dial(0,0,.589,.88,48,EDGE,BRASS)
        ring(0,0,.594,.735,.011,CYAN)
        for (s,x,y) in [('N',0,.66),('S',0,-.66),('O',-.65,0),('E',.65,0)]:label(s,x,y,.602,BONE,.16)
        for i in range(8):
            a=i*math.tau/8;R=.48 if i%2==0 else .36
            o=cone(math.cos(a)*R*.45,math.sin(a)*R*.45,.606,.095,0,R,EDGE)
            o.rotation_euler=Vector((math.cos(a),math.sin(a),0)).to_track_quat('Z','Y').to_euler();o.scale.x=.21
        g=group();parts=[]
        for k in [0,1]:
            a=math.pi*k;o=cone(.31*math.cos(a),.31*math.sin(a),.68,.145,0,.69,[BRASS,CYAN][k])
            o.rotation_euler=Vector((math.cos(a),math.sin(a),0)).to_track_quat('Z','Y').to_euler();o.scale.x=.44;parts.append(o)
        parts.extend([cyl(0,0,.687,.167,.13,STEEL),cyl(0,0,.769,.075,.034,BRASS),ring(0,0,.758,.12,.012,BRASS)])
        adopt(g,parts)
        updates.append(lambda a:setattr(g.rotation_euler,'z',1.02+.54*math.sin(a)))
    elif theme=='bienvenida':
        cube(0,0,.045,3.47,2.04,.08,BLK,.075)
        for i in range(10):cube((i-4.5)*.32,.01,.089,.010,1.93,.012,STEEL,.002)
        cube(0,.05,.15,1.89,1.17,.14,STEEL,.11)
        for x in [-.53,.53]:cube(x,.09,.72,.14,.69,1.06,BRASS,.049)
        cube(0,.12,.73,.94,.53,1.03,DARK,.10);cube(0,-.17,.74,.76,.034,.87,CYAN,.070)
        for i in range(9):cube((i-4)*.073,-.198,.72,.024,.029,.68,STEEL,.008)
        cube(0,-.223,.77,.63,.035,.19,BLK,.033);label('UAM',0,-.251,.772,BRASS,.145,True)
        for x in [-.46,.46]:screw(x,-.42,.233,.045)
        for z,w,d,c in [(1.24,1.59,.91,STEEL),(1.31,1.67,.99,BRASS),(1.375,1.62,.94,DARK)]:
            o=cube(0,.10,z,w,d,.09,c,.049);o.rotation_euler.x=.10
        o=cube(-.26,.08,1.438,.73,.54,.053,PLUM,.028);o.rotation_euler.z=.16
        for i in range(5):cube(-.29,.034+i*.051,1.479,.45,.017,.009,BONE,.002)
        cube(-.62,.17,1.453,.044,.47,.033,BRASS,.009).rotation_euler.z=.16
        g=group()
        mic=[cyl(.57,.36,1.44,.123,.055,STEEL)]
        p=[(.57,.36,1.45),(.57,.36,1.62),(.57,.29,1.81),(.57,.14,1.91),(.57,-.08,1.94)]
        for a,b in zip(p,p[1:]):mic.append(link(a,b,.026,STEEL))
        for v in p:mic.append(ball(*v,.026,STEEL))
        mic.append(ball(.57,-.10,1.94,.075,BLK,(.86,1.48,.83)))
        for i in range(7):mic.append(ball(.57+.043*math.cos(i*math.tau/7),-.19,1.94+.04*math.sin(i*math.tau/7),.013,EDGE))
        adopt(g,mic); updates.append(lambda a:setattr(g.rotation_euler,'z',.10*math.sin(a)))
    elif theme=='ruta':
        cube(0,0,.08,3.52,2.39,.18,DARK,.12)
        for y in [-1.04,1.04]:
            for x in [-1.60,1.60]:screw(x,y,.187,.045)
        for i in range(7):
            x=-.75+i*.22;y=.20+i*.056;z=.28+i*.105
            o=ellipse(x,y,z,1.24-i*.105,.79-i*.054,.145,[STEEL,DARK,STEEL,PLUM,STEEL,DARK,STEEL][i],22);o.rotation_euler.z=.33
            r=ring(x,y,z+.080,1,.009,EDGE);r.scale.x=1.24-i*.105;r.scale.y=.79-i*.054;r.rotation_euler.z=.33
        p=[(-1.24,-.40,.40),(-.76,-.32,.65),(-.62,.05,.86),(-.23,.55,1.04),(.19,.42,1.13),(.60,.46,1.10),(.70,.13,1.03),(1.02,-.16,.91)]
        tube(p,.028,BRASS)
        for i,j in enumerate([0,2,4,7]):
            x,y,z=p[j];cyl(x,y,z,.15,.082,DARK);ring(x,y,z+.056,.114,.018,CYAN)
            cyl(x,y,z+.10,.056,.14,BRASS);label(str(i+1),x,y,z+.186,BONE,.09)
        g=group();marker=ball(0,0,0,.087,LIGHT);markring=ring(0,0,0,.121,.013,LIGHT);adopt(g,[marker,markring])
        def pulse(a):
            v=(.5-.5*math.cos(a))*(len(p)-1);i=min(len(p)-2,int(v));fraction=v-i
            g.location=Vector(p[i]).lerp(Vector(p[i+1]),fraction)+Vector((0,0,.10))
        updates.append(pulse)
        label('RUTA  /  HITOS',1.04,-.88,.185,BONE,.086)
    elif theme=='reflexion':
        for y in [-.57,.57]:
            cube(0,y,.19,2.91,.34,.19,STEEL,.067)
            cube(0,y,.297,2.78,.06,.018,BRASS,.016)
        for x in [-1.31,1.31]:
            for y in [-.57,.57]:screw(x,y,.302,.038)
        for i,(x,y,z,c) in enumerate([(-.88,.28,1.0,PLUM),(.02,-.21,.69,CYAN),(.91,.43,1.34,STEEL)]):
            g=group()
            coll=[cube(x,y,z,1.12,.27,.68,GOLD,.149),cube(x,y-.129,z,1.036,.060,.599,c,.131)]
            o=cube(x-.24,y-.01,z-.33,.23,.26,.22,GOLD,.051);o.rotation_euler.y=.65;coll.append(o)
            o=cube(x-.25,y-.115,z-.31,.16,.045,.157,c,.040);o.rotation_euler.y=.65;coll.append(o)
            for j in range(3):
                coll.append(ball(x+(j-1)*.203,y-.167,z,.054,BONE if i==j else BRASS,(1,.34,1)))
                coll.append(cube(x+(j-1)*.165,y-.159,z-.13,.094,.019,.012,DARK,.004))
            for dx in [-.37,.37]:coll.append(ball(x+dx,y-.163,z+.19,.024,BRASS,(1,.35,1)))
            adopt(g,coll)
            updates.append(lambda a,g=g,i=i:setattr(g.location,'z',.056*math.sin(a+i*1.8)))
    return updates

from shutil import copyfile,rmtree
OUT=os.path.dirname(os.path.abspath(__file__))
THEMES=['pregunta','portada','bienvenida','ruta','reflexion']
requested=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for theme in requested or THEMES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    root=bpy.data.objects.new('Model group',None);scene.collection.objects.link(root)
    floor=cube(0,0,-.114,200,200,.20,(.020,.029,.061),0);floor.parent=None
    upd=render_theme(theme)
    settings={'pregunta':(.96,4.90),'portada':(.37,4.70),'bienvenida':(.87,4.63),'ruta':(.53,4.71),'reflexion':(.76,4.65)}
    target,zoom=settings[theme]
    bpy.ops.object.camera_add(location=(3.96,-7.55,5.62));cam=bpy.context.object
    aim(cam,(0,0,target));cam.data.type='ORTHO';cam.data.ortho_scale=zoom;scene.camera=cam
    scene.render.engine='BLENDER_WORKBENCH';sh=scene.display.shading
    sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='OBJECT'
    sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.05;sh.curvature_valley_factor=1.2
    sh.cavity_ridge_factor=1.1;sh.cavity_valley_factor=1.12
    sh.show_shadows=True;sh.show_specular_highlight=True
    scene.display.shadow_shift=.12;scene.display.shadow_focus=.54
    scene.display.render_aa='FXAA';scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=640;scene.render.resolution_y=360;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
    temp=os.path.join(OUT,'.frames',theme);os.makedirs(temp,exist_ok=True)
    for i in range(24):
        a=i*math.tau/24
        cam.location.x=3.96+.26*math.sin(a);cam.location.y=-7.55+.13*math.cos(a)
        aim(cam,(0,0,target));root.rotation_euler.z=.044*math.sin(a)
        for f in upd:f(a)
        scene.render.filepath=os.path.join(temp,f'{i:04}.jpg');bpy.ops.render.render(write_still=True)
    copyfile(os.path.join(temp,'0000.jpg'),os.path.join(OUT,theme+'.jpg'))
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-threads','1','-framerate','8','-i',temp+'/%04d.jpg','-vf','scale=in_range=pc:out_range=tv,format=yuv420p,fps=24','-threads','1','-c:v','libx264','-preset','fast','-crf','21','-movflags','+faststart','-an',os.path.join(OUT,theme+'.mp4')],check=True)
    rmtree(temp)
    print('VERIFIED',theme,flush=True)
