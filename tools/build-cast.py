"""Make Mưa Tới!'s seven original miniature, prelit citizens.
Run in project: blender -b -t 4 -P tools/build-cast.py [-- 0 1 ... hero].
The WebP sprites share an orthographic lens and baseline; no source artwork needed.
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
SKINS=['e9a77f','cc895e','d89a74','f2b587','cf9267','d3946e','e4ab85']
HAIRS=['50312e','36282c','50302e','673d30','232436','9caba8','63505b']
def person(i, hero=False):
    skinC=SKINS[i]; hair=HAIRS[i]; dark='332634'; blush=['f39b8b','d87c6c','e88470','f89e89','d98473','d88f78','ea9b91'][i]
    cloth=['f5b927','8471c9','14aa92','fcf0cc','279cb3','69bca0','eb766e'][i]
    seam=['ef7d20','584591','007f78','d8c488','157487','3c8d71','ae485a'][i]
    leg=['577e83','243c51','334b62','7a5446','303d6a','4a5d6c','2c505e'][i]
    shoe=['56ac78','8f5d41','d67b41','f3bf66','f5dcbb','765849','ffe2ba'][i]
    # Soft slouch, contrasting stitched outsoles and an unobstructed shared ground line.
    for j,x in enumerate([-.205,.20]):
        s=2*j-1
        pill((x,0,.18),(x+s*.017,.035,.68),.138,.149,leg)
        if i==0:bead(x,-.016,.245,.153,.173,.175,shoe);ring(.337,.148,.156,-.007,.015,'c2df76',x)
        bead(x,-.098,.087,.16,.237,.071,'664c4f',rot=(0,0,s*.08))
        bead(x,-.117,.134,.164,.238,.102,shoe,rot=(0,0,s*.08))
        if i in [2,4,6]:
            for d in [0,.059]:
                path([(x-.065,-.308+d,.181+d*.19),(x,-.32+d,.193+d*.25),(x+.061,-.307+d,.182+d*.16)],.012,'fff0d0')
        if i==1:bead(x+s*.02,-.27,.190,.043,.036,.025,'d9b252')
    lathe([(.49,.277,.20),(.50,.33,.22),(.54,.36,.232),(.7,.365,.247),(.87,.36,.241),(1.015,.34,.219),(1.10,.28,.19),(1.14,.193,.167)],cloth)
    if i in [0,1,6]:
        ring(.555,.352,.226,0,.019,seam)
        path([(.015,-.210,1.07),(.016,-.246,.86),(.018,-.241,.64),(.019,-.226,.535)],.011,seam)
    if i in [0,1,5,6]:
        for z in [.91,.79,.67]: button(.033,-.252,z,'fff3b7' if i!=6 else '713e59')
    # Arms modeled in two segments; mitts have separately sculpted thumbs.
    poses=[
       [(-.42,-.14,.7),(.486,-.21,1.023)],
       [(-.43,-.15,.73),(.34,-.29,.85)],
       [(-.45,-.1,.73),(.43,-.24,1.0)],
       [(-.44,-.18,.72),(.37,-.29,.84)],
       [(-.40,-.17,.72),(.42,-.21,.81)],
       [(-.37,-.22,.83),(.44,-.11,.63)],
       [(-.38,-.25,.84),(.46,-.18,.86)]
    ]
    for j,hand in enumerate([(-.55,-.239,1.33),(.465,-.285,1.32)] if hero else poses[i]):
        s=2*j-1; x,y,z=hand;el=(s*.427,-.033,.833 if z>.77 else .81)
        pill((s*.276,.013,1.018),el,.123,.125,cloth);pill(el,hand,.105,.106,cloth)
        wrist=Vector(hand)*.83+Vector(el)*.17
        bead(*wrist,.100,.097,.088,seam)
        bead(x,y-.022,z-.011,.087,.084,.091,skinC)
        bead(x-s*.057,y-.061,z+.015,.040,.049,.060,skinC,rot=(0,s*-.40,0))
        if hero and j==0:
            # The raincoat hem and hand turn away from the shaft; open palm reads as a wave.
            for k in range(4):
                x=-.624+k*.035; z=1.373+(.034 if k in (1,2) else 0)
                pill((x+.022,-.270,1.325),(x,-.293,z+.067),.021,.028,skinC)
        elif hero:
            for k in range(3):
                z=1.344-k*.034
                path([(.516,-.337,z+.007),(.534,-.363,z),(.510,-.406,z),(.484,-.409,z-.005)],.019,skinC)
    bead(0,.008,1.154,.148,.14,.172,skinC)
    # Stable broad head, little ears and nose, inset polished bead eyes, hand-piped brows.
    if i==0:
        bead(0,.045,1.653,.561,.39,.540,'eb9c1b')
    bead(0,.084,1.69,.539,.379,.493,hair)
    bead(0,-.019,1.607,.506,.375,.447,skinC)
    for s in [-1,1]:
        bead(.491*s,-.024,1.583,.089,.082,.123,skinC)
        bead(.532*s,-.079,1.578,.037,.030,.067,blush)
    for s in [-1,1]:
        # surface moves away near cheek and eye outer rim; no flat decals.
        x=.194*s
        if i in (1,3):
            path([(x-.053,-.364,1.596),(x,-.374,1.637),(x+.052,-.355,1.606)],.018,dark)
        else:
            bead(x,-.359,1.617,.046,.029,.061,dark,shine=.15)
            bead(x-.013,-.385,1.64,.0135,.007,.016,'fff6df',shine=.21)
        path([(x-.065,-.32,1.748-.011*s),(x,-.345,1.767),(x+.061,-.322,1.752+.009*s)],.022,hair)
        bead(.297*s,-.305,1.501,.082,.017,.040,blush,rot=(0,0,.49*s),shine=.55)
    bead(.008,-.400,1.557,.053,.050,.047,skinC,shine=.43)
    path([(-.078,-.360,1.468),(-.035,-.379,1.440),(.014,-.382,1.437),(.072,-.36,1.464)],.0108,'803e3e')
    if i in [0,3]:
        for s in [-1,1]:
            for j in range(3):bead(s*(.255+.029*j),-.339+.019*j,1.515+.014*(j%2),.009,.007,.010,'ae6655')
    # A scalp cap stopping along the forehead, then actual modelled fringe locks.
    if i not in [0,1,3,6]:
        bead(0,.015,1.907,.506,.365,.255,hair)
    for k in range(4):
        x=-.335+k*.168
        bead(x,-.249+.021*abs(k-1.4),1.862+(.018 if k==2 else 0),.143,.078,.108 if i not in (0,5) else .086,hair,rot=(.10,.44 if i not in (5,1) else -.24,0))
    if i==0: # A rubber yellow frog hood with separate eye-buttons and a face opening rim.
        lathe([(1.88,.535,.36),(1.92,.552,.398),(2.00,.512,.374),(2.10,.409,.30),(2.18,.229,.18),(2.20,.065,.051)],'ffbf2d',y=.025)
        path([(-.502,-.16,1.533),(-.492,-.246,1.778),(-.355,-.331,1.911),(0,-.385,1.960),(.356,-.333,1.912),(.494,-.235,1.776),(.504,-.153,1.53)],.043,'ffd862')
        for s in [-1,1]:
            bead(s*.302,-.041,2.14,.118,.108,.125,'f8bb28')
            bead(s*.307,-.128,2.158,.073,.049,.071,'fff1cc')
            bead(s*.307,-.165,2.163,.035,.020,.039,'494441')
        for s in [-1,1]:path([(s*.183,-.17,1.16),(s*.118,-.227,1.02),(s*.107,-.255,.904)],.021,'ffe69a')
        bead(-.18,-.22,.697,.083,.026,.069,'ef8a23')
    if i==1: # straw non la: rolled welt, woven circumferential threads, radial ribs, chin silk
        plait(-.445,-.027,1.571,hair)
        plait(.441,-.021,1.568,hair)
        lathe([(1.855,.705,.506),(1.875,.728,.518),(1.90,.715,.512),(2.031,.519,.369),(2.15,.338,.244),(2.258,.173,.126),(2.348,.026,.02)],'f6cf86')
        ring(1.876,.724,.519,0,.018,'b8864b')
        for z in [1.929,1.969,2.011,2.055,2.101,2.15,2.198,2.244]:
            f=(2.36-z)/.486;ring(z,.726*f,.52*f,0,.0048,'d8a65e')
        for j in range(14):
            a=j*2*pi/14
            path([(.70*cos(a),.502*sin(a),1.90),(.371*cos(a),.265*sin(a),2.126),(.044*cos(a),.030*sin(a),2.335)],.004,'e5b879')
        for s in [-1,1]:path([(s*.506,-.157,1.84),(s*.505,-.19,1.646),(s*.46,-.2,1.415),(s*.34,-.17,1.30)],.025,'bd5794')
        # silhouette-defining striped cloth scarf on the áo bà ba
        for s in [-1,1]:
            pill((.18*s,-.12,1.105),(.055*s,-.225,.94),.052,.030,'f6a863')
        bead(-.118,-.224,.919,.059,.027,.137,'f6a863',rot=(0,-.30,0))
    if i==2:
        lathe([(1.91,.515,.362),(1.94,.52,.373),(2.007,.495,.363),(2.113,.430,.317),(2.177,.267,.209),(2.195,.062,.050)],'16ad97')
        bead(0,-.294,1.93,.471,.268,.044,'137c79',rot=(.11,.031,0))
        bead(0,-.355,2.009,.099,.021,.060,'ffdf83')
        path([(-.056,-.377,1.997),(-.013,-.385,2.032),(.044,-.374,2.015)],.014,'198f82')
        path([(-.29,-.103,1.09),(-.20,-.226,.99),(0,-.269,.842),(.245,-.21,.663),(.34,-.14,.575)],.042,'f4bc70')
        bead(.291,-.179,.644,.153,.076,.106,'c77b48',rot=(0,-.24,0))
        for s in [-1,1]:pill((s*.229,-.15,1.073),(s*.079,-.222,.99),.046,.031,'d2ead2')
    if i==3:
        # Split baker's toque with cloth cuff and apron bib.
        lathe([(1.895,.478,.318),(1.91,.506,.359),(2.06,.465,.345),(2.084,.43,.31)],'fff0d0')
        for j in range(6):
            a=j*2*pi/6;bead(cos(a)*.257,sin(a)*.144+.02,2.122,.239,.190,.153,'fff5db',rot=(0,-cos(a)*.24,0))
        bead(0,.01,2.19,.234,.161,.116,'fff6e3')
        for s in [-1,1]:pill((s*.22,-.13,1.105),(s*.161,-.223,.82),.038,.025,'f7ac73')
        # One cloth panel wrapping the belly; no coplanar intersection with the shirt.
        rr=[(.531,.232),(.547,.259),(.570,.265),(.718,.258),(.760,.218),(.792,.170),(.932,.163),(.944,.148)]
        vv=[]; ff=[]
        for iz,(z,w) in enumerate(rr):
            for j in range(15):
                x=w*(j/7-1); y=-.253*(1-(x/.37)**2)**.5-.018
                vv.append((x,y,z))
                if iz and j:
                    a=iz*15+j;ff.append((a-16,a-15,a,a-1))
        mesh=bpy.data.meshes.new('apron cloth');mesh.from_pydata(vv,[],ff);mesh.update()
        apron=bpy.data.objects.new('linen apron',mesh);bpy.context.collection.objects.link(apron);skin(apron,'e89162',.54)
        so=apron.modifiers.new('selvedge','SOLIDIFY');so.thickness=.009
        bv=apron.modifiers.new('tailored edge','BEVEL');bv.width=.005;bv.segments=3
        path([(-.082,-.27,.735),(-.066,-.274,.692),(0,-.276,.681),(.07,-.272,.692),(.084,-.268,.735)],.007,'ffd6a6')
        for s in [-1,1]:bead(s*.451,-.04,1.855,.11,.11,.107,hair)
        # A scoring of bread creases follows the diagonal of the baguette.
        baguette=bead(.405,-.266,.867,.092,.090,.205,'c97632',rot=(.18,-.31,.04))
        for x,z in [( .417,.820),(.397,.873),(.379,.926)]:
            path([(x-.044,-.340,z+.006),(x-.010,-.350,z+.023),(x+.036,-.333,z+.039)],.012,'f4b86e')
    if i==4: # hair swoop, oversized acetate lenses, school neckerchief.
        for j in range(4):
            bead(-.24+j*.115,-.227,1.944+j*.006,.128,.11,.162,hair,rot=(.04,.65,0))
        for s in [-1,1]:
            ellipse(s*.208,-.385,1.618,.143,.103,.018,'424359')
            path([(s*.345,-.367,1.65),(s*.443,-.264,1.66),(s*.494,-.087,1.65)],.019,'424359')
        path([(-.066,-.394,1.632),(0,-.407,1.65),(.066,-.394,1.632)],.018,'424359')
        for s in [-1,1]:pill((s*.237,-.139,1.073),(s*.047,-.223,.956),.051,.031,'fff0ca')
        bead(.019,-.24,.926,.047,.028,.095,'ec655b',rot=(0,.16,0))
        for s in [-1,1]:
            path([(s*.27,-.088,1.071),(s*.294,-.194,1.006),(s*.318,-.195,.895),(s*.328,-.159,.786)],.026,'efb763')
        bead(.35,-.169,.782,.115,.054,.132,'d49462',rot=(0,.21,0))
    if i==5:
        bead(0,.033,1.908,.49,.35,.214,hair)
        for j in range(5):
            bead(-.38+.163*j,-.213,1.905+sin(j*.85)*.096,.13,.097,.11,'c4c7b1',rot=(0,.52,0))
        for s in [-1,1]:
            ellipse(s*.198,-.383,1.576,.125,.082,.014,'996e49')
            path([(s*.328,-.37,1.61),(s*.426,-.272,1.642),(s*.50,-.096,1.651)],.016,'996e49')
            bead(s*.063,-.382,1.487,.077,.028,.031,'b7b3a4',rot=(0,s*.31,0))
        path([(-.071,-.39,1.60),(0,-.407,1.62),(.071,-.39,1.60)],.015,'996e49')
        for s in [-1,1]:
            pill((s*.27,-.148,1.067),(s*.068,-.209,1.008),.052,.035,'eee0b6')
        bead(.183,-.209,.815,.087,.033,.065,'529d83')
        # Grandpa leans on his tiny cane; crook curves under his closed fist.
        path([(.443,-.104,.637),(.496,-.119,.665),(.523,-.121,.623),(.498,-.116,.305),(.476,-.111,.061)],.022,'9b694b')
        bead(.474,-.111,.058,.027,.026,.031,'53474c')
    if i==6: # two-tone pudding-bowl scooter helmet with racing cream stripe.
        lathe([(1.867,.512,.354),(1.893,.555,.397),(1.998,.544,.392),(2.099,.464,.348),(2.17,.343,.266),(2.21,.19,.15),(2.229,.021,.017)],'f28288')
        ring(1.89,.549,.39,0,.024,'863f5c')
        path([(.03,-.397,1.91),(.036,-.378,2.02),(.032,-.285,2.151),(.017,-.103,2.218),(.006,.14,2.208)],.029,'ffe2a0')
        for s in [-1,1]:
            bead(s*.487,.02,1.73,.094,.125,.143,'874765')
            bead(s*.529,-.079,1.721,.049,.024,.057,'ffdfa3')
        bead(-.433,.057,1.373,.144,.124,.151,hair)
        path([(-.26,-.115,1.086),(-.141,-.206,.997),(.097,-.223,1.008),(.234,-.146,1.081)],.065,'5c9997')
        pill((-.05,-.239,.998),(-.17,-.225,.865),.047,.031,'60a5a2')
    # Add little ear studs to the shopkeeper and scooter aunt.
    if i in (1,6):
        for s in [-1,1]:bead(s*.525,-.092,1.511,.029,.018,.032,'ffe19c')

def umbrella():
    """Eight fitted silk gores over a bent cane, with one separately shaped ferrule."""
    centre=Vector((.632,-.074,3.14))
    axis=Vector((.095,.134,.986)).normalized()
    sideways=Vector((axis.z,0,-axis.x)).normalized()
    forward=axis.cross(sideways)
    frontfoot=Vector((.501,-.381,1.31))
    top=centre+axis*.094
    # Warm cane with J curl below fist, black pivot and lacquered brass tip.
    path([(frontfoot.x-.22,frontfoot.y+.012,1.137),
          (frontfoot.x-.214,frontfoot.y-.006,1.042),
          (frontfoot.x-.067,frontfoot.y-.018,1.025),(frontfoot.x,frontfoot.y-.01,1.13),
          frontfoot,(.507,-.372,1.46)],.033,'b87530',shine=.29,n="shaped bamboo grip")
    pill((.513,-.373,1.429),(.632,-.076,3.131),.017,.017,'593848',shine=.32)
    pill((.630,-.076,3.108),top,.026,.025,'df9467',shine=.27)
    bead(*top,.035,.032,.036,'fde0a4',shine=.24)
    def point(u,r):
        a=2*pi*(.065+u/8.)
        seam=abs(cos(pi*u))
        reach=1.125*r*(.966+.034*seam)
        dome=-.487*r**1.86-.050*r**4*(1-seam)
        dome+=.044*sin(u*pi)**2*sin(r*pi)
        return centre+sideways*(reach*cos(a))+forward*(reach*sin(a))+axis*dome
    fold=['f35e74','dc4164','d93659','f45a70','df4161','ed5c72','f16878','e74a64']
    hem=['ffb2a0','f79790','ef8690','ffb49b','fa9487','ffaea1','ffbcaa','fa958f']
    for i in range(8):
        vs=[];fs=[]
        for j in range(17):
            for k in range(13):
                vs.append(point(i+k/12.,.002+.998*j/16.))
                if j and k:
                    a=j*13+k;fs.append((a-14,a-1,a,a-13))
        mesh=bpy.data.meshes.new(f'umbrella panel {i+1}');mesh.from_pydata(vs,[],fs);mesh.update()
        gore=bpy.data.objects.new(f'umbrella panel {i+1}',mesh);bpy.context.collection.objects.link(gore)
        skin(gore,fold[i],.44)
        thick=gore.modifiers.new('fabric edge','SOLIDIFY');thick.thickness=.012
        pts=[point(i+k/12.,1.) for k in range(13)]
        path(pts,.011,hem[i],n="piped fabric edge")
        path([point(i,r)+axis*.004 for r in (.06,.245,.49,.735,.89,1.)],.008,'cb3253',n="top seam")
        path([point(i,r)-axis*.037 for r in (.13,.39,.67,.87,1.)],.013,'925276',n="spring rib")
        tor=point(i,1.);bead(*tor,.028,.027,.022,'c84963',shine=.34,n="rib cap")
        path([centre-axis*.227, point(i,.61)-axis*.046],.010,'8a4f61',n="stretcher")
    bead(*(centre-axis*.228),.037,.033,.044,'d08667',shine=.33,n="runner")

def look(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(n,pos,strength,color,size):
    bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=n;o.data.energy=strength;o.data.shape='DISK';o.data.size=size;o.data.color=col(color);look(o,(0,0,1.25))
def setup():
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=84;sc.cycles.use_denoising=False
    sc.world=bpy.data.worlds.new('rainy sky studio');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.81,1,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.34
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.film_transparent=True
    sc.render.resolution_x=360;sc.render.resolution_y=440;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add(location=(.36,-7.8,2.89));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=2.54;look(cam,(0,0,1.163));sc.camera=cam
    lamp('high left soft box',(-3.6,-4.4,6.8),600,'fff1cc',4.1)
    lamp('sky bounce',(3.7,-2.1,3.4),265,'ccedff',3.4)
    lamp('late sun rim',(1.8,2.8,4.1),430,'ffe8ae',3)
    return sc
def main():
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [*map(str,range(7)), 'hero']
    for item in ids:
        hero=item=='hero'
        i=0 if hero else int(item)
        bpy.ops.wm.read_factory_settings(use_empty=True);MAT.clear()
        sc=setup();person(i,hero)
        if hero:
            umbrella()
            sc.cycles.samples=112
            sc.render.resolution_x=500;sc.render.resolution_y=600
            cam=sc.camera
            cam.location=(.32,-8.8,4.52);cam.data.ortho_scale=3.49;look(cam,(.45,0,1.622))
        with tempfile.TemporaryDirectory() as d:
            pic=Path(d)/'sprite.png';sc.render.filepath=str(pic);bpy.ops.render.render(write_still=True)
            dest=str(OUT/('v4-hero.webp' if hero else f'v4-patron-{i}.webp'))
            exe=shutil.which('cwebp')
            if exe:subprocess.run([exe,'-quiet','-q','91','-alpha_q','98','-m','5',str(pic),'-o',dest],check=True)
            else:subprocess.run(['convert',str(pic),'-define','webp:method=5','-quality','91',dest],check=True)
            print('CREATED',dest,flush=True)
main()
