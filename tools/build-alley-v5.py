"""Mưa Tới! • original miniature Sài Gòn street, sculpted using Blender primitives.
blender -b -t 5 -P tools/build-alley-v5.py -- /tmp/alley.png [width] [samples] [portrait]
Final desktop: width 1440, 112 samples; phone: width 820, 112 samples, portrait.
Then run ffmpeg -i /tmp/alley.png -vf "nlmeans=s=3:p=5:r=9" -c:v libwebp
-quality 88 dist/assets/v5-alley.webp (or v5-alley-phone.webp for vertical).
3D is rendered offline; there are no Blender or shader dependencies at runtime.
"""
import bpy, random, math, sys, os
from mathutils import Vector
from math import pi
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
output=argv[0] if argv else '/tmp/alley.png'
width=int(argv[1]) if len(argv)>1 else 1440
samples=int(argv[2]) if len(argv)>2 else 112
portrait=len(argv)>3 and argv[3]=='portrait'
r=random.Random(417)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=samples; sc.cycles.use_denoising=False; sc.cycles.max_bounces=5
sc.cycles.sample_clamp_indirect=3.0;sc.cycles.transparent_max_bounces=2; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_x=width; sc.render.resolution_y=round(width*(1.28 if portrait else .68))
sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.render.filepath=output
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'; sc.view_settings.exposure=-.12
def rgb(hex):
 h=hex.lstrip('#'); s=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in s)+(1,)
materials={}
def mat(c,rough=.56):
 if (c,rough) not in materials:
  m=bpy.data.materials.new(c);m.use_nodes=True
  p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=rgb(c);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.27
  materials[c,rough]=m
 return materials[c,rough]
root=sc.collection
def part(name,mesh,loc,scale,rot,c,parent=None,rough=.56):
 o=bpy.data.objects.new(name,mesh);root.objects.link(o);o.parent=parent;o.location=loc;o.scale=scale;o.rotation_euler=rot
 if len(mesh.materials)==0:mesh.materials.append(mat(c,rough))
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=mat(c,rough)
 return o
def group(name,loc,rot=0):
 o=bpy.data.objects.new(name,None);root.objects.link(o);o.location=loc;o.rotation_euler[2]=rot;return o
boxes={}
def box(n,pos,size,c,b=.055,p=None,rot=(0,0,0),rough=.56):
 dims=tuple(round(x,3) for x in size); radius=round(min(b,min(dims)*.46),3);key=(dims,radius)
 if key not in boxes:
  a,d,h=[x/2 for x in dims]
  v=[(x,y,z) for z in (-h,h) for y in (-d,d) for x in (-a,a)]
  mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]);mesh.update()
  proto=bpy.data.objects.new('shape',mesh);root.objects.link(proto)
  if radius>.001:
   mod=proto.modifiers.new('hand rounded rim','BEVEL');mod.width=radius;mod.segments=3
   norm=proto.modifiers.new('face normal','WEIGHTED_NORMAL')
   shape=bpy.data.meshes.new_from_object(proto.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  else:shape=mesh
  bpy.data.objects.remove(proto,do_unlink=True);boxes[key]=shape
 return part(n,boxes[key],pos,(1,1,1),rot,c,p,rough)
def sphere_mesh():
 ns,nt=18,12
 vs=[(math.sin(pi*j/nt)*math.cos(2*pi*i/ns),math.sin(pi*j/nt)*math.sin(2*pi*i/ns),math.cos(pi*j/nt)) for j in range(1,nt) for i in range(ns)]
 top=len(vs);vs.extend([(0,0,1),(0,0,-1)])
 fs=[(top,i,(i+1)%ns) for i in range(ns)]
 for j in range(nt-2):
  for i in range(ns):
   a=j*ns+i;b=j*ns+(i+1)%ns;fs.append((a,a+ns,b+ns,b))
 fs.extend([(top+1,(nt-2)*ns+(i+1)%ns,(nt-2)*ns+i) for i in range(ns)])
 m=bpy.data.meshes.new('rounded clay');m.from_pydata(vs,[],fs);m.update()
 for face in m.polygons:face.use_smooth=True
 return m
SM=sphere_mesh()
def ball(n,pos,scale,c,p=None,rot=(0,0,0),rough=.48):
 return part(n,SM,pos,scale,rot,c,p,rough)
def line(n,pts,rad,c,p=None,bez=True):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=12;cu.bevel_depth=rad;cu.bevel_resolution=2
 s=cu.splines.new('BEZIER' if bez else 'POLY')
 if bez:
  s.bezier_points.add(len(pts)-1)
  for a,pt in zip(s.bezier_points,pts):a.co=pt;a.handle_left_type='AUTO';a.handle_right_type='AUTO'
 else:
  s.points.add(len(pts)-1)
  for a,pt in zip(s.points,pts):a.co=(*pt,1)
 o=bpy.data.objects.new(n,cu);root.objects.link(o);o.parent=p;cu.materials.append(mat(c));return o
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
font=bpy.data.fonts.load(fontpath) if os.path.exists(fontpath) else None
def sign(n,txt,pos,size,c,p):
 cu=bpy.data.curves.new(n,'FONT');cu.body=txt;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.008;cu.bevel_depth=.004;cu.bevel_resolution=1
 if font:cu.font=font
 o=bpy.data.objects.new(n,cu);root.objects.link(o);o.parent=p;o.location=pos;o.rotation_euler[0]=pi/2;cu.materials.append(mat(c));return o
cream='FFF0CD'; dark='0F4968'; deep='153B5F'; teal='008492'; aqua='7AF2D9'; ink='22395A'; orange='FFB123'
def awning(g,w,z,cols,reach=.83):
 count=9 if w>3.6 else 7
 for i in range(count):
  x=-w/2+(i+.5)*w/count;c=cols[i%2]
  a=box('stitched canvas', (x,-reach*.5,z-.11),(w/count+.011,reach,.12),c,.025,g,(.25,0,0))
  box('scalloped awning', (x,-reach+.01,z-.25),(w/count+.003,.10,.31),c,.044,g)
  ball('rounded hem',(x,-reach+.009,z-.377),(w/count*.49,.057,.135),c,g)
def windows(g,x,z,w,h,shutter=True):
 box('recess trim',(x,-.063,z),(w+.23,.16,h+.22),cream,.07,g)
 box('recess shadow',(x,-.166,z),(w,.09,h),deep,.035,g)
 for s in (-1,1):
  box('glass panel',(x+s*w*.24,-.223,z),(w*.40,.045,h*.87),'47AFC5',.024,g)
 box('glint on glass',(x-w*.31,-.25,z+h*.18),(w*.19,.01,h*.27),'96DDE8',.012,g,(0,.48,0))
 box('window muntin',(x,-.259,z),(w*.9,.045,.075),cream,.012,g)
 if shutter:
  for s in (-1,1):
   xx=x+s*w*.69
   box('louver panel',(xx,-.18,z),(w*.31,.15,h*.98),teal,.044,g)
   for k in range(5):box('shutter louver',(xx,-.273,z+(k-2)*h*.155),(w*.23,.04,.054),aqua,.018,g)
def leaves(g,x,y,z,sz=1):
 for j in range(7):
  a=j*2.399; ball('wax leaf',(x+math.cos(a)*sz*.17,y+math.sin(a)*sz*.13,z+sz*(.22+.16*(j%2))),(.14*sz,.094*sz,.42*sz),['3FC443','0F9250','7BDD4A'][j%3],g,(math.sin(a)*.75,math.cos(a)*.78,a))
def pot(g,x,y,z,sz=1):
 ball('glazed ceramic pot',(x,y,z+.25*sz),(.31*sz,.29*sz,.33*sz),'D65A40',g)
 box('terracotta lip',(x,y,z+.45*sz),(.56*sz,.56*sz,.11*sz),'F79158',.055,g);leaves(g,x,y,z+.47*sz,sz)
def flowerbed(g,x,y,z,width):
 box('hanging planter',(x,y,z),(width,.31,.25),'B9533B',.065,g)
 for j in range(15):
  dx=(j/14-.5)*width*.95;dz=r.uniform(.08,.32)
  ball('ivy',(x+dx,y-.02,z+dz),(.19,.17,.22),r.choice(['30A648','41BB45','8DD83E']),g)
  if j%3!=0:
   ball('bougainvillea',(x+dx,y-.105,z+dz+.125),(.15,.14,.14),r.choice(['F72C68','FF5C9A','FF845E']),g)
def house(id,loc,angle,w,h,wall,trim,roof,kind,signtext=None):
 g=group(id,loc,angle);d=2.9;z0=.2
 box('painted masonry',(0,d/2,h/2+z0),(w,d,h),wall,.13,g)
 box('foundation',(0,-.018,.3),(w+.06,.25,.45),trim,.055,g)
 box('cornice',(0,d/2,h+.15),(w+.22,d+.28,.27),trim,.07,g)
 box('roof line',(0,d/2,h+.39),(w+.35,d+.41,.22),roof,.065,g)
 box('fascia',(0,-.12,2.76),(w+.11,.24,.25),trim,.06,g)
 for s in (-1,1):
  box('painted pilaster',(s*(w/2-.14),-.02,1.48),(.18,.21,2.25),trim,.052,g)
 if kind in (0,2):
  box('open shop',(0,-.055,1.3),(w*.74,.16,2.11),'36555D',.074,g)
  for s in (-1,1):
   box('door jamb',(s*w*.34,-.15,1.27),(.12,.12,1.96),cream,.035,g)
  box('counter',(0,-.29,1.0),(w*.67,.52,.76),teal if kind==0 else 'F5AD64',.067,g)
  box('counter lip',(0,-.33,1.42),(w*.71,.65,.12),cream,.055,g)
  for j in range(5):
   xx=(j-2)*w*.112; ball('market jar',(xx,-.31,1.65),(.145,.13,.22),['F3B24F','C16C4A','6BB8A6','D9A961','C87C62'][j],g)
   box('jar lid',(xx,-.31,1.85),(.21,.21,.06),cream,.023,g)
 else:
  box('closed shop doors',(0,-.079,1.36),(w*.74,.15,2.22),trim,.065,g)
  for j in range(6):box('corrugated shutters',(0,-.168,.65+j*.26),(w*.69,.08,.13),wall,.04,g)
 if signtext:
  box('enamel sign',(0,-.22,3.08),(w*.9,.24,.67),roof,.095,g)
  box('inset sign',(0,-.354,3.08),(w*.86,.06,.52),deep,.07,g)
  sign('raised letters',signtext,(0,-.398,3.08),min(w*.127,.54),cream,g)
 awning(g,w*.96,2.69,[roof,cream],.95 if kind==0 else .72)
 if h>4.4:
  for s in (-1,1):
   xx=s*w*.245
   windows(g,xx,4.20,w*.245,1.20,kind!=1)
   if kind==1 and w>5:
    # Plaster fanlights on the corner shophouse, unlike the square folding windows opposite.
    ball('frothy plaster arch',(xx,-.11,4.79),(w*.146,.13,.36),'ECF8D9',g)
    ball('fanlight metal frame',(xx,-.218,4.78),(w*.118,.058,.249),'116578',g)
    ball('arched fanlight glazing',(xx,-.273,4.792),(w*.099,.024,.206),'5FBCC5',g)
    box('fanlight glazing mullion',(xx,-.300,4.86),(.044,.037,.255),'DAF9E6',.012,g)
    box('fanlight sill',(xx,-.29,4.786),(w*.224,.045,.063),'DEFAE4',.018,g)
  if h>6.3:
   for s in (-1,1):windows(g,s*w*.244,5.95,w*.24,1.15,False)
  box('balcony slab',(0,-.32,3.57),(w*.84,.65,.16),trim,.067,g)
  line('balcony rail',[(-w*.4,-.16,3.99),(-w*.4,-.69,3.99),(w*.4,-.69,3.99),(w*.4,-.16,3.99)],.041,cream,g,False)
  for k in range(9):box('rail baluster',((k/8-.5)*w*.78,-.67,3.78),(.045,.05,.40),cream,.02,g)
  if kind==1:flowerbed(g,0,-.74,3.66,w*.64)
  if kind==0 and w>5:
   # Distinctive blue metal balcony at Tiệm May, with a rolled bamboo awning tray.
   box('enamel balcony planter',(.71,-.65,3.69),(1.11,.27,.16),'198E8F',.051,g)
   for j in range(5):leaves(g,.25+j*.22,-.65,3.77,.42)
   for s in (-1,1):box('enameled rail post',(s*w*.375,-.67,3.84),(.081,.08,.53),'3B858D',.027,g)
 if signtext:
  pot(g,-w*.43,-.59,.19,.85)
  if kind==1:
   # Decorative cement breeze-block at the top, with three-dimensional glazed sills.
   for j in range(7):
    xx=(j-3)*w*.098
    box('perforated screen inset',(xx,-.085,h-.30),(w*.09,.15,.29),'128B98',.029,g)
   box('blue shop stool',(.20,-.86,.26),(.36,.34,.075),'219FCE',.036,g)
   for a in (-1,1):
    for b in (-1,1):box('small stool foot',(.2+a*.12,-.86+b*.105,.135),(.065,.065,.21),'1C82AB',.025,g)
  elif kind==0 and w>5:
   for j in range(6):
    xx=(j-2.5)*w*.145
    box('apricot tile skirt',(xx,-.159,.32),(w*.137,.08,.28),'DD7462' if j%2 else 'F39371',.035,g)
 return g
def cloud(x,y,z,sz):
 for i,(dx,dz,k) in enumerate([(-.84,-.04,.6),(-.39,.18,.81),(.15,.34,.87),(.73,.06,.65),(1.13,-.09,.42)]):
  ball('cotton cloud',(x+dx*sz,y+i%2*.24*sz,z+dz*sz),(k*sz,.61*sz,k*sz*.63),'F3FEFF')
world=bpy.data.worlds.new('air');sc.world=world;world.use_nodes=True
bg=world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=rgb('C5EFFF');bg.inputs['Strength'].default_value=.39
# Painted sky backing: blue overhead, milk-blue at the horizon. Horizontally camera-facing strip.
m=bpy.data.materials.new('painted horizon');m.use_nodes=True;n=m.node_tree.nodes;lk=m.node_tree.links
n.clear();out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');ramp=n.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.1;ramp.color_ramp.elements[0].color=rgb('76E1FC');ramp.color_ramp.elements[1].position=.63;ramp.color_ramp.elements[1].color=rgb('2390ED')
lk.new(tex.outputs['Generated'],sep.inputs[0]);lk.new(sep.outputs['Z'],ramp.inputs[0]);lk.new(ramp.outputs[0],em.inputs['Color']);lk.new(em.outputs[0],out.inputs[0])
sky=box('sky',(0,46,13),(145,.7,44),'58BFDF',0);sky.material_slots[0].material=m;sky.visible_shadow=False;sky.visible_diffuse=False;sky.visible_glossy=False
for x,y,z,s in [(-14,33,10.5,2.8),(-3.5,39,11,2.2),(10,37,10.8,3.5),(19,40,13,2.1),(-25,41,13,4),(2.8,42,6.9,1.5)]:cloud(x,y,z,s)
for j in range(15):
 x=-26+j*3.6;y=31+r.uniform(0,4);h=r.uniform(3.4,6.9);w=r.uniform(2.9,3.8)
 z=group('blue hour townhouses',(x,y,0),r.uniform(-.07,.07))
 col=r.choice(['7DC8D9','89CDE4','71BACD','9ADBED','96DAD9'])
 box('distant townhouse',(0,.45,h/2),(w,2.5,h),col,.11,z)
 box('far crown',(0,.44,h+.04),(w+.17,2.59,.22),'BBEEF2',.069,z)
 if j%4 in (0,1):box('far parapet',(0,.01,h+.27),(w*.76,1.04,.35),col,.083,z)
 for xx in (-.26,.26):
  for zz in (h-.8,h-1.8):
   box('distant square shutters',(xx*w,-.835,zz),(w*.24,.08,.59),'62A9CC',.029,z)
# Clustered rear tamarinds blend the tree line into the blue shophouses.
for j in range(25):
 xx=-24+j*2.0; zz=4.16+r.uniform(-.57,1.6); yy=26+r.uniform(-1.9,1.4)
 ball('far leafy canopy',(xx,yy,zz),(r.uniform(.92,1.5),1.5,r.uniform(.87,1.4)),r.choice(['68BF8C','60C29A','8ED48B','68C38B']))
for x,kind in [(-10,1),(9,0)]:
 g=house('far house',(x,18,.015),(-.09 if x>0 else .1),4.5,4.6,'EFAD6C','F6CA82','A97263',kind)
for j,(x,y,a,w,h,wall,trim,roof,kind,txt) in enumerate([
 (-3.7,15.7,.15,4.2,4.95,'FFD26D','FFF1BA','EE7D49',2,None),
 (1.55,16.1,-.06,5,3.9,'65D9C0','A5F2D8','F86C55',0,'CHỢ NHỎ'),
 (6.3,14.4,-.14,4.4,5.95,'FFAB8C','FDD1A9','E07066',1,None),
 (-5.9,9.2,.36,3.9,6.25,'FFBFAF','FFE8B7','6FBFD5',1,None),
 (6.35,7.5,-.42,4.0,5.1,'F7BE5C','FFF0A3','F57946',2,None),
 (-7.45,2.5,.48,5.2,6.4,'FFBF45','FFF0C7','F74750',0,'TIỆM MAY'),
 (7.1,1.75,-.45,5.1,5.75,'24B9B1','CAF2DD','0A8594',1,'TẠP HOÁ'),
 ]):house('nhà ống %s'%j,(x,y,0),a,w,h,wall,trim,roof,kind,txt)
# Low tile roof and stepped street corner pediments break the roof silhouette.
for bx,by,angle,w,h,col in [(-7.45,2.5,.48,5.2,6.4,'EA6952'),(7.1,1.75,-.45,5.1,5.75,'0C9BA2')]:
 gg=group('roof trim',(bx,by,0),angle)
 box('ledge',(0,.35,h+.54),(w*.92,.81,.14),col,.06,gg)
 for ss in (-1,1):
  box('parapet shoulder',(ss*w*.29,.17,h+.72),(w*.29,.34,.32),col,.075,gg)
 box('pediment',(0,.17,h+.84),(w*.38,.37,.54),col,.09,gg)
 box('cap stone',(0,.17,h+1.11),(w*.42,.49,.14),cream,.055,gg)
# Central market: arched pediment and ceramic rooftop.
mkt=group('covered market',(1.55,16.1,0),-.06)
ball('rounded market pediment',(0,-.02,4.17),(2.13,.27,.77),'D17B5B',mkt)
ball('gable inner',(0,-.242,4.17),(1.69,.10,.50),'F4C483',mkt)
ball('dial case',(0,-.357,4.25),(.33,.06,.33),'426A70',mkt)
ball('clock face',(0,-.395,4.25),(.26,.04,.26),cream,mkt)
line('clock hands',[(-.14,-.44,4.32),(0,-.44,4.25),(.035,-.44,4.47)],.024,dark,mkt,False)
# Little russet ceramic roof tiles facing the camera; broader pitched roof behind the clock.
for ix in range(17):
 for iy in range(3):
  xx=(ix-8)*.335; yy=.18+iy*.52; zz=4.0+iy*.18
  box('glazed roof pan',(xx,yy,zz),(.345,.63,.13),['B9543B','D16A42','DD794A','BD573C'][(ix+iy)%4],.061,mkt,(.30,0,0))
  line('tile cap',[(xx-.14,yy-.24,zz+.027),(xx-.14,yy+.26,zz+.179)],.042,'EB9759',mkt,False)
# A string of small fabric pennants across the end of the hẻm, well below HUD.
chain=[(-4.2,9.6,4.85),(-.05,12,4.13),(5.34,13,5.24)]
line('festoon cotton cord',chain,.019,'716755')
for i in range(12):
 t=(i+.5)/12; x=-4.2+9.54*t;y=9.6+3.4*t; z=4.18+3.45*(t-.44)**2+.225*(t-.44)
 me=bpy.data.meshes.new('cut cloth');hw=.18
 me.from_pydata([(x-hw,y,z),(x+hw,y+.04,z+.025),(x+.034,y-.04,z-.34-(i%3)*.046)],[],[(0,1,2)]);me.update()
 part('market pennant',me,(0,0,0),(1,1,1),(0,0,0),['E95E4C','F6B438','31ABA0','FFF1C2'][i%4])
# Pavement, chamfered raised kerbs stepping down the lane.
box('apricot lane',(0,4,-.19),(85,95,.35),'EBB47D',.01,rough=.7)
for side in (-1,1):
 for j in range(17):
  y=-5+j*1.22;xx=(6.05 if y<4 else (5.81 if y<10 else 5.17))*side
  box('kerb',(xx+side*2,y,.015),(4.45,1.209,.20),'F5CB94' if j%4 else 'EAB687',.052)
# Soft scalloped street trees; each crown consists of radial branches and grouped, irregular rounded foliage.
def tree(x,y,s):
 g=group('me tây',(x,y,.07));g.scale=(s,s,s)
 line('trunk',[(0,0,0),(.09,.03,1.05),(-.08,.06,2.0),(.05,0,3.14)],.16,'804938',g)
 for k,(dx,dy,dz) in enumerate([(-.85,.02,2.65),(.75,.17,2.81),(.22,.58,3.2),(-.2,-.35,3.23)]):
  line('fork',[(.05,0,1.4),(.15*dx,.15*dy,1.93),(dx*.7,dy*.7,dz-.3),(dx,dy,dz)],.094,'88533C',g)
 for j in range(16):
  a=2.399*j;rr=(j/15)**.55;dx=math.cos(a)*rr*1.24;dy=math.sin(a)*rr*.92;dz=3.51-.50*rr+r.uniform(-.21,.25);ss=r.uniform(.60,.83)
  ball('leaf cushion',(dx,dy,dz),(ss*1.21,ss,ss*.91),r.choice(['67CF55','35AE58','54C449','2CA65F','79CD44']),g,(.03,.09,a))
 for j in range(9):
  a=2.399*j;rr=r.uniform(.47,1.18)
  ball('crown shoot',(math.cos(a)*rr,-.6+math.sin(a)*.38,3.35+r.uniform(-.2,.54)),(.11,.075,.23),'6BCD53',g,(.22,math.sin(a)*.78,a))
for x,y,s in [(-8.73,-.95,1.025),(8.62,-2.20,1.095),(-4.05,8.5,.88),(4.52,11,.90),(-3.24,15.2,.71),(5.75,15.7,.81),(-.8,20.3,1.1),(-6.4,20,1.5),(8.12,19.9,1.4)]:tree(x,y,s)
# House number plaque + side street stool.
g=group('blue enamel plaque',(-4.99,3.05,.2),.33)
box('post',(0,.03,1.40),(.086,.12,2.8),'376A73',.035,g)
box('plaque',(0,0,2.63),(1.0,.10,.49),'226C93',.06,g);sign('alley number','HẺM 17',(0,-.066,2.63),.225,'FFF2C6',g)
def bike(x,y,s,yaw):
 g=group('scooter',(x,y,.09),yaw);g.scale=(s,s,s)
 for xx in (-.57,.58):
  ball('tyre',(xx,0,.28),(.285,.13,.285),'354A51',g)
  ball('wheel rim',(xx,-.098,.28),(.175,.056,.175),'B1C9BB',g)
  ball('hub',(xx,-.14,.28),(.065,.025,.065),'538E91',g)
 line('bike frame',[(-.60,0,.45),(-.18,0,.33),(.25,0,.32),(.5,0,.77)],.095,'328D91',g)
 ball('painted fairing',(-.4,0,.54),(.41,.20,.235),'5EC0B4',g,(0,-.18,0))
 ball('seat',(-.35,.005,.765),(.34,.165,.107),'775344',g,(0,.05,0))
 line('steerer',[(.55,0,.32),(.40,0,.7),(.48,0,.97)],.077,'7BCBB9',g)
 ball('headlamp',(.495,-.04,.90),(.167,.135,.133),'F6C674',g)
 line('mirror',[(.49,-.07,.94),(.51,-.12,1.14),(.61,-.13,1.24)],.026,'566D6A',g,False)
 ball('mirror',(.62,-.13,1.25),(.112,.04,.077),'B3D2C5',g)
bike(-4.62,.86,1.18,-.35)
# Discrete wet patches, a drain and fallen blossoms: keep active area clear.
for (x,y,rx,ry) in [(-4.40,-3.1,.84,.26),(4.95,-1.55,.77,.22),(-3.29,4.6,.61,.18),(2.0,8.4,.61,.22),(-1.7,14,.46,.145),(3.2,1.7,.46,.11),(-5.4,-5.9,.54,.16)]:
 ball('wet patch',(x,y,-.012),(rx,ry,.019),'A09D86',rough=.156)
 if rx>.7:
  for u in (.32,.62):
   line('rippling lip',[(x+rx*u*math.cos(j*pi/6),y+ry*u*math.sin(j*pi/6),.008) for j in range(13)],.009,'D7EEE3')
for k in range(16):
 x=r.choice([-1,1])*r.uniform(3.9,5.2);y=r.uniform(-4,12)
 ball('fallen petal',(x,y,.012),(.045,.022,.016),'DF8E71')
# Loose overhead local utility lines, only two pairs instead of a noisy crisscross.
for j in range(2):
 line('alley cable',[(-10,3,6.6+j*.12),(-1.7,7.3,5.58+j*.13),(8,10.0,6.56+j*.13)],.015,'687C77')
for j in range(2):
 line('rear cable',[(-6.4,11.2,5.53+j*.10),(0,14.4,4.88+j*.10),(6.3,15,5.91+j*.1)],.013,'778B83')
def light(name,typ,loc,energy,color,target,size):
 data=bpy.data.lights.new(name,typ);data.energy=energy; data.color=rgb(color)[:3]
 if typ=='AREA':data.shape='DISK';data.size=size
 if typ=='SUN':data.angle=size
 ob=bpy.data.objects.new(name,data);root.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
light('tropical sun','SUN',(-8,-7,14),2.5,'FFF2D9',(0,0,0),.11)
light('blue canopy fill','AREA',(7,-2,9),1150,'C8EBFF',(0,6,2),11)
light('window rim','AREA',(-4,14,13),1380,'F5F5FF',(0,3,3),6)
cam=bpy.data.cameras.new('perspective');o=bpy.data.objects.new('perspective',cam);root.objects.link(o);sc.camera=o
o.location=(0,-16.1 if not portrait else -19.8,4.15 if not portrait else 4.55)
o.rotation_euler=(Vector((.22,7.0,2.96 if not portrait else 2.66))-o.location).to_track_quat('-Z','Y').to_euler()
cam.lens=31 if not portrait else 26;cam.sensor_fit='HORIZONTAL' if not portrait else 'VERTICAL';cam.clip_end=170
bpy.ops.render.render(write_still=True)
