"""FaceStudio 04. A clothed upper body with pole-guided arms and directable hands."""
import sys,math
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler
sys.path.insert(0,str(Path(__file__).resolve().parent))
from channels import ROOT
from stage import mat
import hand_data as hd

SIDES=[('R',-1),('L',1)]
W=np.array(((1.,0,0),(0,0,-1),(0,1,0)))
OFFSET=np.array([0.,.16,-7.02])
SCALE=1.0
def locate(p):
    return np.asarray(p)@W.T*SCALE+OFFSET
def J(name):
    b=hd.skel['bones'][name]
    return locate([hd.verts[hd.skel['joints'][b[t]]].mean(0) for t in ('head','tail')])
def hand_frame(sign):
    return Matrix((W@np.diag((sign,1,1))@hd.frame@np.diag((sign,1,1))).tolist())
def prop(obj,k,v,lo,hi,tip):
    obj[k]=float(v)
    obj.id_properties_ui(k).update(min=lo,max=hi,default=float(v),description=tip)
def drive(fc,rig,expr,**paths):
    d=fc.driver;d.type='SCRIPTED'
    for name,path in paths.items():
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP';t=v.targets[0];t.id=rig;t.data_path=path
    d.expression=expr

def rig_body(scene):
    r=scene.objects['FaceRig'];a=r.data;h=scene.objects['ICT.Head']
    bpy.context.view_layer.objects.active=r
    if r.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    for side,sign in SIDES:
        old=scene.objects['Hand.'+side];old.hide_render=True;old.hide_set(True);old.hide_viewport=True
        a.bones['Hand.'+side].hide=True
    # Fold the shoulder extension under the crew collar, retaining the original neck skin.
    h.data.shape_keys.key_blocks['Portrait crop'].value=0
    sk=h.data.shape_keys
    co=np.array([v.co[:] for v in sk.key_blocks[0].data])
    x,y,z=co.T
    w=np.clip((-z-.95)/.56,0,1)
    w[11248:]=0
    geo=co.copy()
    geo[:,0]*=(1-.70*w)
    geo[:,1]=geo[:,1]*(1-.56*w)-w*.04
    neck=h.shape_key_add(name='Under collar',from_mix=False)
    neck.data.foreach_set('co',geo.astype('f').ravel());neck.value=1
    bpy.ops.object.mode_set(mode='EDIT')
    bones=a.edit_bones
    def bone(name,p,q,parent=None,defm=False,roll=None):
        b=bones.new(name);b.head=Vector(p);b.tail=Vector(q)
        if parent:b.parent=bones[parent]
        b.use_deform=defm
        if roll is not None:b.align_roll(Vector(roll))
        return b
    def ctrl(name,p,parent=None,defm=False):
        return bone(name,p,Vector(p)+Vector((0,.25,0)),parent,defm)
    ctrl('Spine',(0,.08,-4.42),None,True)
    ctrl('Chest',(0,.02,-2.66),'Spine',True)
    bones['Base'].parent=bones['Chest']
    for side,sign in SIDES:
        u='.'+side
        sh=J('upperarm01'+u)[0];el=J('lowerarm01'+u)[0];wr=J('wrist'+u)[0]
        ctrl('Lift'+u,sh,'Chest',True)
        normal=np.cross(el-sh,wr-el)
        bone('Upper'+u,sh,el,'Lift'+u,True,normal)
        b=bone('Fore'+u,el,wr,'Upper'+u,True,normal);b.use_connect=True
        ctrl('Bend'+u,(sign*3.6,.55,-4.05))
        ctrl('Advance'+u,wr)
        ctrl('Reach'+u,wr,'Advance'+u)
        ctrl('Palm'+u,wr,'Reach'+u,True)
        for i,digit in enumerate(hd.digits,1):
            parent='Palm'+u
            for j in range(1,4):
                n=f'Grip.{digit}.{j}'+u
                bone(n,*J(f'finger{i}-{j}'+u),parent,True)
                parent=n
    bpy.ops.object.mode_set(mode='OBJECT')
    pb=r.pose.bones
    group=a.collections.new('04   •   Upper body and hands')
    geo_group=a.collections.new('04   •   Skin joints')
    def control(n,radius,col,lab):
        b=pb[n];group.assign(b.bone);b.rotation_mode='XYZ';b.lock_scale=(True,)*3
        coords=[(radius*math.cos(t),0,radius*.78*math.sin(t)) for t in np.arange(24)*math.tau/24]
        if n.startswith('Bend'):coords=coords[::6]
        if n.startswith('Reach'):coords=coords[::3]
        size=len(coords)
        verts=coords+[(0,0,-.06),(0,0,.06),(-.06,0,0),(.06,0,0)]
        me=bpy.data.meshes.new('WGT.'+n)
        me.from_pydata(verts,[(i,(i+1)%size) for i in range(size)]+[(size,size+1),(size+2,size+3)],[])
        ob=bpy.data.objects.new(me.name,me)
        bpy.data.collections['03    SHAPES'].objects.link(ob);ob.hide_set(True);ob.hide_render=True
        b.custom_shape=ob;b.use_custom_shape_bone_size=False;b.custom_shape_wire_width=2.6
        c=b.bone.color;c.palette='CUSTOM';c.custom.normal=col;c.custom.select=(.3,1,.64);c.custom.active=(1,1,1)
        b['Guide']=lab
        return b
    control('Spine',.47,(1,.7,.12),'Lean, sway and position the trunk')
    control('Chest',.33,(1,.7,.12),'Twist the ribcage or breathe')
    for side,sign in SIDES:
        u='.'+side
        col=(1,.32,.12) if sign<0 else (.1,.82,1)
        control('Lift'+u,.24,col,'Move the clavicle and shoulder socket')
        control('Bend'+u,.26,col,'Elbow pole, keep it off the shoulder to wrist line')
        wrist=control('Reach'+u,.33,col,'Move this wrist freely in world axes and rotate the hand')
        wrist.rotation_mode='QUATERNION'
        for n in ('Upper','Fore','Palm','Advance'):
            b=pb[n+u];b.bone.hide=True;geo_group.assign(b.bone)
        ik=pb['Fore'+u].constraints.new('IK')
        ik.name='Arm • wrist and elbow';ik.target=r;ik.subtarget=wrist.name;ik.chain_count=2
        ik.pole_target=r;ik.pole_subtarget='Bend'+u;ik.pole_angle=0;ik.use_stretch=False
        palm=pb['Palm'+u]
        cp=palm.constraints.new('COPY_LOCATION');cp.target=r;cp.subtarget='Fore'+u;cp.head_tail=1.
        prop(r,'lensPush_'+side,0,-1,1,'Reach depth trim, positive brings the wrist toward the camera')
        drive(pb['Advance'+u].driver_add('location',1),r,'-.6*p',p=f'["lensPush_{side}"]')
        gestures(r,wrist,side,sign,geo_group)
    face=pb['Face']
    prop(face,'lensFollow',.91,0,1,'Look at the camera. Lower for a hand glance, zero for full Gaze control.')
    for side,sign in SIDES:
        eye=scene.objects['Eye.'+side]
        look=eye.constraints.new('DAMPED_TRACK');look.name='Eye contact • optical center'
        look.target=scene.camera;look.track_axis='TRACK_NEGATIVE_Y'
        drive(look.driver_add('influence'),r,'focus',focus=face.path_from_id()+'["lensFollow"]')
    create_skin(scene,r)
    scene['Rig version']='FaceStudio 04 • Screen Reach'
    for b in a.bones:b.select=False
    a.bones.active=a.bones['Reach.R'];a.bones.active.select=True
    return r

def create_skin(s,r):
    # The CC0 body, arms, palm and digits share a single weighted mesh. Coordinates are Y-up in the source.
    faces=[];grp=None
    for line in hd.raw:
        if line.startswith('g '):grp=line[2:].strip()
        if grp!='body' or not line.startswith('f '):continue
        f=[int(k.split('/')[0])-1 for k in line.split()[1:]]
        q=hd.verts[f];cx,cy,cz=q.mean(0)
        if cy>5.885 or cy<1.14 and abs(cx)<2.85:continue
        faces.append(f)
    used=sorted({i for f in faces for i in f})
    ix={idx:i for i,idx in enumerate(used)}
    polys=[[ix[k] for k in f] for f in faces]
    verts=locate(hd.verts[used])
    # Smooth the fitted shirt across the chest and around the collar.
    x,y,z=verts.T
    body=(np.abs(x)<1.5)&(z<-1.76)&(y<-.3)
    y[body]=-.3+(y[body]+.3)*.82
    # Relax the cloth over the ribcage, ending on a continuous shoulder line.
    from collections import Counter
    count=Counter(tuple(sorted((i,j))) for f in polys for i,j in zip(f,f[1:]+f[:1]))
    edge={k for pair,n in count.items() if n==1 for k in pair if verts[k,2]>-1.34 and abs(verts[k,0])<1.34}
    adj=[set() for _ in verts]
    for i,j in count:adj[i].add(j);adj[j].add(i)
    ids=[i for i,(a,b,c) in enumerate(verts) if abs(a)<1.39 and -4.76<c<-1.31 and b<-.18]
    for _ in range(10):
        verts[ids]=.38*verts[ids]+.62*np.array([np.mean(verts[list(adj[i])],axis=0) for i in ids])
    # Bridge the center front with one fabric surface, blending into the side seams.
    def ease(a):
        t=np.clip(a,0.,1.)
        return t*t*(3.-2.*t)
    cloth=ease((-z-1.73)/.89)*ease((1.45-np.abs(x))/.54)*ease((-.10-y)/.42)
    profile=-.81+.27*(x/1.25)**2-.14*np.exp(-((z+3.23)/.87)**2)
    y+=cloth*(profile-y)
    for i in edge:
        a,b,z0=verts[i];t=math.atan2(b+.055,a)
        verts[i]=(.655*math.cos(t),.57*math.sin(t),-1.15+.045*math.sin(t))
    me=bpy.data.meshes.new('Sleeves, torso and fingers')
    me.from_pydata(verts.tolist(),[],polys);me.update()
    obj=bpy.data.objects.new('Reach • Figure',me)
    s.collection.objects.link(obj);obj.hide_select=True
    me.materials.append(mat('Jersey  /  deep petrol',(.034,.13,.146),.74))
    me.materials.append(s.objects['ICT.Head'].data.materials[0])
    me.materials.append(mat('Knit hem  /  ocean',(.065,.235,.242),.74))
    for poly in me.polygons:
        poly.use_smooth=True
        a,b,c=poly.center
        reach=(abs(a)-4.312)*.523+(b+1.597)*(-.719)+(c+4.568)*(-.46)
        if abs(a)>3.39 and reach>-.22:poly.material_index=1
        elif abs(a)>3.39 and reach>-.43:poly.material_index=2
    def key_name(k):
        u=k[-2:];n=k[:-2]
        if n in ('clavicle','shoulder01'):return 'Lift'+u
        if n.startswith('upperarm'):return 'Upper'+u
        if n.startswith('lowerarm'):return 'Fore'+u
        if n.startswith('finger'):
            i,j=n[6:].split('-')
            return 'Grip.'+hd.digits[int(i)-1]+'.'+j+u
        if n.startswith('metacarpal') or n=='wrist':return 'Palm'+u
        if k in ('spine04','spine03','spine05','root'):return 'Spine'
        return 'Chest'
    weights={}
    for k,ww in hd.weights.items():
        mapped=key_name(k)
        group=weights.setdefault(mapped,{})
        for idx,w in ww:
            if idx in ix:group[ix[idx]]=group.get(ix[idx],0.)+w
    for n,values in weights.items():
        if not values:continue
        g=obj.vertex_groups.new(name=n)
        for idx,w in values.items():
            if w>1e-5:g.add([idx],float(w),'REPLACE')
    arm=obj.modifiers.new('Upper body  /  IK','ARMATURE');arm.object=r;arm.use_deform_preserve_volume=True
    sub=obj.modifiers.new('Fabric and hands','SUBSURF');sub.levels=1;sub.render_levels=2
    # A knit roll follows the actual mesh boundary at the neck.
    from collections import Counter
    count=Counter(tuple(sorted((i,j))) for f in polys for i,j in zip(f,f[1:]+f[:1]))
    ring=sorted(edge,key=lambda k:math.atan2(verts[k,1]+.06,verts[k,0]))
    curve=bpy.data.curves.new('Crew piping','CURVE');curve.dimensions='3D';curve.bevel_depth=.064;curve.bevel_resolution=4
    sp=curve.splines.new('NURBS');sp.points.add(len(ring)-1)
    for p,k in zip(sp.points,ring):p.co=(*verts[k],1)
    sp.order_u=4;sp.use_cyclic_u=True
    trim=bpy.data.objects.new('Collar • knit trim',curve);s.collection.objects.link(trim);curve.materials.append(me.materials[2])
    trim.parent=r;trim.parent_type='BONE';trim.parent_bone='Chest'
    trim.matrix_parent_inverse=(r.matrix_world @ r.data.bones['Chest'].matrix_local @ Matrix.Translation((0,.25,0))).inverted()
    trim.hide_select=True

def gestures(r,wrist,side,sign,group):
    """Finger orientations interpolate shortest-arc local quaternions in a palm frame."""
    ref=hand_frame(sign)
    prop(wrist,'point',0,0,1,'Index forward, supporting fingers folded')
    prop(wrist,'pinch',0,0,1,'Bring thumb and index pads into opposition')
    prop(wrist,'spread',0,-1,1,'Fan all five fingers or close the gaps')
    def directions(i,preset):
        if i==0:
            return {
             'relax':[(.61,-.37,.69),(.38,-.45,.79),(.32,-.53,.78)],
             'point':[(.54,-.56,.62),(-.1,-.61,.79),(-.72,-.49,.52)],
             'close':[(.60,-.73,.33),(.10,-.69,.71),(-.16,-.17,.965)],
             'fan':[(.94,-.20,.29),(.78,-.22,.59),(.62,-.21,.76)],
             'curl':[(.27,-.84,.46),(-.54,-.62,.56),(-.8,-.16,.57)]}[preset]
        if i==1 and preset=='close':
            return [(.21,-.85,.48),(.03,-.99,-.12),(0,-.71,-.71)]
        angles={'relax':(7,15,23),'point':(64,143,193),'close':(54,119,170),
                'fan':(-4,1,4),'curl':(73,158,218)}[preset]
        if i==1 and preset=='point':angles=(0,2,5)
        fan=([0,17,3,-10,-26] if preset=='fan' else [0,4,0,-4,-10])[i]
        if preset in ('curl','point','close'):fan=0
        return [Euler((math.radians(a),math.radians(fan),0),'XYZ').to_matrix()@Vector((0,0,1)) for a in angles]
    for i,dig in enumerate(hd.digits):
        prop(wrist,'bend'+dig,0,-1,1,'Additional curl for '+dig)
        prop(wrist,'fan'+dig,0,-1,1,'Additional spread for '+dig)
        profiles={}
        for preset in ('relax','point','close','fan','curl'):
            poses=[];par=Quaternion()
            for j,v in enumerate(directions(i,preset),1):
                pb=r.pose.bones[f'Grip.{dig}.{j}.'+side];pb.bone.hide=True;group.assign(pb.bone)
                p=pb.bone
                direction=ref@Vector((-sign*v[0],v[1],v[2]))
                q=(par@(p.tail_local-p.head_local)).rotation_difference(direction)@par
                basis=p.matrix_local.to_quaternion()
                local=basis.inverted()@par.inverted()@q@basis
                if preset!='relax' and local.dot(profiles['relax'][j-1])<0:local.negate()
                poses.append(local);par=q
            profiles[preset]=poses
        for j in range(3):
            pb=r.pose.bones[f'Grip.{dig}.{j+1}.'+side]
            pb.rotation_mode='QUATERNION'
            a,p,c,f,u=[profiles[k][j] for k in ('relax','point','close','fan','curl')]
            paths={var:wrist.path_from_id()+'["'+name+'"]' for var,name in [('p','point'),('c','pinch'),('s','spread'),('d','bend'+dig),('t','fan'+dig)]}
            for axis in range(4):
                expr=f'{a[axis]:.7f}+p*({p[axis]-a[axis]:.7f})+c*({c[axis]-a[axis]:.7f})+((1-p-c)*s+t)*({f[axis]-a[axis]:.7f})+d*({u[axis]-a[axis]:.7f})'
                drive(pb.driver_add('rotation_quaternion',axis),r,expr,**paths)

def studio(s):
    cam=s.camera;cam.location=(0,-5.94,.35)
    cam.rotation_euler=(Vector((0,-.10,-1.13))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=34.4;cam.data.shift_y=0;cam.data.clip_start=.028;cam.data.dof.use_dof=False
    bg=s.objects['Backdrop'];bg.location=(.72,3,-.9)
    ramp=next(n for n in bg.data.materials[0].node_tree.nodes if n.type=='VALTORGB').color_ramp
    for el,c in zip(ramp.elements,((.14,.395,.475,1),(.025,.111,.186,1),(.005,.017,.055,1))):el.color=c
    s.render.resolution_x=810;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.frame_start=1;s.frame_end=288;s.render.fps=24;s.render.fps_base=1
    settings=[('01   Softbox',(-4.3,-6.8,4.35),5.4,770,(1.,.836,.71)),('02   Bounce',(4.7,-5,1.4),4.7,445,(.64,.84,1.)),('04   Kicker',(-2.8,1,2.8),3.2,400,(.4,.87,1)),('03   Edge',(3.1,.6,2.),2.35,450,(1,.56,.34))]
    for name,loc,size,power,col in settings:
        o=s.objects[name];o.location=loc;o.data.energy=power;o.data.color=col;o.data.size=size
        o.rotation_euler=(Vector((0,-.61,-.42))-o.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath='//renders/FaceStudio-Reach_'
    for ar in bpy.context.screen.areas:
        if ar.type=='VIEW_3D':
            space=ar.spaces.active;space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=7
            space.shading.color_type='MATERIAL'
            space.overlay.show_floor=False

def put(r,side,pos,angles,point=0.,spread=0.,pinch=0.,bend=0.,frame=None):
    target=r.pose.bones['Reach.'+side]
    target.location=Vector(pos)-target.bone.head_local
    rot=Euler(tuple(map(math.radians,angles)),'XYZ').to_quaternion()@hand_frame(-1 if side=='R' else 1).to_quaternion().inverted()
    if rot.dot(target.rotation_quaternion)<0:rot.negate()
    target.rotation_quaternion=rot
    props={'point':point,'spread':spread,'pinch':pinch}
    props.update({'bend'+d:bend for d in hd.digits})
    for k,v in props.items():target[k]=float(v)
    if frame:
        for k in ['location','rotation_quaternion']+['["'+n+'"]' for n in props]:
            target.keyframe_insert(data_path=k,frame=frame,group=target.name)
    r.update_tag()

def create():
    if not bpy.app.background:
        raise RuntimeError('Build the master in a fresh background Blender process.')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'FaceStudio-Dance.blend'), use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;r=rig_body(s);studio(s)
    for side,sign in SIDES:
        put(r,side,(sign*1.80,-1.31,-5.79),(153,0,-sign*76),bend=.12)
    s.frame_set(1);bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode='POSE')
    bpy.data.texts.new('04    •   Reach controls').write("""SCREEN REACH   /   04
Reach.R and Reach.L move the wrist in 3D. G to move, R to rotate.
Use the diamond Bend as an elbow pole and Lift to move the shoulder.
Spine and Chest control the lean and rib cage. Head builds on top.
Under Bone Properties / Custom Properties on Reach use point, spread and pinch.
For a single digit use its bend and fan sliders. Animate the two hands independently.
The Face bone's lensFollow holds eye contact with the active portrait camera.
Use Gaze when lensFollow is low. On FaceRig use lensPush_R or lensPush_L
for a small depth trim. A positive value brings that hand toward the lens.
The IK chain stops at arm length. Bring the shoulder forward to reach farther.
This version uses the full figure's hands. The earlier cheek puppets are hidden.
Use the separate Hands or Dance master for a deforming cheek grip.
Upper body and fingers adapted from MakeHuman CC0 base, skeleton and weights.
""")
    guide=bpy.data.texts['00   •   Start here']
    guide.from_string('''SCREEN REACH   /   FACE STUDIO 04

Use File > Save As to make an editable copy. Press Space to play a take.
In Pose Mode, select Reach.R or Reach.L. G moves the wrist and R rotates the palm.
Bone Properties > Custom Properties contains the hand controls.
Read the internal Reach controls note for the shoulder, elbow and finger controls.
Use the separate Hands or Dance master for the original cheek pull lesson.
From the project directory, python3 run.py reach opens a copy with the Reach sidebar.
''')
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'FaceStudio-Reach.blend'),compress=True,relative_remap=False)
    return s,r

if __name__=='__main__':create()
