"""Loft and sculpt the four original V5 neighborhood toys; includes whole mesh, rig-less pose, lighting & framing.
Run: blender -b -t 4 --python-exit-code 1 -P tools/build-neighbors-v5.py
Option after --: list indices 3 4 5 6. No input asset files (shared authoring helper only).
"""
import importlib.util, sys, bpy, math, subprocess,tempfile
from pathlib import Path
from mathutils import Vector
from math import cos,sin,pi
helper=Path(__file__).with_name('build-cast-v5.py')
spec=importlib.util.spec_from_file_location('stool',helper); cast=importlib.util.module_from_spec(spec);spec.loader.exec_module(cast)
bead,pill,path,lathe,area,look,ring=cast.bead,cast.pill,cast.path,cast.lathe,cast.area,cast.look,cast.ring
dark='252438';paper='fff4de'
def patch(x,y,z,w,h,color):
    return bead(x,y,z,w,.026,h,color,shine=.48)
def eye(x,y,z,w=.058,type='bean'):
    # Simple printed pupils, slightly asymmetrical offset and single highlight.
    if type=='sleep':
        return path([(x-w,y,z-.012),(x-w*.25,y-.012,z+.029),(x+w*.25,y-.010,z+.026),(x+w,y,z-.018)],.012,dark)
    bead(x,y,z,w,.025,w*1.25,dark,rot=(0,-.10,0),shine=.38)
    bead(x-.016,y-.026,z+.021,w*.27,.006,w*.31,paper,shine=.40)
def smile(x,y,z,w=.116):
    path([(x-w,y+.026,z+.025),(x-w*.47,y-.014,z-.017),(x+w*.21,y-.019,z-.023),(x+w,y+.021,z+.031)],.013,'5c343b')
def boot(x,y,z,w,color,sole,rot):
    bead(x,y,z+.052,w*1.08,.162,.052,sole,rot=(0,0,rot))
    bead(x,y+.013,z+.107,w,.150,.085,color,rot=(0,0,rot),shine=.27)
def ellipse(x,y,z,w,h,r,color):
    path([(x+w*cos(i*pi/16),y+.010*cos(i*pi/16),z+h*sin(i*pi/16)) for i in range(32)],r,color,True)
def apron(h,trim='fff4de',x=0,base=.63,w=.241):
    path([(x-w,-.131,base+.18),(x-w,-.190,base-.05),(x,-.23,base-.092),(x+w,-.153,base-.05),(x+w,-.135,base+.18)],.018,trim)
    patch(x,-.205,base+.028,w,.139,h)
def lop_bunny():
    # Sloping brown paper cone with concentric woven ribs; one drooping ear is free.
    fur='e7c3a3'; lilac='9560d9'; hem='5c3f9a'
    bead(-.01,.02,1.455,.44,.348,.401,fur,rot=(0,-.08,0))
    bulb=[(1.690,.61,.459),(1.707,.618,.467),(1.729,.610,.462),(1.858,.43,.337),(2.044,.177,.138),(2.131,.014,.013)]
    touch_y=.049
    lathe(bulb,'f1be64',y=touch_y,x=.084,n=88,label='woven nón lá')
    for z,a,b in [(1.712,.615,.465),(1.750,.571,.435),(1.797,.509,.387),(1.849,.441,.337),(1.909,.354,.272),(1.974,.261,.198),(2.038,.171,.134),(2.092,.076,.067)]:
        ring(z,a,b,touch_y,.009,'ffd886',.084)
    for i in range(37):
        t=i*2*pi/37
        path([(.084+rx*cos(t),touch_y+ry*sin(t),z+.004) for z,rx,ry in bulb[1:]],.0028,'db994f')
    pill((-.376,.044,1.65),(-.569,.020,1.294),.158,.104,fur)
    pill((-.415,-.022,1.602),(-.553,-.028,1.309),.083,.034,'f393a0')
    pill((.336,.040,1.624),(.49,.075,1.525),.123,.092,fur)
    path([(-.296,-.267,1.61),(-.350,-.315,1.432),(-.304,-.319,1.248)],.019,'ec718e')
    patch(.056,-.320,1.379,.277,.166,'ffe3bc')
    eye(-.145,-.323,1.500,.062,'sleep');eye(.164,-.344,1.489,.051)
    patch(-.240,-.328,1.403,.057,.028,'ff918d');patch(.268,-.324,1.399,.058,.029,'ff918d')
    bead(.020,-.367,1.421,.046,.025,.030,'ae685f');smile(.035,-.361,1.329,.086)
    lathe([(.46,.292,.168),(.48,.324,.183),(.63,.314,.174),(.89,.250,.151),(1.04,.215,.141),(1.10,.155,.126)],lilac)
    for i in range(3):
        bead(.036,-.160,.919-i*.101,.029,.016,.032,'ffca48')
    path([(-.188,-.122,1.035),(-.075,-.180,.965),(.02,-.178,.971),(.105,-.17,.975),(.216,-.11,1.035)],.026,'c4a1f1')
    pill((-.169,.0,.552),(-.213,-.050,.180),.092,.090,hem)
    pill((.18,.034,.548),(.239,.056,.180),.097,.097,hem)
    boot(-.213,-.087,.014,.125,'6d438f','533168',-.12)
    boot(.241,.022,.010,.126,'8450ad','533168',.16)
    pill((-.22,.022,.956),(-.415,-.030,.786),.091,.099,lilac)
    pill((-.415,-.025,.79),(-.434,-.162,.726),.085,.087,lilac)
    bead(-.432,-.201,.697,.086,.069,.077,fur)
    pill((.209,.017,.956),(.387,-.010,.845),.092,.090,lilac)
    pill((.387,-.010,.85),(.467,-.13,.981),.078,.079,lilac)
    bead(.465,-.155,1.003,.083,.070,.076,fur)
    # Roadside-shop bag with shadowed leather stitch.
    path([(.194,-.099,1.024),(.010,-.196,.887),(-.207,-.170,.679)],.024,'be824b')
    bead(-.300,-.085,.626,.182,.112,.158,'df9d4f',rot=(0,.113,0))
    path([(-.412,-.164,.652),(-.311,-.203,.630),(-.184,-.162,.66)],.012,'ffcf77')
def puppy():
    fur='d48660';ear='7d4139';cream='ffdeb2';poncho='f05036';inner='bf372b'
    # Coat spreads outward like a small rain poncho, not a generic cylinder.
    lathe([(.478,.366,.209),(.495,.391,.229),(.565,.385,.224),(.742,.338,.202),(.931,.285,.175),(1.07,.181,.135)],poncho,label='hooded rain cape')
    ring(.511,.379,.227,.0,.021,'ff8661')
    pill((-.171,-.012,.498),(-.242,-.067,.199),.093,.088,'586076')
    pill((.146,.041,.485),(.174,.053,.172),.094,.089,'586076')
    boot(-.240,-.098,.020,.125,'1c9c93','167b7b',-.24)
    boot(.174,.011,.011,.127,'1c9c93','167b7b',.17)
    bead(-.046,.038,1.348,.417,.312,.368,fur,rot=(0,.10,0))
    pill((-.338,.051,1.553),(-.503,.048,1.253),.150,.138,ear)
    pill((.284,.065,1.574),(.450,.064,1.182),.146,.134,ear)
    patch(-.483,-.060,1.348,.083,.138,'b9775e')
    patch(.435,-.053,1.325,.090,.147,'b9775e')
    patch(-.158,-.298,1.435,.106,.122,'e3a071')
    eye(-.151,-.332,1.427,.050);eye(.144,-.326,1.433,.046)
    bead(-.009,-.274,1.254,.260,.178,.153,cream)
    bead(-.025,-.440,1.329,.080,.043,.054,dark,shine=.32)
    path([(-.024,-.447,1.313),(-.021,-.451,1.263),(-.059,-.428,1.232),(-.134,-.405,1.250)],.011,'5a3c3b')
    path([(-.021,-.447,1.263),(.027,-.429,1.236),(.126,-.404,1.259)],.011,'5a3c3b')
    patch(-.197,-.398,1.260,.055,.027,'f28b71');patch(.167,-.405,1.268,.050,.027,'f28b71')
    bead(.001,.075,1.081,.29,.204,.149,inner)
    path([(-.182,-.112,1.032),(-.083,-.168,.969),(.089,-.15,.985),(.193,-.081,1.04)],.039,'ff8b5b')
    pill((-.262,.011,.926),(-.413,-.092,.686),.096,.085,poncho)
    bead(-.443,-.151,.661,.083,.063,.080,fur)
    pill((.234,.030,.933),(.415,-.088,.742),.101,.100,poncho)
    bead(.426,-.139,.716,.090,.065,.079,fur)
    # Rolled parcel under elbow with two contrasting paper ties.
    pill((.340,-.112,.601),(.490,-.132,.936),.078,.083,'fff0c5')
    pill((.390,-.104,.712),(.405,-.104,.746),.090,.093,'557ec4')
    pill((.439,-.110,.801),(.451,-.111,.832),.085,.087,'dc6c43')
    path([(.359,.118,.640),(.530,.170,.610),(.622,.126,.721)],.087,ear)
    bead(.623,.126,.725,.084,.087,.090,ear)
def otter():
    h='a36b58';cream='f8ce97';visor='0d666f';rain='44ca9c'
    lathe([(.408,.271,.181),(.443,.303,.201),(.631,.312,.203),(.780,.296,.191),(.980,.199,.142),(1.04,.131,.111)],rain,x=.019,label='zip-up river jacket')
    path([(.022,-.192,.493),(.026,-.190,.708),(.039,-.171,.923)],.012,'14766e')
    for x,rot,y in [(-.161,-.17,-.12),(.191,.18,.02)]:
        pill((x,y+.036,.509),(x,y,.19),.117,.095,'2a697e')
        boot(x,y,.01,.124,'ffc139','cc8121',rot)
    bead(.005,.029,1.367,.394,.318,.390,h,rot=(0,.08,0))
    bead(-.339,.020,1.553,.108,.094,.108,h);bead(.320,.058,1.581,.110,.095,.103,h)
    bead(.002,-.274,1.276,.263,.128,.209,cream,rot=(0,.04,0))
    eye(-.121,-.312,1.431,.052);eye(.169,-.301,1.448,.050)
    bead(.014,-.405,1.348,.064,.027,.044,dark,shine=.26);smile(.043,-.396,1.238,.100)
    for x,g in [(-.182,-1),(.178,1)]:
        for k in range(2):
            z=1.256-k*.048
            path([(x,-.369,z),(x+g*.091,-.382,z+.013),(x+g*.135,-.352,z+.022)],.006,'9b664d')
    # The two-tone shell lip, stitching and chin strap encode scooter rider at small scale.
    lathe([(1.595,.401,.359),(1.611,.435,.392),(1.651,.447,.398),(1.792,.424,.364),(1.911,.336,.294),(2.008,.180,.181),(2.040,.029,.030)],'2cc2e8',x=.014,y=.052,label='gloss scooter helmet')
    ring(1.614,.432,.389,.053,.028,visor,.014)
    for x in [-.041,.064]:
        path([(x,-.318,1.71),(x,-.205,1.908),(x,.032,2.039),(x,.270,1.953)],.013,'e2ffe0')
    path([(.358,-.082,1.604),(.340,-.180,1.437),(.291,-.236,1.300),(.215,-.285,1.205)],.020,'32354b')
    pill((-.237,.031,.900),(-.372,-.044,.689),.095,.089,rain);bead(-.386,-.104,.653,.093,.075,.090,h)
    pill((.231,.027,.916),(.390,-.059,.831),.108,.097,rain);pill((.39,-.054,.83),(.452,-.196,.978),.090,.084,rain);bead(.462,-.232,1.019,.084,.075,.083,h)
    path([(.179,.176,.674),(.377,.294,.536),(.547,.288,.637),(.593,.265,.718)],.102,h)
    bead(.594,.262,.723,.102,.103,.110,h)
def sparrow():
    chest='f0a970';wing='b8674f';ink='73514a';blue='4c69d5'
    bead(.023,.033,.775,.337,.278,.397,wing,rot=(0,.06,0))
    bead(.009,-.190,.774,.259,.152,.292,chest)
    # Swept feather crest and two independent wings give a bird, not a human template.
    bead(.026,.036,1.387,.405,.321,.359,ink,rot=(0,.077,0))
    for n in range(3):
        pill((-.118+n*.09,.041,1.626),(-.243+n*.100,.094,1.858-n*.054),.070,.055,ink)
    bead(.036,-.211,1.329,.338,.158,.243,'ffe3a9')
    eye(-.116,-.350,1.403,.047);eye(.154,-.351,1.405,.046)
    for x in [-.123,.145]:
        ellipse(x,-.380,1.407,.110,.088,.016,'383051')
    path([(-.016,-.387,1.435),(.014,-.397,1.448),(.046,-.389,1.435)],.015,'383051')
    bead(.021,-.387,1.285,.080,.101,.055,'f7a71e',rot=(0,.019,0))
    path([(-.032,-.459,1.278),(.019,-.486,1.275),(.071,-.455,1.281)],.008,'bd662a')
    patch(-.225,-.342,1.277,.050,.024,'fa957b');patch(.248,-.346,1.284,.049,.024,'fa957b')
    for x in [-.089,.106]:
        bead(x,-.31,1.056,.096,.051,.062,blue,rot=(0,-.16 if x<0 else .23,0))
    bead(.014,-.363,1.063,.041,.036,.046,'6486f6')
    # Raised wing & tipped tail.
    bead(-.302,-.051,.889,.145,.141,.267,wing,rot=(0,-.73,0))
    for a in range(3):
        pill((-.331-a*.024,-.077,.916),(-.489-a*.028,-.090,1.047+a*.057),.059,.067,wing)
    bead(.334,-.007,.743,.139,.133,.274,wing,rot=(0,.34,0))
    for a in range(3):
        pill((.157,.203,.615),(.391+a*.042,.351,.726-a*.048),.089,.084,ink)
    for x,y in [(-.140,-.083),(.162,.020)]:
        pill((x,y+.027,.402),(x,y,.194),.067,.067,'db842e')
        bead(x,y-.021,.115,.121,.142,.078,'ec922d')
        for dx in [-.068,0,.068]:
            bead(x+dx,y-.137,.087,.045,.076,.051,'ffb84d')
    # Folded reusable market bag under wing.
    patch(.370,-.141,.585,.123,.177,'77c45b')
    ellipse(.363,-.141,.765,.055,.077,.017,'519845')
    path([(.29,-.168,.593),(.357,-.176,.561),(.435,-.146,.598)],.011,'b7e382')
def render(index):
    bpy.ops.wm.read_factory_settings(use_empty=True);cast.MAT.clear()
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.samples=80;scene.cycles.use_denoising=False
    scene.render.film_transparent=True
    scene.render.resolution_x=360;scene.render.resolution_y=440;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('Cool alley bounce');scene.world.use_nodes=True;node=scene.world.node_tree.nodes['Background'];node.inputs[0].default_value=(.56,.72,.94,1);node.inputs[1].default_value=.28
    bpy.ops.object.camera_add(location=(.145,-7.4,2.54));camera=bpy.context.object
    camera.data.type='ORTHO';camera.data.ortho_scale=2.36;look(camera,(.017,0,1.056));scene.camera=camera
    aim=(.054,-.067,1.04)
    area('Warm sun',(-3.8,-5.2,6.8),470,'fff1d5',4.8,aim)
    area('Cool bounce',(3.9,-2.2,3.4),116,'d7efff',3.7,aim)
    area('Soft rim',(1.8,3.0,4.8),339,'ffe7c3',2.9,aim)
    {3:lop_bunny,4:puppy,5:otter,6:sparrow}[index]()
    with tempfile.TemporaryDirectory() as tmp:
        png=Path(tmp)/'sprite.png';scene.render.filepath=str(png);bpy.ops.render.render(write_still=True)
        webp=cast.OUT/f'v5-patron-{index}.webp'
        subprocess.run(['convert',str(png),'-strip','-define','webp:method=6','-quality','92',str(webp)],check=True)
        print('CREATED',webp,flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ('3','4','5','6')
    for i in args:render(int(i))
