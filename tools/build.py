"""Build the original FaceStudio controller layout from the official ICT Face Model Light."""
from pathlib import Path
import sys, json, math
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from channels import DATA, ROOT, SHAPES, HANDLES, AIM, ANGLES
from stage import mat, eye_mat, portrait

if not bpy.app.background:
    raise RuntimeError("Run the builder in a new Blender background process.")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.name="FaceStudio"
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.1
s.frame_start,s.frame_end=1,96
assert json.loads((DATA/'vertex_indices.json').read_text())['expressions']==SHAPES

def collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
cast=collection("01    PERFORMANCE")
lights=collection("02    PORTRAIT")
widgets=collection("03    SHAPES")
widgets.hide_render=True

def add(name,data,coll=cast):
    o=bpy.data.objects.new(name,data);coll.objects.link(o)
    return o

def geometry(name,v,faces):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],faces)
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    me.update()
    return add(name,me)

def xyz(name):
    data=(DATA/(name+'.obj')).read_bytes()
    start=data.index(b'\nv ')+3
    xyz=np.fromstring(data[start:data.index(b'\n',start)]+b' '+b' '.join(
        row[2:] for row in data[data.index(b'\n',start)+1:].splitlines() if row.startswith(b'v ')),
        dtype=np.float32,sep=' ').reshape((-1,3))
    assert xyz.shape==(26719,3) and np.isfinite(xyz).all()
    xyz=xyz[:,[0,2,1]]*[.1,-.1,.1]
    return xyz

v=xyz("generic_neutral_mesh")
polys=[]; uv=[]; uvloops=[]
for line in (DATA/'generic_neutral_mesh.obj').open():
    if line.startswith('vt '):uv.append([float(i) for i in line.split()[1:3]])
    if line.startswith('f '):
        pairs=[x.split('/') for x in line.split()[1:]]
        polys.append([int(x[0])-1 for x in pairs])
        uvloops.append([int(x[1])-1 for x in pairs])
assert len(polys)==26384
# Retain USC face, sockets, oral geometry, teeth, and actual scleras. Replace transparent
# optical layers and eyelash card meshes with a stock opaque eye shader for a clay rig.
np_face=21496
nv_face=21451
assert max(max(p) for p in polys[:np_face])==nv_face-1
# Draw two tapered brows onto the head. Each sample follows its own underlying triangle
# on all 53 targets. No per-frame Python, external textures or surface binding needed.
bv=BVHTree.FromPolygons(v[:9409].tolist(),polys[:9230])
samples=[];brow_polys=[]
for sign in (1,-1):
    for i in range(33):
        t=i/32
        x=sign*(.116+.448*t)
        z=.548+.053*math.sin(math.pi*t*.96)-.027*t+.008*math.sin(math.pi*t*2-.8)
        w=.031*(1-.68*t**1.9)*min(1,.26+t*16,.16+(1-t)*10)
        for j in range(5):
            q=(j-2)/2
            p,n,idx,_=bv.ray_cast((x,-2,z+w*q),(0,1,0))
            assert p is not None
            verts=polys[idx]
            weights=poly_3d_calc([Vector(v[k]) for k in verts],p)
            samples.append((verts,weights,tuple(n*(.003+.007*(1-q*q)))))
            a=nv_face+len(samples)-1
            if i and j:
                face=[a-6,a-1,a,a-5]
                brow_polys.append(face if sign>0 else face[::-1])

def with_brows(points):
    b=[np.array(w)@points[indices]+off for indices,w,off in samples]
    return np.ascontiguousarray(np.vstack((points[:nv_face],b)),dtype=np.float32)

base=with_brows(v)
head=geometry("ICT.Head",base.tolist(),polys[:np_face]+brow_polys)
me=head.data
mapping=me.uv_layers.new(name='ICT')
face_uv=np.array(uv,dtype=np.float32)[np.array([k for p in uvloops[:np_face] for k in p])]
uvdata=np.zeros((len(me.loops),2),dtype=np.float32)
uvdata[:len(face_uv)]=face_uv
mapping.data.foreach_set('uv',uvdata.ravel())
for m in [mat("Porcelain  /  stone",(.52,.49,.47),.48),
          mat("Interior  /  mouth",(.12,.068,.066),.63),
          mat("Interior  /  enamel",(.82,.80,.73),.3),
          mat("Brows  /  graphite",(.095,.079,.073),.64)]:
    me.materials.append(m)
ids=np.zeros(len(me.polygons),dtype=np.int32)
ids[14034:17006]=1;ids[17006:np_face]=2;ids[np_face:]=3
me.polygons.foreach_set("material_index",ids)
head.shape_key_add(name='Basis',from_mix=False)
for name in SHAPES:
    key=head.shape_key_add(name=name,from_mix=False)
    key.data.foreach_set('co',with_brows(xyz(name)).ravel())
head.data.shape_keys.name="ICT • 53 expressions"
# Root and head weights fade on the neck only. The teeth, brows and sockets remain rigid
# relative to the skull so the shape targets handle all jaw movement.
a=bpy.data.armatures.new("FaceStudio   /   controls")
rig=add('FaceRig',a)
rig.show_in_front=True
a.display_type='STICK'
a.show_names=False
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
pivot=Vector((0,-.12,.04))
def bone(name,pos,parent='Head',deform=False):
    b=a.edit_bones.new(name)
    b.head=pos;b.tail=b.head+Vector((0,.1,0))
    b.use_deform=deform
    if parent: b.parent=a.edit_bones[parent]
    return b
bone("Base",(0,0,-1.76),None,True)
bone("Head",pivot,"Base",True)
bone("Face",(0,-1.09,1.17))
bone("Gaze",(0,-1.33,.352))
bone("Jaw",(0,-1.11,-.765))
bone("Lips",(0,-1.25,-.348))
for side,sign in [('L',1),('R',-1)]:
    for name,x,y,z in [('Brow.In',.156,-1.13,.56),('Brow.Out',.462,-1.01,.62),
        ('Lid',.323,-1.01,.422),('Cheek',.516,-.96,.095),('Nose',.163,-1.235,-.108),
        ('Corner',.271,-1.094,-.35),('Lip.Top',.093,-1.22,-.25),('Lip.Base',.096,-1.197,-.445)]:
        bone(name+'.'+side,(sign*x,y,z))
bpy.ops.object.mode_set(mode='OBJECT')
pb=rig.pose.bones
# Native wire widgets, sized in Blender units. Color identifies the anatomical side.
def icon(name,coords):
    m=bpy.data.meshes.new('WGT.'+name)
    m.from_pydata(coords,[(i,(i+1)%len(coords)) for i in range(len(coords))],[])
    o=add('WGT.'+name,m,widgets);o.hide_set(True);o.hide_render=True
    return o
def loop(name,rx,rz,n=32):
    return icon(name,[(rx*math.cos(t),0,rz*math.sin(t)) for t in np.arange(n)*2*math.pi/n])
dot=loop('Dot',.035,.035);gem=loop('Gem',.045,.045,4);lid=loop('Lid',.066,.026)
bar=loop('Strip',.069,.025,8)
headring=icon('Head',[(1.04*math.cos(t),1.15*math.sin(t),.812+.07*math.sin(t)) for t in np.arange(64)*math.pi/32])
controls={'Head':headring,'Face':loop('Detail',.11,.048,6),'Jaw':loop('Jaw',.099,.05,8),
          'Gaze':loop('Focus',.085,.061,4),'Lips':loop('Purse',.055,.028)}
groups=[a.collections.new(name) for name in ['Head and gaze','Brows and eyes','Mouth and cheeks','Foundation']]
for b in pb:
    name=b.name; b.rotation_mode='XYZ'
    b.lock_scale=(True,)*3;b.lock_rotation=(name!='Head',)*3
    b.lock_location=tuple(not any(t[0]==name and t[1]==i for t in [*HANDLES.values(),*AIM.values()]) for i in range(3))
    if name=='Base':
        b.bone.hide=True;groups[3].assign(b.bone);continue
    group=0 if name in ('Head','Face','Gaze') else 1 if name.startswith(('Brow','Lid')) else 2
    groups[group].assign(b.bone)
    b.custom_shape=controls.get(name,bar if 'Brow.' in name else lid if 'Lid.' in name else gem if 'Corner.' in name else dot)
    b.use_custom_shape_bone_size=False
    b.bone.color.palette='CUSTOM'
    colors=b.bone.color.custom
    colors.normal=(.12,.81,1) if name.endswith('.L') else (1,.44,.22) if name.endswith('.R') else (.96,.77,.27)
    colors.select=(.71,1,.83);colors.active=(1,1,1)
    b.custom_shape_wire_width=2.
for name in SHAPES:
    if name not in HANDLES:
        pb['Face'][name]=0.
        pb['Face'].id_properties_ui(name).update(default=0.,min=0.,max=1.,description='ICT   /   '+name)
for name in ['Head','Base']:
    g=head.vertex_groups.new(name=name)
    weights=np.clip((base[:,2]+1.70)/.99,0,1)
    # Front of chin has to stay rigid, while the back of the neck should flex.
    weights=np.maximum(weights,np.clip((-base[:,1]-.39)/.35,0,1))
    weights=weights**2*(3-2*weights)
    weights[11248:]=1
    bins=np.rint((weights if name=='Head' else 1-weights)*255).astype(int)
    for k in np.unique(bins):
        if k: g.add(np.flatnonzero(bins==k).tolist(),float(k/255),'REPLACE')
mod=head.modifiers.new('Head and neck','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
sub=head.modifiers.new("Porcelain finish","SUBSURF");sub.levels=1;sub.render_levels=2
def prop_var(d,n,prop):
    v=d.variables.new();v.name=n;v.type='SINGLE_PROP';t=v.targets[0];t.id=rig
    t.data_path=pb['Face'].path_from_id()+'["'+prop+'"]'
def transform_var(d,n,ctrl):
    bone,axis,travel=ctrl
    v=d.variables.new();v.name=n;v.type='TRANSFORMS';t=v.targets[0];t.id=rig
    t.bone_target=bone;t.transform_type='LOC_'+'XYZ'[axis];t.transform_space='LOCAL_SPACE'
    return f"({n}/{travel:.6f})"
for name in SHAPES:
    dr=me.shape_keys.key_blocks[name].driver_add('value').driver;dr.type='SCRIPTED'
    if name in HANDLES:
        exp=transform_var(dr,'h',HANDLES[name])
    else:
        prop_var(dr,'f',name);exp='f'
    if name.startswith('eyeLook') or name.startswith('eyeWide'):
        side=name[-1]
        if name.startswith('eyeLook'):
            vertical='Up' in name or 'Down' in name
            sign=1 if ('Up' in name if vertical else (('Out' in name)==(side=='L'))) else -1
            exp+='+max(0,'+str(sign)+'*'+transform_var(dr,'g',AIM['lookY' if vertical else 'lookX'])+')'
        blink=transform_var(dr,'b',HANDLES['eyeBlink_'+side])
        exp='('+exp+')*max(0,1-'+blink+')'
    dr.expression='min(1,max(0,'+exp+'))'

glaze=eye_mat()
for side,sign,start,fstart in [('L',1,21451,21496),('R',-1,23021,23094)]:
    center=Vector((sign*.316,-.836,.353))
    faces=[[k-start for k in f] for f in polys[fstart:fstart+800]]
    assert min(map(min,faces))>=0 and max(map(max,faces))<770
    eye=geometry('Eye.'+side,(v[start:start+770]-np.array(center)).tolist(),faces)
    eye.parent=rig;eye.parent_type='BONE';eye.parent_bone='Head'
    eye.location=center-pivot-Vector((0,.1,0))
    # Material swatches preserve readable gaze even in fast solid viewport shading.
    eye.data.materials.append(glaze)
    for label,rgb in [('Sclera',(.82,.84,.83)),('Pupil',(.006,.012,.017)),('Iris',(.035,.148,.16))]:
        swatch=glaze.copy();swatch.name=label+'.'+side;swatch.diffuse_color=(*rgb,1)
        eye.data.materials.append(swatch)
    for f in eye.data.polygons:
        radius=math.hypot(f.center.x,f.center.z)
        f.material_index=1 if f.center.y>0 or radius>.061 else 2 if radius<.027 else 3
    sub=eye.modifiers.new('Smooth cornea','SUBSURF');sub.levels=1;sub.render_levels=2
    for axis,channel,pair,angle in [(0,'lookY',('Up','Down'),-.325),
                                  (2,'lookX',('Out','In') if sign>0 else ('In','Out'),.417)]:
        dr=eye.driver_add('rotation_euler',axis).driver;dr.type='SCRIPTED'
        exp=transform_var(dr,'g',AIM[channel])
        for varname,motion in zip(('a','b'),pair): prop_var(dr,varname,'eyeLook'+motion+'_'+side)
        dr.expression=f"{angle}*max(-1,min(1,{exp}+a-b))"
portrait(s,lights)
s.render.filepath='//frames/face_'
for o in cast.objects:
    if o!=rig:o.hide_select=True
bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode='POSE')
for b in a.bones:b.select=False
a.bones.active=a.bones['Head']
a.bones['Head'].select=True
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_start=.01;sp.overlay.show_floor=False
            sp.overlay.show_axis_x=sp.overlay.show_axis_y=False
            sp.overlay.show_cursor=False;sp.overlay.show_relationship_lines=False
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
            sp.shading.show_cavity=True;sp.shading.cavity_type='SCREEN'
            sp.shading.show_specular_highlight=True
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=12
            sp.region_3d.view_distance=5.
        if area.type=='PROPERTIES':
            try:area.spaces.active.context='BONE'
            except TypeError:pass
bpy.data.texts.new("00   •   Start here").write((ROOT/'tools'/'guide.txt').read_text())
bpy.data.texts.new("ICT-FaceKit   •   MIT").write((DATA.parent/'LICENSE').read_text())
s['Rig version']='FaceStudio 1.0 • ICT-FaceKit Light'
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'FaceStudio.blend'),compress=True)
