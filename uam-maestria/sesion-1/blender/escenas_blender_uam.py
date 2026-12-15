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
def draw(theme):
    if theme=='pregunta':
        text('?',-.52,.15,1.19,AMB,2.05).rotation_euler.y=.14
        text('?',.80,.25,1.04,TUR,1.29).rotation_euler.y=-.25
        text('!',.21,.87,.79,PUR,.89)
        for i in range(6):ball((i-2.5)*.38,-.48+(i%2)*.20,.45+(i%3)*.23,.055,[ICE,AMB,TUR][i%3])
    elif theme=='portada':
        for z,r,c in [(.28,1.27,NAV),(.43,1.1,PUR),(.62,.98,TUR),(.78,.84,NAV)]:cyl(0,0,z,r,.20,c,48)
        ring(0,0,.91,.71,.035,AMB)
        for i in range(8):
            a=i*math.tau/8;cube(.64*math.cos(a),.64*math.sin(a),.94,.070,.070,.055,ICE,.01)
        for ang,col in [(math.pi/4,AMB),(math.pi*1.25,ICE)]:
            o=cone(.31*math.cos(ang),.31*math.sin(ang),.99,.235,0,.74,col)
            o.rotation_euler=Vector((math.cos(ang),math.sin(ang),0)).to_track_quat('Z','Y').to_euler()
        ball(0,0,1.04,.16,PUR,(1,1,.6))
    elif theme=='bienvenida':
        cube(0,.08,.30,2,1.2,.17,NAV);cube(0,.18,.80,1.16,.44,.98,TUR,.14)
        o=cube(0,.03,1.35,1.79,1.13,.22,PUR,.10);o.rotation_euler.x=.19
        sheet(0,.05,1.52,ICE);link((.63,.30,1.45),(.63,.53,1.97),.025,AMB);ball(.63,.53,1.98,.074,AMB)
    elif theme=='ruta':
        p=[(-1.32,.50,.32),(-.62,.52,.46),(-.49,-.49,.68),(.24,-.45,.83),(.52,.46,1.00),(1.23,.37,1.22)]
        path(p,[TUR,PUR,AMB]);cone(1.23,.37,1.48,.16,0,.31,AMB)
        for x,y,_ in p:cyl(x,y,.14,.23,.06,ICE,14)
    elif theme=='reflexion':
        for i,(x,y,z,c) in enumerate([(-.84,.27,1.09,PUR),(.03,-.17,.79,TUR),(.81,.43,1.36,AMB)]):
            cube(x,y,z,1.04,.38,.56,c,.17)
            o=cube(x-.23,y,z-.26,.23,.30,.20,c,.055);o.rotation_euler.y=.56
            for j in range(3):ball(x+(j-1)*.19,y-.19,z,.045,WHITE)
    elif theme=='pistas':
        for i,(x,z,c) in enumerate([(-.83,.60,PUR),(0,.79,TUR),(.84,1.01,AMB)]):
            cyl(x,.18,.26,.26,.22,NAV);link((x,.18,.30),(x,.18,z),.085,c)
            ball(x,.18,z,.15,c)
            for j in range(2):
                o=ring(x,.18,z+.18+j*.17,.21+j*.08,.021,c);o.scale.y=.9
        for i in range(5):cube((i-2)*.42,-.53,.20,.25,.12,.08,[ICE,TUR,AMB][i%3],.025)
    elif theme=='proceso':
        p=[(-1.23,-.35,.42),(-.65,.40,.62),(0,-.18,.83),(.68,.37,1.06),(1.25,-.23,1.35)]
        path(p,[PUR,TUR,AMB,TEAL,PUR])
        for i,(x,y,z) in enumerate(p):
            link((x,y,.17),(x,y,z-.18),.045,NAV);text(str(i+1),x,y-.28,z+.027,WHITE,.19)
    elif theme=='cafeteria':
        cyl(-.17,0,.31,.92,.14,PUR);cyl(-.17,0,.65,.60,.66,TUR)
        cyl(-.17,0,.99,.49,.055,AMB)
        o=ring(.47,0,.66,.24,.061,TUR);o.rotation_euler.x=math.pi/2
        for i in range(3):
            p=[]
            for j in range(6):p.append((-.48+i*.27+.065*math.sin(j*.68+i),.04,.98+j*.106))
            for a,b in zip(p,p[1:]):link(a,b,.029,ICE)
        cube(-.18,.04,.68,.22,.10,.12,ICE,.035)
    elif theme=='tiempo':
        for z in [.29,1.58]:cyl(0,0,z,.82,.18,NAV)
        for x in [-.52,.52]:
            for y in [-.44,.44]:link((x,y,.35),(x,y,1.51),.06,TUR)
        cone(0,0,1.20,.11,.57,.64,PUR);cone(0,0,.57,.57,.11,.61,PUR)
        cone(0,0,.48,.43,0,.19,AMB);ball(0,0,.88,.07,AMB)
        ring(0,0,1.63,.53,.036,AMB)
    elif theme=='glosario':
        for i,c in enumerate([NAV,TUR,PUR,AMB]):
            z=.31+i*.20;o=cube(-.17+i*.055,0,z,1.63,1.10,.19,c,.058);o.rotation_euler.z=[-.16,.10,-.08,.12][i]
            cube(-.06+i*.055,-.53,z,1.18,.069,.092,ICE,.028)
        o=cube(.68,.03,.73,.42,.71,1.02,NAV,.065);o.rotation_euler.y=-.22
        for i in range(4):cube(.67,.03,.46+i*.18,.18,.72,.048,[AMB,TUR,PUR,ICE][i],.014)
    elif theme=='modelos':
        for k,(x,c) in enumerate([(-.72,TUR),(.73,PUR)]):
            o=cyl(x,.02,.34,.57,.18,NAV,6);o.rotation_euler.z=.2+k*.28
            o=cyl(x,.02,.86,.58,.88,c,3 if k==0 else 4);o.rotation_euler.z=.15+k*.38
            o=cyl(x,.02,1.38,.34,.13,AMB,3 if k==0 else 4);o.rotation_euler.z=.15+k*.38
            ball(x,.02,1.55,.11,ICE)
        link((-.48,-.35,.37),(.50,-.35,.37),.063,AMB)
    elif theme=='eleccion':
        p=(0,-.07,.60);base=(0,-.80,.32);l=(-1.01,.67,1.08);r=(1.02,.69,1.08)
        path([base,p,(-.49,.29,.82),l],[TUR,AMB]);path([p,(.49,.29,.84),r],[TUR,PUR])
        for end,c in [(l,AMB),(r,PUR)]:cone(*end[:2],end[2]+.24,.18,0,.33,c)
    elif theme=='clinica':
        cube(0,.12,.58,1.95,1.16,.94,ICE,.105)
        cube(0,.13,1.11,2.11,1.27,.14,NAV)
        cube(0,-.45,.39,.45,.06,.54,TUR,.046)
        for x in [-.64,.64]:cube(x,-.47,.66,.31,.07,.29,TUR)
        cube(0,-.30,1.40,.50,.15,.53,TUR,.04);cube(0,-.39,1.40,.32,.03,.082,WHITE,.015);cube(0,-.40,1.40,.080,.04,.32,WHITE,.015)
        human(.77,-.79,.22,PUR);cube(-.63,-.78,.18,.48,.36,.095,AMB,.03)
    elif theme=='ejecucion':
        gear(-.73,.12,.52,.51,TUR,10);gear(.02,.39,.77,.42,PUR,8);gear(.66,.52,1.09,.33,AMB,7)
        human(-.87,-.68,.20,TUR);human(-.35,-.72,.20,PUR)
        sheet(.49,-.50,.31,ICE,.08);sheet(.69,-.55,.42,AMB,.10)
    elif theme=='mapa':
        p=(0,.55,1.32)
        for x,z,c in [(-1.11,.56,PUR),(0,.60,TUR),(1.11,.56,AMB)]:
            end=(x,-.33,z);link(p,end,.067,c);node(*end,c,.29)
            for j in [-1,1]:
                q=(x+j*.29,-.72,.32)
                link(end,q,.034,c);node(*q,c,.10)
        node(*p,AMB,.37)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
themes='pregunta portada bienvenida ruta reflexion pistas proceso cafeteria tiempo glosario modelos eleccion clinica ejecucion mapa'.split()
requested=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for theme in requested or themes:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    root=bpy.data.objects.new('Loop animated group',None);scene.collection.objects.link(root)
    deck=cube(0,0,.04,3.80,2.65,.18,(.105,.145,.29),.18);deck.parent=None
    under=cube(0,0,-.075,3.94,2.73,.12,(.06,.09,.22),.15);under.parent=None
    for i in range(11):
        x=(i-5)*.31
        chip=ball(x,1.16,.15,.022,(.30,.41,.54));chip.parent=None
    draw(theme)
    bpy.ops.object.camera_add(location=(4.65,-7.4,4.12));cam=bpy.context.object
    target_z=.84 if theme in {'pregunta','bienvenida'} else .66
    aim(cam,(0,0,target_z));cam.data.type='ORTHO';cam.data.ortho_scale=4.76 if theme in {'pregunta','bienvenida'} else 4.53;scene.camera=cam
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.22
    sh.color_type='OBJECT';sh.show_cavity=True;sh.cavity_type='BOTH'
    sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=.95
    sh.show_shadows=True;sh.show_specular_highlight=True
    sh.background_type='WORLD';scene.world=bpy.data.worlds.new('Midnight editorial backdrop');scene.world.color=(.034,.052,.115)
    scene.display.render_aa='FXAA'
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=432;scene.render.resolution_y=258;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89
    scene.render.fps=8
    temp=os.path.join(OUT,'.frames',theme);os.makedirs(temp,exist_ok=True)
    for i in range(24):
        a=i*math.tau/24
        root.rotation_euler[2]=.14*math.sin(a)
        root.rotation_euler[1]=.03*math.sin(a)
        root.location.z=.045*(1-math.cos(a))
        cam.location.x=4.65+.12*math.sin(a);aim(cam,(0,0,target_z))
        scene.render.filepath=os.path.join(temp,f'{i:04}.jpg');bpy.ops.render.render(write_still=True)
    import shutil
    shutil.copyfile(os.path.join(temp,'0000.jpg'),os.path.join(OUT,theme+'.jpg'))
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-threads','1','-framerate','8','-i',temp+'/%04d.jpg','-vf','fps=24,format=yuv420p','-threads','1','-c:v','libx264','-preset','fast','-crf','23','-movflags','+faststart','-an',os.path.join(OUT,theme+'.mp4')],check=True)
    shutil.rmtree(temp)
    print('VERIFIED',theme,flush=True)
