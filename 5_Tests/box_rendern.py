"""blender -b -P box_rendern.py -- teileordner bild.png [zu|explosion|hinten]"""
import bpy,sys,os,math
from mathutils import Vector
d,out,mode=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,m=0,r=.5):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=m; b.inputs['Roughness'].default_value=r; return x
M={'box':mat('box',(.022,.022,.02),0,.45),'pcb':mat('pcb',(.02,.16,.04),0,.4),'metal':mat('metal',(.6,.6,.58),1,.3),'black':mat('black',(.03,.03,.035),0,.35),'red':mat('red',(.45,.03,.02),0,.4),'knob':mat('knob',(.75,.75,.7),0,.4),'white':mat('white',(.9,.9,.9),0,.6),'cap':mat('cap',(.5,.5,.52),.9,.35)}
def pick(n):
    if n in('Gehaeuse','Deckel'): return 'box'
    if n=='Platine': return 'pcb'
    if n=='Knopf': return 'knob'
    if n[:2]=='SW' : return 'metal'
    if n[0]=='C' and n!='C1': return 'cap'
    if n.startswith(('XLR','Schraube','Mutter','RV1')): return 'metal'
    return 'black'
def shift(n):
    if mode!='explosion': return (0,0,0)
    if n=='Gehaeuse': return (0,0,0)
    if n=='Deckel': return (0,95,0)
    if n=='Knopf': return (0,-28,0)
    if n.startswith('Schraube Platine'): return (0,62,0)
    if n.startswith(('Buchse','Schraube')): return (0,0,42)
    if n.startswith(('XLR','Mutter')): return (0,0,-34)
    if n.startswith('Klinke'): return (0,0,-34)
    return (0,-62,0) if 0 else (0,48,0)
for f in sorted(os.listdir(d)):
    n=f[:-4].replace('_',' '); bpy.ops.import_mesh.stl(filepath=os.path.join(d,f)); o=bpy.context.selected_objects[0]; o.data.materials.append(M[pick(n)]); o.location=shift(n)
    if mode=='hinten' and n=='Deckel': o.hide_render=True
    for q in o.data.polygons: q.use_smooth=True
    o.data.use_auto_smooth=True; o.data.auto_smooth_angle=math.radians(30)
def text(t,x,z,s=2.1):
    c=bpy.data.curves.new(t,'FONT'); c.body=t; c.size=s*1.35; c.align_x='CENTER'; c.align_y='CENTER'; o=bpy.data.objects.new(t,c); o.location=(x,-.03,70-z); o.rotation_euler=(math.pi/2,0,0); o.data.materials.append(M['white']); sc.collection.objects.link(o)
if mode!='hinten':
    for t,x,z,s in (('INPUT',10.5,9.7,2.3),('0 dB / MIC',10.5,14.1,1.6),('−34 dB / LINE',10.7,27,1.6),('RETURN LEVEL',40,5.3,2.3),('FINE',31.5,9.7,1.8),('COARSE',49.5,9.7,1.8),('0 dB',49.5,14.1,1.6),('−20 dB',49.5,27,1.6),('–',26.5,29.7,2),('0 dB',37,29.7,1.6),('OUTPUT SOURCE',39,37.4,2.1),('INPUT',29.5,49,1.9),('RETURN',48.6,49,1.9),('SEND',12,53.5,2.1),('ON',17.8,57.3,1.6),('OFF',18,61.7,1.6)): text(t,x,z,s)
C={'zu':((-95,-165,120),(30,28,33),60),'explosion':((-230,-185,120),(30,42,37),58),'hinten':((120,190,125),(30,38,34),60)}[mode]
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); cam.location=C[0]; cam.data.lens=C[2]; cam.rotation_euler=(Vector(C[1])-Vector(C[0])).to_track_quat('-Z','Y').to_euler(); cam.data.clip_end=5000; sc.collection.objects.link(cam); sc.camera=cam
for p,e,s in (((-150,-200,260),2.2e6,150),((250,-120,150),9e5,150),((60,260,220),1.4e6,150),((0,-60,-200),3e5,150)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector((30,30,35))-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.76,.74,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
sc.render.engine='CYCLES'; sc.cycles.samples=64; sc.cycles.max_bounces=3; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=(1200,1000) if mode!='explosion' else (1300,1070); sc.render.filepath=out; bpy.ops.render.render(write_still=True)
