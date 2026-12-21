"""Add an articulated pair of hands, pose controls and contact shapes to a copy of FaceStudio."""
from pathlib import Path
import sys,math,bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from channels import ROOT, HAND_PROPS, LIMITS
import hand_data as hd
from mathutils import Vector, Matrix, Quaternion

if not bpy.app.background:raise RuntimeError('Run in a background Blender process')
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'FaceStudio.blend'))
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
r=s.objects['FaceRig'];head=s.objects['ICT.Head']
bpy.context.view_layer.objects.active=r
bpy.ops.object.mode_set(mode='EDIT')
a=r.data
sides=[('L',1),('R',-1)]
def bone(name,p,q,parent,deform=False):
    b=a.edit_bones.new(name)
    b.head=p;b.tail=q;b.parent=a.edit_bones[parent];b.use_deform=deform
    return b
for side,sign in sides:
    mir=np.array([sign,1,1]); suffix='.'+side
    bone('Hand'+suffix,mir*[.99,-1.56,-.88],mir*[.99,-1.46,-.88],'Head')
    bone('Wrist'+suffix,mir*hd.wrist,mir*(hd.wrist+[0,.1,0]),'Hand'+suffix,True)
    for d in hd.digits:
        par='Wrist'+suffix
        for i,(p,q) in enumerate(hd.joints[d],1):
            name=f'{d}.{i}'+suffix
            bone(name,p*mir,q*mir,par,True)
            par=name
bpy.ops.object.mode_set(mode='OBJECT')
ctrl=a.collections.new('Hands  /  controls')
deform=a.collections.new('Hands  /  articulation')
cast=bpy.data.collections.new('04    HANDS');s.collection.children.link(cast)
wg=bpy.data.meshes.new('WGT.Hand')
wg.from_pydata([(-.19,0,0),(-.14,0,.08),(.14,0,.08),(.19,0,0),(.14,0,-.08),(-.14,0,-.08),(0,0,.045),(0,0,-.045),(-.045,0,0),(.045,0,0)],[(i,(i+1)%6) for i in range(6)]+[(6,7),(8,9)],[])
widget=bpy.data.objects.new('WGT.Hand',wg)
bpy.data.collections['03    SHAPES'].objects.link(widget);widget.hide_set(True);widget.hide_render=True
pb=r.pose.bones
def drive(fcurve,side,expr):
    import re
    drv=fcurve.driver;drv.type='SCRIPTED'
    for var,prop in [('u','handRaise'),('h','handPinch'),('p','cheekPull'),('s','faceSquish')]+[(d.lower(),'curl'+d) for d in hd.digits]:
        if not re.search(r'\b'+var+r'\b',expr):continue
        v=drv.variables.new();v.type='SINGLE_PROP';v.name=var
        t=v.targets[0];t.id=r;t.data_path=pb['Hand.'+side].path_from_id()+'["'+prop+'_'+side+'"]'
    drv.expression=expr
def f(n):return f'{n:.6f}'

# Custom corrective shapes. Apply to the skin only. The teeth, inner gums and eyeballs
# do not stretch. Split lower-face motion across the midline to support one-sided pulls.
raw=np.empty(len(head.data.vertices)*3,dtype=np.float32)
head.data.shape_keys.key_blocks['Basis'].data.foreach_get('co',raw)
base=raw.reshape((-1,3))
def soft(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
for side,sign in sides:
    suf='.'+side
    b=pb['Hand'+suf];ctrl.assign(b.bone);b.custom_shape=widget;b.use_custom_shape_bone_size=False
    b.lock_scale=(True,)*3;b.rotation_mode='XYZ';b.custom_shape_wire_width=2.3
    b.bone.color.palette='CUSTOM'
    b.bone.color.custom.normal=(.11,.81,1) if sign>0 else (1,.44,.22)
    b.bone.color.custom.select=(.71,1,.83);b.bone.color.custom.active=(1,1,1)
    for prop,owner in HAND_PROPS.items():
        if owner!=b.name:continue
        b[prop]=0.
        lo,hi=LIMITS[prop]
        b.id_properties_ui(prop).update(default=0.,min=lo,max=hi,description=prop.split('_')[0]+' • '+('Left' if sign==1 else 'Right'))
    mirror=np.array([sign,1,1])
    me=bpy.data.meshes.new('Hand'+suf)
    me.from_pydata((hd.points*mirror).tolist(),[],hd.polys if sign==1 else [p[::-1] for p in hd.polys])
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    me.update()
    obj=bpy.data.objects.new('Hand'+suf,me)
    cast.objects.link(obj);obj.hide_select=True
    me.materials.append(head.data.materials[0])
    Q=[hd.rotations(sign,pose) for pose in [hd.ready,hd.close,hd.press]]
    for key,weights in hd.skin.items():
        vg=obj.vertex_groups.new(name=key+suf)
        for i,w in weights.items():
            if w>1e-6:vg.add([i],float(w),'REPLACE')
        bp=pb[key+suf]
        deform.assign(bp.bone);bp.bone.hide=True
        bp.rotation_mode='QUATERNION'
        # Convert the desired parent-space turns to each joint's original local axes.
        basis=bp.bone.matrix_local.to_quaternion()
        q0,q1,q2=[basis.inverted()@q[key]@basis for q in Q]
        for q in [q1,q2]:
            if q.dot(q0)<0:q.negate()
        curl=None
        if key!='Wrist':
            digit,segment=key.split('.')
            curl=digit.lower()
            axis=Vector(hd.B[:,0]*[1,sign,sign])
            if digit=='Thumb':axis=Vector((0,-sign,0))
            angle=[.33,.49,.39][int(segment)-1]
            delta=Quaternion(basis.inverted()@axis,angle)
            cq=q0@delta
        for i in range(4):
            expr=f(q0[i])+'+h*('+f(q1[i]-q0[i])+')+s*('+f(q2[i]-q0[i])+')'
            if curl:expr+='+'+curl+'*('+f(cq[i]-q0[i])+')'
            drive(bp.driver_add('rotation_quaternion',i),side,expr)
    wrist=pb['Wrist'+suf]
    for i in range(3):
        expr='(1-u)*('+f([.18,-.24,-2.81][i])+')+p*('+f(hd.reach[i])+')+s*('+f((hd.press_wrist-hd.wrist)[i])+')'
        if i==0:expr=f'{sign}*('+expr+'+.46*s*(1-s)+.4*u*(1-u))'
        # Arc the fingertips in front of the skin as the palm turns toward the cheek.
        # The offset vanishes at both the open pose and full compression.
        if i==1:expr+='-.28*u*(1-u)-.36*s*(1-s)+.081*h-.112*h*p-s*s*(1-s)*(1.73-.75*s)'
        drive(wrist.driver_add('location',i),side,expr)
    arm=obj.modifiers.new('Wrist and fingers','ARMATURE')
    arm.object=r;arm.use_deform_preserve_volume=True
    mod=obj.modifiers.new('Skin','SUBSURF');mod.levels=1;mod.render_levels=2
    x=sign*base[:,0];y=-base[:,1];z=base[:,2]
    m=soft((y-.29)/.48)*soft(x/.24)*soft((.19-z)/.22)*soft((z+.85)/.29)
    m[9409:]=0.
    def bell(cx,cz,wx,wz):
        return np.exp(-((x-cx)/wx)**2-((z-cz)/wz)**2)
    pin=bell(.47,-.245,.166,.144)*m
    stretch=bell(.47,-.26,.39,.256)*m
    press=bell(.58,-.25,.41,.355)*m
    def target(name,delta,expression):
        k=head.shape_key_add(name=name+suf,from_mix=False)
        value=np.ascontiguousarray(base+np.stack(delta,axis=1)*mirror,dtype=np.float32)
        k.data.foreach_set('co',value.ravel())
        drive(k.driver_add('value'),side,expression)
    target('Grip',(.014*pin,-.085*pin,-.21*(z+.25)*pin),'h')
    target('Pull',(.311*stretch,-.067*stretch,.045*stretch),'p')
    target('Squish',(-.12*press,-.107*press*bell(.30,-.24,.25,.26),.095*press),'s')
    # Catch a narrow fold between the contact pads, with rounded edges by the lips.
    target('Gather',(.019*pin,-.047*pin,-.09*(z+.25)*pin),'h*p')
s['Rig version']='FaceStudio 2.0 • ICT-FaceKit Light and articulated hands'
s.camera.data.lens=79
s.camera.data.shift_y=-.023
s.render.resolution_x=1080;s.render.resolution_y=1350
s.frame_end=144
bpy.data.texts.new('01   •   Hand controls').write("""Select the cyan or orange wrist hexagon, Hand.L or Hand.R. Under Bone > Custom Properties:
Raise both to 1, then Pinch to 1 and Pull to 1. Bring Pull and Pinch to zero before Squish.
Lower after releasing the face. Curl controls add finger offsets. The side-specific shape keys
are authored contact poses, not collision physics. Use the same FaceRig action as the face.
Hand geometry and skinning adapted from MakeHuman CC0 base, default skeleton and weights.
https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data
© 2020–21 Data Collection AB, Joel Palmius and Jonas Hauquier.""")
bpy.ops.object.mode_set(mode='POSE')
for b in a.bones:b.select=False
a.bones.active=a.bones['Hand.L'];a.bones.active.select=True
s.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'FaceStudio-Hands.blend'),compress=True)
