"""Build the original V5 Mua Toi hero art. blender -b -t 4 -P tools/build-cast-v5.py -- a frog duck cat
No source asset, game runtime, or v4 sprite dependency.
"""
import bpy, math, sys, os, subprocess, shutil, tempfile
from mathutils import Vector
from math import pi, sin, cos
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist' / 'assets'
MAT={}
def col(h):
    h=h.strip('#')
    c=[int(h[n:n+2],16)/255 for n in (0,2,4)]
    return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c)
def paint(h, shine=.38):
    key=(h,shine)
    if key not in MAT:
        m=bpy.data.materials.new(h); m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*col(h),1);p.inputs['Roughness'].default_value=shine
        MAT[key]=m
    return MAT[key]
def skin(o, h, shine):
    o.data.materials.append(paint(h,shine))
    if o.type=="MESH":
        for p in o.data.polygons:p.use_smooth=True
    return o
def bead(x,y,z,sx,sy,sz,h,rot=(0,0,0),shine=.38,n='pressed clay'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20, location=(x,y,z))
    o=bpy.context.object; o.name=n;o.scale=(sx,sy,sz);o.rotation_euler=rot
    return skin(o,h,shine)
def pill(a,b,r,d,h,shine=.4):
    a=Vector(a);b=Vector(b);v=b-a
    o=bead(*(a+b)*.5,r,d,v.length/2+r*.40,h,shine=shine)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def path(pts,r,h,cyc=False,shine=.42,n="piped detail"):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=8;c.bevel_depth=r;c.bevel_resolution=3;c.use_fill_caps=True
    s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for p,pt in zip(s.bezier_points,pts):
        p.co=pt;p.handle_left_type=p.handle_right_type='AUTO'
    s.use_cyclic_u=cyc;o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o)
    return skin(o,h,shine)
def ring(z,rx,ry,y,r,h,x=0):
    return path([(x+rx*cos(i*pi/10),y+ry*sin(i*pi/10),z) for i in range(20)],r,h,True)
def lathe(profile,h,y=0,x=0,n=64,shine=.42,label="mould"):
    vv=[];ff=[]
    for z,rx,ry in profile:
        for k in range(n):
            a=2*pi*k/n;vv.append((x+rx*cos(a),y+ry*sin(a),z))
    for j in range(len(profile)-1):
        for k in range(n):
            i=j*n+k;s=j*n+(k+1)%n;ff.append((i,s,s+n,i+n))
    ff.append(tuple(range(n-1,-1,-1)));ff.append(tuple(range((len(profile)-1)*n,len(profile)*n)))
    m=bpy.data.meshes.new(label);m.from_pydata(vv,[],ff);m.update();o=bpy.data.objects.new(label,m);bpy.context.collection.objects.link(o)
    return skin(o,h,shine)
def ellipse(x,y,z,rx,rz,r,h):
    return path([(x+cos(k*pi/12)*rx,y-.012*sin(k*pi/12),z+sin(k*pi/12)*rz) for k in range(24)],r,h,True)
def plait(x,y,z,h):
    for k in range(4):
        v=(-1)**k;bead(x+v*.019,y,z-k*.084,.095-k*.009,.083-k*.008,.10,h,rot=(0,.23*v,0))
def button(x,y,z,h):
    bead(x,y,z,.029,.017,.029,h)

MINT='55c637'
GREEN='7ed635'
JADE='24b170'
MOSS='2d883e'
YELLOW='ffc438'
HONEY='e6930b'
RED='ec4249'
PINK='fc6551'
DARK='182c36'
SHIRT='2f9ea6'
def blob(pos,s,h,**kw):return bead(*pos,*s,h,**kw)
def bowl(x,y,z,r,v,h):return bead(x,y,z,r,.027,v,h)
def sleeve(shoulder, elbow, hand, r=.14,h=YELLOW):
    pill(shoulder,elbow,r,r,h,.42);pill(elbow,hand,r*.91,r*.91,h,.42)
    p=Vector(elbow)*.25+Vector(hand)*.75
    pill(p-Vector((.01,.01,.027)),p+Vector((.014,.006,.023)),r*.98,r*.98,HONEY,.37)
def curve_local(pts,r,h):return path(pts,r,h)
def ubrella(grip):
    origin=Vector((.619,-.015,3.06))
    axis=Vector((.15,.09,1)).normalized()
    side=Vector((axis.z,0,-axis.x)).normalized()
    front=axis.cross(side)
    chrome='273246'
    x,y,z=grip
    path([(x-.21,y+.019,z-.151),(x-.22,y+.019,z-.234),(x-.144,y-.012,z-.299), (x-.047,y-.016,z-.267),
          (x,y-.015,z-.164), (x,y,z), (x+.015,y+.015,z+.18)],.043,'217f76',shine=.31)
    pill((x+.013,y+.008,z+.145),origin+axis*.029,.015,.015,chrome,.31)
    def xy(t,r):
        a=2*pi*(.032+t/8)
        f=(1-cos(t*2*pi))*.5
        reach=1.17*r*(1.-.018*f)
        return origin+(side*cos(a)+front*sin(a))*reach+axis*(-.45*r**1.73-.076*f*r**4)
    palette=['fa594c','ed353f','e53849','fa5548','ff6f50','e84450','ff664c','f04340']
    for i in range(8):
        vv=[];ff=[]
        for j in range(16):
            for k in range(15):
                vv.append(xy(i+k/14,.005+.995*j/15))
                if j and k:
                    a=j*15+k;ff.append((a-16,a-1,a,a-15))
        m=bpy.data.meshes.new('tailored scarlet panel');m.from_pydata(vv,[],ff);m.update()
        o=bpy.data.objects.new('tailored scarlet panel',m);bpy.context.collection.objects.link(o);skin(o,palette[i],.37)
        t=o.modifiers.new('rolled edge','SOLIDIFY');t.thickness=.012
        path([xy(i+t/8,1) for t in range(9)],.014,'ff996b',n='satin piping')
        path([xy(i,r)+axis*.006 for r in (.05,.26,.52,.76,.98)],.011,'d3383b',n='topstitched seams')
        path([xy(i,r)-axis*.022 for r in (.09,.45,.72,1)],.017,'8f394b',n='spring rib')
        path([origin-axis*.172,xy(i,.64)-axis*.040],.010,'704456')
    blob(origin+axis*.036,(.075,.070,.042),'e27133',shine=.32)
    blob(origin+axis*.102,(.035,.033,.047),'ffda50',shine=.25)
    for idx,rad in [(5.35,.91),(5.46,.77),(5.83,.91)]:
        p=xy(idx,rad)+axis*.017
        blob(p,(.027,.018,.011),'ffd8b1',shine=.14,n='rain bead')
def goggle_mask(x,y,z,w,h,skin,pupil):
    # Protruding eye lobe, cream inlay, single offset dark aperture, two bright catchlights.
    blob((x,y+.056,z),(w+.037,.147,h+.048),skin,shine=.49)
    blob((x,y-.030,z),(w,.055,h),'fff2c6',shine=.34)
    blob((x-.032,y-.075,z+.009),(w*.59,.028,h*.63),pupil,shine=.26)
    blob((x-.052,y-.102,z+.046),(.022,.010,.023),'ffffec',shine=.24)
    blob((x-.011,y-.097,z-.035),(.009,.006,.009),'bbefc4',shine=.24)
def frog(hero=True):
    # A wink-shaped main form, petal feet and vinyl coat. A different silhouette to all human patrons.
    c=(.035,.014,1.618)
    blob(c,(.581,.381,.375),GREEN,rot=(0,.064,0),shine=.34)
    xs=[-.294,.296]
    for x in xs:
        goggle_mask(x,-.194,1.893+(x+.28)*.089,.139,.157,GREEN,DARK)
    blob((.036,-.245,1.539),(.475,.170,.241),'c6ed6d',rot=(0,.051,0),shine=.43)
    for x in [-.307,.381]:
        z=1.551+(x-.05)*.062
        blob((x,-.389,z),(.111,.024,.050),'ff9b59',rot=(0,.14 if x>0 else -.20,0),shine=.45)
    path([(-.185,-.395,1.563),(-.122,-.416,1.483),(.025,-.425,1.446),(.16,-.418,1.479),(.23,-.395,1.560)],.022,'24503b')
    blob((.037,-.42,1.451),(.079,.014,.021),'f68d73',shine=.46)
    for x,z in [(-.034,1.625),(.103,1.634)]: blob((x,-.408,z),(.017,.012,.009),'6eac3b')
    # Coat is tailored concave under the collar and flared at the hem.
    coat=[(.479,.331,.212),(.491,.379,.254),(.526,.408,.265),(.648,.403,.259),(.811,.378,.235),(.984,.331,.203),(1.095,.259,.181),(1.163,.205,.170)]
    lathe(coat,YELLOW,y=.038,x=.031,shine=.41)
    ring(.511,.392,.263,.039,.018,HONEY,x=.031)
    path([(-.21,-.101,1.14),(-.094,-.173,1.073),(.026,-.204,1.058),(.166,-.159,1.085),(.238,-.089,1.143)],.043,'ffd962')
    path([(.104,-.171,1.061),(.12,-.188,.875),(.141,-.213,.677),(.191,-.224,.536)],.012,'dc891d')
    for x,z in [(.071,.932),(.084,.784),(.111,.635)]:blob((x,-.209,z),(.042,.023,.038),'fff2a7',shine=.29)
    pocket=path([(-.267,-.151,.699),(-.205,-.203,.619),(-.145,-.216,.642),(-.103,-.214,.723)],.014,'d68b16')
    for x,y,z,sgn in [(-.205,-.147,.15,-1),(.269,.048,.121,1)]:
        pill((x,y,.252),(x-sgn*.039,y+.063,.479),.112,.104,'298980')
        blob((x,y-.01,z),(.177,.249,.114),'159587',rot=(0,-.06*sgn,.15*sgn))
        blob((x,y-.011,z+.057),(.162,.221,.117),'31bbb0',rot=(0,-.06*sgn,.15*sgn),shine=.28)
        ring(z+.157,.108,.121,y+.052,.023,'a5e491',x)
        path([(x-.082,y-.218,z+.03),(x,y-.243,z+.035),(x+.082,y-.210,z+.03)],.009,'187763')
    # One lively waving arm, one gripping. Model each finger and thumb, not a detached prop.
    if not hero:
        # Tiny frog passenger pauses low in the lane, paws around a rolled paper route map.
        for sign in [-1,1]:
            grip=(.385*sign,-.300,.837)
            sleeve((.203*sign,.024,1.048),(.472*sign,-.044,.864),grip)
            blob(grip,(.107,.086,.101),GREEN)
        pill((.413,-.342,.771),(.388,-.347,.976),.041,.055,'fef0c0',.51)
        path([(.409,-.395,.807),(.410,-.406,.847),(.407,-.406,.876)],.012,'75ae77')
        blob((.033,.116,1.258),(.321,.228,.188),'f1ad26',shine=.4)
        blob((.056,.073,1.27),(.203,.215,.207),GREEN,shine=.36)
        return
    left=(-.567,-.233,1.196)
    sleeve((-.20,.02,1.06),(-.467,-.028,.985),left)
    blob((-.594,-.241,1.292),(.130,.086,.109),GREEN,rot=(0,-.24,0))
    for a,L in [(-.68,.118),(-.28,.146),(.17,.142)]:
        x=-.585+sin(a)*.142;z=1.285+cos(a)*.089
        pill((x,-.260,z),(x+sin(a)*L,-.274,z+cos(a)*L),.032,.034,GREEN)
    pill((-.49,-.281,1.276),(-.439,-.279,1.328),.032,.035,GREEN)
    sleeve((.242,.01,1.037),(.501,-.089,.959),(.485,-.240,1.207))
    blob((.490,-.252,1.264),(.109,.094,.104),GREEN)
    grip=(.555,-.342,1.258)
    ubrella(grip)
    for k in range(3):
        z=1.294-k*.044
        path([(.488,-.339,z+.015),(.541,-.390,z+.013),(.597,-.371,z-.006),(.590,-.315,z-.014)],.022,GREEN)
    pill((.458,-.322,1.319),(.526,-.353,1.366),.031,.031,GREEN)
    # Hood hangs folded on the frog's back; no floating collar/head gap.
    blob((.041,.111,1.253),(.341,.231,.206),'f1ad26',shine=.4)
    blob((.059,.065,1.274),(.237,.216,.200),GREEN,shine=.36)


def dot_eye(x,y,z,looking=0):
    blob((x,y,z),(.047,.031,.069),DARK,shine=.21)
    blob((x-.016+looking,y-.028,z+.025),(.015,.008,.014),'fff9cd',shine=.26)
def duck():
    Y='ffd464'; O='fa8437'; CYAN='228e93'; DEAD='1f646d'; H='40bdbc'
    for side in [-1,1]:
        x=side*.225
        pill((x,.037,.151),(x,.055,.509),.084,.085,O)
        blob((x,-.094,.094),(.155,.212,.097),O,rot=(0,0,side*.13),shine=.32)
        for off in [-.076,0,.076]:
            blob((x+off,-.213,.108),(.054,.093,.054),O,rot=(0,0,-off*1.9),shine=.32)
    blob((.012,.231,.515),(.319,.238,.185),Y,rot=(.41,0,0))
    blob((.015,.024,.776),(.373,.258,.412),CYAN)
    collar=[(.995,.247,.174),(1.017,.26,.174),(1.079,.224,.170),(1.113,.179,.137)]
    lathe(collar,DEAD,y=.034)
    for side in [-1,1]:
        path([(.155*side,-.081,1.103),(.119*side,-.180,1.046),(.058*side,-.220,.974)],.040,'d4f3ba')
    path([(-.217,-.148,1.042),(-.188,-.224,.975),(0,-.262,.795),(.216,-.195,.655),(.278,-.150,.611)],.042,'fee29d')
    blob((.250,-.193,.665),(.178,.089,.130),'ad683b',rot=(0,-.21,.02))
    blob((.262,-.25,.704),(.139,.039,.064),'cf8e4c',rot=(0,-.25,0))
    blob((.295,-.284,.682),(.024,.012,.024),'ffc149')
    for side in [-1,1]:
        a=side
        sleeve((.218*a,.015,1.02),(.417*a,-.013,.852),(.447*a,-.086,.702),.106,CYAN)
        blob((a*.452,-.112,.669),(.117,.078,.125),Y,rot=(0,.29*a,.05))
    blob((0,-.004,1.149),(.19,.166,.199),Y)
    blob((.04,-.036,1.538),(.464,.362,.365),Y,rot=(0,-.096,0),shine=.44)
    for s in [-1,1]:
        x=.039+s*.172
        dot_eye(x,-.367,1.581+.017*s)
        blob((.04+s*.287,-.322,1.479+s*.022),(.092,.028,.044),'f89555',rot=(0,0,.33*s),shine=.47)
    # Open two-piece bill separates at the pronounced midline like a smiling bird's beak.
    blob((.042,-.386,1.405),(.173,.138,.056),'d9682e',rot=(-.078,0,0),shine=.34)
    blob((.037,-.406,1.441),(.225,.177,.065),O,rot=(.18,.05,0),shine=.31)
    for s in [-1,1]:blob((.045+s*.077,-.455,1.493),(.019,.019,.009),'b75221')
    # City post cap: rolled trim, deep visor, bright lightning-like wing emblem.
    lathe([(1.775,.359,.254),(1.789,.379,.267),(1.852,.376,.263),(1.956,.295,.221),(1.997,.173,.129),(2.014,.063,.052)],H,y=.025,x=.042)
    blob((.04,-.283,1.796),(.353,.200,.035),DEAD,rot=(.10,.13,.08),shine=.31)
    ellipse(.046,-.245,1.91,.094,.048,.012,'ffdc82')
    path([(-.027,-.271,1.916),(.020,-.279,1.890),(.103,-.274,1.922)],.015,'ffdc82')

def cat():
    AMBER='ec9548'; CREAM='ffe2a5'; TABBY='b25835'; BISCUIT='e57859'; EGG='fff4cc'
    for a in [-1,1]:
        x=a*.210
        pill((x,0,.183),(x,.041,.588),.119,.132,'816086')
        blob((x,-.096,.117),(.166,.230,.115),TABBY,rot=(0,0,.10*a))
        blob((x,-.115,.134),(.154,.214,.090),AMBER,rot=(0,0,.12*a),shine=.46)
        for k in [-1,0,1]:blob((x+k*.049,-.296,.157),(.041,.044,.041),CREAM,shine=.44)
    # Sculpted curving tail visible beside the apron silhouette.
    path([(.175,.147,.562),(.42,.180,.494),(.640,.207,.590),(.739,.219,.837),(.715,.188,.916)],.086,AMBER,shine=.43)
    path([(.622,.209,.576),(.709,.222,.712),(.738,.222,.813)],.065,CREAM)
    blob((.711,.204,.893),(.086,.078,.100),TABBY,rot=(0,-.36,0))
    lathe([(.438,.290,.193),(.461,.325,.218),(.616,.345,.240),(.775,.333,.233),(1.042,.27,.186),(1.094,.138,.153)],EGG,y=.045)
    lathe([(.438,.294,.202),(.459,.331,.222),(.633,.350,.243),(.702,.335,.242)],BISCUIT,y=.045)
    blob((.029,-.183,.724),(.203,.035,.174),BISCUIT,shine=.51)
    for s in [-1,1]: path([(s*.204,-.113,1.002),(s*.156,-.158,.897),(s*.138,-.206,.797)],.031,BISCUIT)
    path([(-.060,-.217,.712),(-.042,-.229,.678),(.03,-.232,.667),(.098,-.218,.714)],.012,'ffc698')
    sleeve((-.215,.012,1.016),(-.428,-.061,.862),(-.428,-.127,.735),.114,EGG)
    blob((-.432,-.143,.68),(.103,.081,.096),AMBER)
    sleeve((.215,.012,1.014),(.436,-.084,.860),(.403,-.220,.772),.114,EGG)
    blob((.410,-.229,.722),(.103,.079,.086),AMBER)
    # Bakery prop is fully gripped; diagonal slashes are recessed beneath a soft crust highlight.
    blob((.428,-.284,.788),(.107,.088,.239),'ae5e28',rot=(.16,-.36,.02),shine=.4)
    for x,z in [(.397,.892),(.421,.825),(.448,.762)]:
        path([(x-.051,-.355,z+.03),(x,-.375,z+.015),(x+.048,-.342,z+.013)],.014,'f5ad53')
    blob((.449,-.360,.743),(.078,.030,.052),AMBER,rot=(0,-.14,0))
    blob((-.012,.004,1.191),(.181,.16,.183),AMBER)
    for s in [-1,1]:
        blob((s*.329,-.012,1.826),(.137,.139,.219),AMBER,rot=(0,-.53*s,0))
        blob((s*.342,-.105,1.853),(.086,.047,.144),'f8ab80',rot=(0,-.50*s,0))
    blob((-.015,-.052,1.527),(.461,.330,.351),AMBER,rot=(0,-.064,0),shine=.44)
    for s in [-1,1]:
        x=s*.186
        path([(x-.061,-.340,1.538),(x,-.377,1.576),(x+.060,-.350,1.548)],.023,DARK)
        for zz in (1.528,1.591):
            path([(s*.424,-.212,zz), (s*.391,-.264,zz-.014),(s*.344,-.299,zz-.020)],.021,TABBY)
        blob((s*.082,-.347,1.439),(.134,.063,.082),CREAM,shine=.52)
        for k in range(3):blob((s*(.110+.037*k),-.407+k*.009,1.44-.009*k),(.011,.008,.009),TABBY)
        path([(s*.212,-.401,1.435),(s*.313,-.401,1.448),(s*.438,-.340,1.477)],.009,EGG)
    for j in [-1,0,1]:
        x=j*.118
        path([(x*1.13,-.249,1.779),(x,-.308,1.731),(x*.85,-.327,1.698)],.026,TABBY)
    blob((0,-.395,1.477),(.050,.035,.037),'c75a50',rot=(0,0,.11),shine=.34)
    path([(-.065,-.407,1.416),(-.037,-.417,1.399),(0,-.409,1.433),(.037,-.417,1.399),(.073,-.403,1.418)],.012,'6f423b')
    # Off-center miniature baker toque leaves both ear silhouettes unmistakable.
    blob((-.078,.020,1.902),(.221,.168,.118),EGG,rot=(0,.20,0),shine=.51)
    for k in range(5):
        a=k*pi*2/5
        blob((-.097+.112*cos(a),.020+.089*sin(a),1.99+.02*cos(a)),(.131,.115,.105),EGG,shine=.53)

def look(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,coord,w,color,size,aim):
    bpy.ops.object.light_add(type='AREA',location=coord)
    o=bpy.context.object;o.name=name;o.data.energy=w;o.data.shape='DISK';o.data.size=size;o.data.color=col(color);look(o,aim)
def render(which):
    bpy.ops.wm.read_factory_settings(use_empty=True);MAT.clear()
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=84;sc.cycles.use_denoising=False
    sc.world=bpy.data.worlds.new('alley blue bounce');sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.56,.72,.94,1)
    sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.28
    sc.view_settings.view_transform='Standard';sc.view_settings.exposure=0.
    sc.render.film_transparent=True;sc.render.resolution_x=500;sc.render.resolution_y=580;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add(location=(.29,-8.2,3.7));cam=bpy.context.object
    cam.data.type='ORTHO';cam.data.ortho_scale=3.44;look(cam,(.43,0,1.562));sc.camera=cam
    aim=(.19,-.08,1.67)
    area('Warm key',(-3.8,-5.2,6.8),490,'fff1d5',4.8,aim)
    area('Cool ground bounce',(3.9,-2.2,3.4),128,'c3e9ff',3.7,aim)
    area('Canopy sun',(1.8,3.0,4.8),400,'ffe7c3',2.9,aim)
    if which=='a':
        frog()
    else:
        sc.render.resolution_x=360;sc.render.resolution_y=420
        cam.location=(.11,-7.72,2.99);cam.data.ortho_scale=2.33;look(cam,(.035,0,1.10))
        {'frog':lambda:frog(False),'duck':duck,'cat':cat}[which]()
    with tempfile.TemporaryDirectory() as d:
        pic=Path(d)/'sprite.png'
        sc.render.filepath=str(pic);bpy.ops.render.render(write_still=True)
        out=OUT/{'a':'v5-hero.webp','frog':'v5-patron-0.webp','duck':'v5-patron-1.webp','cat':'v5-patron-2.webp'}[which]
        if shutil.which('cwebp'):subprocess.run(['cwebp','-quiet','-q','92','-m','6',str(pic),'-o',str(out)],check=True)
        else:subprocess.run(['convert',str(pic),'-define','webp:method=6','-quality','92',str(out)],check=True)
        print('CREATED',out,flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ('a','frog','duck','cat')
    for which in args:render(which)
