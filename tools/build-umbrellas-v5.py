"""Model + render the four matching toys. Blender -b -P tools/build-umbrellas-v5.py. Pillow packs lossless-alpha WebP."""
import bpy,math,os,subprocess
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
out=Path(__file__).resolve().parent.parent/'dist/assets'
colors=[('#FF2B43','#CE234C','#FF6A4D'),('#FFB601','#E58102','#FFDA18'),('#01BC84','#007D72','#39E3A8'),('#8460FA','#663DC5','#AF7AFF')]
def linear(x):
 v=int(x,16)/255
 return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def mat(hex):
 m=bpy.data.materials.new(hex);m.diffuse_color=tuple(linear(hex[j:j+2]) for j in [1,3,5])+(1,)
 m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.34
 return m
def orb(name,c,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=c)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m)
 for f in o.data.polygons: f.use_smooth=True
 return o
def line(name,pts,width,m):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=3;cu.bevel_depth=width;cu.bevel_resolution=3;cu.use_fill_caps=True
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,xyz in zip(sp.points,pts):p.co=(*xyz,1)
 ob=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(ob);cu.materials.append(m);return ob
def point(r,a):
 d=(a/(2*pi)*8)%1
 # Umbrella tips at ribs, scallops climb between them. Fabric swells between ribs.
 z=.43+1.03*cos(r*pi*.51)+.095*sin(pi*d)**2*r-.14*r**5*cos(pi*d)**2
 return (1.48*sin(r*pi*.48)*cos(a),1.48*sin(r*pi*.48)*sin(a),z)
def markpoints(i):
 if i==0:return [(cos(t*2*pi/48),sin(t*2*pi/48)) for t in range(48)]
 if i==1:return [(0,1.24),(.89,0),(0,-1.24),(-.89,0)]
 if i==3:return [((1.25 if t%2==0 else .58)*cos(pi/2+t*pi/5),(1.25 if t%2==0 else .58)*sin(pi/2+t*pi/5)) for t in range(10)]
def badge(name,pts,offset,m):
 u,v=.19,.12
 # tangent decoration on the primary front-left panel
 def warp(a,b):
  r=.56-b*.12;th=-pi/2-.16+a*.13+offset;pos=point(r,th);return (pos[0],pos[1]-.017,pos[2]+.019)
 vertices=[warp(0,0)]+[warp(a,b) for a,b in pts];faces=[(0,i+1,1+(i+1)%len(pts)) for i in range(len(pts))]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(m)
def lamp(loc,power,size,col):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=col;o.rotation_euler=(Vector((0,0,.48))-o.location).to_track_quat('-Z','Y').to_euler()
for i,palette in enumerate(colors):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 metal=mat('#94532F');wood=mat('#753A37');cream=mat('#FFF6BB');mats=[mat(c) for c in palette]
 for panel in range(8):
  vertices=[];faces=[];nr=15;na=12
  a0=(panel+.005)*pi/4
  for ir in range(nr+1):
   for j in range(na+1):vertices.append(point(.008+.992*ir/nr,a0+j/na*pi/4))
  for ir in range(nr):
   for j in range(na):
    k=ir*(na+1)+j;faces.append((k,k+na+1,k+na+2,k+1))
  me=bpy.data.meshes.new('Gore');me.from_pydata(vertices,[],faces);ob=bpy.data.objects.new('Canopy / '+str(panel),me);bpy.context.collection.objects.link(ob);me.materials.append(mats[[0,1,0,2,0,1,0,2][panel]])
  for f in me.polygons:f.use_smooth=True
  line('Hem', [point(1,a0+j/35*pi/4) for j in range(36)],.023,mats[1])
  line('Rib',[point(.02+.98*j/25,a0) for j in range(26)],.012,mats[2])
  orb('Tip',point(1,a0),(.047,.047,.055),cream)
 line('Shaft',[(0,0,-.46),(0,0,1.5)],.043,metal)
 hook=[(0,0,.17),(0,0,-.38)]+[(.23-.23*cos(pi*j/32),0,-.38-.23*sin(pi*j/32)) for j in range(33)]+[(.46,0,-.24)]
 line('Crook',hook,.079,wood);orb('Crook cap',(.46,0,-.24),(.079,.079,.079),wood);orb('Finial',(0,0,1.5),(.066,.066,.102),cream)
 if i==2:
  for off in [-.09,.09]:badge('Rain slash',[(-.45,-.9),(.05,-.9),(.53,.9),(.03,.9)],off,cream)
 else:badge('Canopy embroidery',markpoints(i),0,cream)
 # Tilt entire toy, keeping upper-left key light consistent for all.
 root=bpy.data.objects.new('Toy pose',None);bpy.context.collection.objects.link(root)
 for ob in list(bpy.context.scene.objects):
  if ob!=root:ob.parent=root
 root.rotation_euler[1]=-.20
 lamp((-4,-6,7),515,5,(1,.97,.91));lamp((3,-3,3),288,4,(.87,.93,1));lamp((2,4,6),465,3,(1,.96,.82))
 sc=bpy.context.scene;sc.world=bpy.data.worlds.new('World');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.70,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.23
 bpy.ops.object.camera_add(location=(0,-9,3.2));camera=bpy.context.object;camera.rotation_euler=(Vector((-.07,0,.43))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=3.30;sc.camera=camera
 sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=False;sc.render.resolution_x=350;sc.render.resolution_y=280;sc.render.resolution_percentage=100;sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard';sc.view_settings.look='Medium High Contrast';sc.view_settings.exposure=-0.17
 temp=f'/tmp/mua-v5-umbrella-{i}.png';sc.render.filepath=temp;bpy.ops.render.render(write_still=True)
 subprocess.run(['convert',temp,'-strip','-quality','90',str(out/f'v5-umbrella-{i}.webp')],check=True)
