"""FaceStudio 05. Animate a real POV camera and two independent grip sockets."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector,Euler
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reach_rig import ROOT,SIDES,put,hand_frame,prop,drive
from screen_reach import move
import grab_face,take
MASTER=ROOT/'FaceStudio-Camera.blend'
POS=(0,-5.94,.35)
# Signless wrist offset in the camera's coordinate system and local palm euler angles.
SOCKET=(1.71,2.10,-.18,42,-46,117)
DIALS=[('truck',-2,2,'Slide right in world X'),('dolly',-2,1.5,'Push in toward the actor'),
       ('lift',-1,1,'Raise the camera'),('pitch',-25,25,'Tilt the view up in degrees'),
       ('pan',-30,30,'Pan left in degrees'),('roll',-55,55,'Roll about the optical axis in degrees')]
# Camera translation XYZ and pitch/pan/roll. Control points are all in degrees.
CAM=[
(1,0,0,0,0,0,0),(78,0,0,0,0,0,0),
(85,-.047,.045,-.015,.16,.06,1.6),(88,-.02,.01,.01,0,0,.25),
(91,.043,.07,.01,.3,-.15,-1.35),(96,0,.1,0,.3,0,-.2),
(102,.01,.19,.028,.5,0,1.4),
(115,-.06,.47,.048,2.8,-.6,-15.2),(121,-.065,.57,.05,3.3,-.6,-18.5),
(127,-.06,.53,.045,3.2,-.5,-17.3),(134,-.02,.61,.035,3.6,-.1,-17.9),
(143,0,.49,.014,2.1,0,-9),(148,.014,.39,.02,1.6,0,-6.2),
(151,.15,.52,-.08,2.85,1.1,6.3),(154,-.115,.31,.062,1.2,-.75,-5.6),
(157,.053,.40,-.03,2.1,.24,2.4),(160,.025,.33,0,1.65,0,1.1),
(163,-.165,.5,.075,1.4,-1.05,-7.4),(166,.11,.27,-.065,2.32,.78,5.1),
(169,-.052,.41,.02,1.57,-.23,-2.75),(172,.02,.33,0,1.76,.05,1.3),
(177,-.01,.36,0,1.5,0,-.45),(181,0,.35,0,1.5,0,0),
(200,0,.35,0,1.5,0,0),(204,0,.36,0,1.5,0,0),(205,.018,.22,-.038,1.08,.4,1.04),
(207,-.014,.39,.028,1.82,-.1,-.64),(210,0,.325,0,1.48,0,.2),
(214,0,.34,0,1.5,0,0),(221,0,.39,0,1.8,0,0),
(224,0,.44,.03,2.13,0,-1.1),(230,0,-.74,.064,1.28,0,.82),
(235,0,-1.36,.01,.8,0,-.5),(238,0,-1.24,.01,.78,0,0),(240,0,-1.24,.01,.78,0,0)]
# Spine, chest and shoulder anticipation.
BODY=[(1,0,0,0,0,0),(15,.04,.11,2,.03,0),(32,-.07,.48,-3.1,0,.05),
 (43,-.03,.42,-2,.08,.015),(51,.05,.06,2,-.06,-.05),
 (63,.03,.21,3,.13,.055),(76,.016,.47,2,.22,.18),
 (85,-.03,.54,2.4,.30,.18),(91,0,.48,-1.4,.22,.30),(97,0,.38,0,.23,.22),
 (110,.035,.28,-2,.19,.25),(121,.06,.4,-3,.10,.29),(135,.03,.38,-2,.12,.29),
 (147,-.055,.11,0,.15,.26),(151,.025,.08,2,.33,.17),(157,.045,.28,1,.19,.21),
 (163,-.05,.03,-2,.2,.32),(168,.04,.23,1,.24,.19),(174,0,.11,0,.21,.21),
 (181,0,.18,0,.19,.22),(190,.055,.14,4,.10,.19),(199,.08,.32,6,.22,.18),
 (205,.115,.58,8,.27,.2),(211,.1,.29,4,.17,.2),(217,.06,.28,1,.13,.17),
 (223,0,.31,0,.16,.2),(228,0,.68,0,.27,.28),(232,0,.5,0,.17,.18),
 (237,0,.1,0,.04,.03),(240,0,.07,0,0,0)]
# Relative to the initial camera position, apart from the first body-space keys.
# f, outward offset, depth, height, palm tilt, bank, turn, point, spread, curl, grip
START=[
 (1,1.73,-1.17,-5.82,149,-12,-65,0,0,.15,0),
 (31,1.75,-1.63,-5.54,145,-14,-66,0,0,.14,0),
 (46,1.83,-1.22,-5.48,138,-13,-58,0,0,.16,0),
 (53,1.67,-1.99,-4.11,98,-16,-33,0,.11,.16,0),
 (60,1.27,-2.21,-2.41,39,-8,0,0,.42,.025,0),
 (67,1.00,-2.56,-1.28,10,2,5,0,.73,0,0),
 (72,1.08,-2.94,-1.00,10,1,13,0,.58,.02,0),
 (77,1.34,-3.34,-.69,17,3,24,0,.28,.10,.05),
 (81,1.52,-3.61,-.56,31,-13,53,0,.22,.31,.55),
 (85,1.61,-3.85,-.38,33,-22,78,0,.12,.55,1)]
END=[
 (181,1.59,-3.52,-.36,40,1,67,0,.12,.55,1),
 (218,1.59,-3.52,-.36,40,1,67,0,.12,.55,1),
 (224,1.59,-3.52,-.36,40,1,67,0,.12,.55,1),
 (228,1.58,-3.96,-.4,32,-13,55,0,.17,.37,.72),
 (231,1.44,-4.16,-.65,24,4,30,0,.58,.03,.08),
 (235,1.43,-3.99,-1.17,13,3,10,0,.7,0,0),
 (240,1.52,-3.27,-2.13,34,-3,3,0,.40,.05,0)]
TAP=[
 (181,1.59,-3.52,-.36,40,1,67,0,.12,.55,1),
 (186,1.43,-3.24,-.66,27,4,43,0,.19,.31,.32),
 (191,1.14,-2.68,-1.22,24,5,22,.43,.19,.05,0),
 (196,.94,-2.63,-1.22,33,0,16,1,0,0,0),
 (200,.75,-2.91,-1.04,44,-4,12,1,0,0,0),
 (203,.645,-3.30,-.886,53,-4,14,1,0,0,0),
 (205,.612,-3.90,-.619,60,-4,14,1,0,0,0),
 (207,.652,-3.19,-.862,52,-4,14,1,0,0,0),
 (211,.92,-2.81,-1.04,37,0,18,.78,.1,.04,0),
 (215,1.27,-3.1,-.87,21,4,27,.15,.28,.19,.12),
 (219,1.53,-3.45,-.54,35,0,50,0,.21,.4,.71),
 (222,1.59,-3.52,-.36,40,1,67,0,.12,.55,1)]
def add(s,name,loc,parent=None,kind='PLAIN_AXES',size=.2):
    obj=bpy.data.objects.new(name,None)
    s.collection.objects.link(obj)
    obj.parent=parent;obj.location=loc
    obj.empty_display_type=kind;obj.empty_display_size=size
    return obj
def controls(s,r):
    root=add(s,'Camera Grip',POS,None,'CIRCLE',.38)
    root.show_in_front=True
    for k,lo,hi,tip in DIALS:prop(root,k,0,lo,hi,tip)
    base=add(s,'Optical axis',(0,0,0),root)
    base.rotation_mode='YXZ'
    for i,(k,*_) in enumerate(DIALS):
        path='location' if i<3 else 'rotation_euler'
        axis=[0,1,2,0,2,1][i]
        expr=['v','v','v','(-14.222+v)*0.01745329252','v*0.01745329252','v*0.01745329252'][i]
        drive(base.driver_add(path,axis),root,expr,v='["'+k+'"]')
    cam=s.camera;cam.parent=base;cam.location=(0,0,0);cam.rotation_euler=(math.pi/2,0,0)
    for side,sign in SIDES:
        x,d,h,a,b,c=SOCKET
        socket=add(s,'Grip socket.'+side,(sign*x,d,h),base,'CUBE',.145)
        socket.rotation_mode='QUATERNION'
        socket.rotation_quaternion=Euler(tuple(map(math.radians,(a,-sign*b,-sign*c))),'XYZ').to_quaternion()@hand_frame(sign).to_quaternion().inverted()
        wrist=r.pose.bones['Reach.'+side]
        prop(wrist,'cameraGrip',0,0,1,'Stick the wrist to this side of the moving camera')
        lock=wrist.constraints.new('COPY_TRANSFORMS')
        lock.name='Grab the camera';lock.target=socket
        lock.owner_space=lock.target_space='WORLD'
        drive(lock.driver_add('influence'),r,'g',g=wrist.path_from_id()+'["cameraGrip"]')
    return root
def strips(s):
    # Fixed studio practicals make rotation legible against the real horizon.
    for i,x in enumerate((-2.8,2.8)):
        mat=bpy.data.materials.new('Studio strip '+str(i));mat.use_nodes=True
        node=mat.node_tree.nodes.new('ShaderNodeEmission')
        node.inputs[0].default_value=(.095,.59,.76,1) if not i else (.91,.47,.22,1)
        node.inputs[1].default_value=1.18
        mat.node_tree.links.new(node.outputs[0],mat.node_tree.nodes.get('Material Output').inputs[0])
        for j,w in enumerate((.052,.012)):
            side=1 if x>0 else -1
            a=x+side*j*.165
            mesh=bpy.data.meshes.new('Strip')
            mesh.from_pydata([(a-w,2.87,-10),(a+w,2.87,-10),(a+w,2.87,10),(a-w,2.87,10)],[],[(0,1,2,3)])
            obj=bpy.data.objects.new('Studio practical',mesh)
            s.collection.objects.link(obj);mesh.materials.append(mat)
            obj.visible_shadow=obj.visible_diffuse=obj.visible_glossy=False
def curves(obj):
    for curve in obj.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation='BEZIER';key.handle_right_type=key.handle_left_type='AUTO_CLAMPED'
        curve.update()
def animate(s,r,name):
    root=s.objects['Camera Grip']
    p=grab_face.shot()
    take.bake(s,r,p,name)
    arms={}
    for f,*vals in CAM:
        for (k,*_),value in zip(DIALS,vals):
            root[k]=float(value);root.keyframe_insert(data_path='["'+k+'"]',frame=f,group='Camera')
    curves(root)
    pb=r.pose.bones
    for f,x,lean,turn,rise,other in BODY:
        move(pb['Spine'],f,(x,-.49*lean,-.17*abs(lean)),(6.4*lean,0,.38*turn))
        move(pb['Chest'],f,(0,-.04*lean,0),(1.2*lean,-.09*turn,.62*turn))
        move(pb['Lift.R'],f,(.011*turn,-.016*turn,rise))
        move(pb['Lift.L'],f,(0,0,other))
    for side,sign in SIDES:
        w=pb['Reach.'+side]
        keys=[(f+(6 if sign>0 and f>=46 else 0),*v) for f,*v in START]
        keys+=END if sign>0 else TAP+END[2:]
        arms[side]=keys
        for f,x,y,z,a,b,c,pt,sp,bend,grip in keys:
            put(r,side,(sign*x,y,z),(a,-sign*b,-sign*c),pt,sp,0,bend,frame=f)
            w['cameraGrip']=float(grip)
            w.keyframe_insert(data_path='["cameraGrip"]',frame=f,group=w.name)
        for f,x,y,z in [(1,3.05,.55,-3.7),(45,3.1,.25,-3.5),(67,3.5,-.5,-3.55),
                      (85,3.77,-2.02,-3.3),(121,3.68,-1.9,-3.23),(188,3.59,-1.78,-3.1),
                      (205,3.44,-1.73,-3.3),(230,3.42,-2.32,-3.42),(240,3.52,-1.62,-3.6)]:
            b=pb['Bend.'+side]
            move(b,f,Vector((sign*x,y,z))-b.bone.head_local)
    for f,v in [(1,.95),(36,.94),(58,.43),(65,.79),(73,.97),(183,.95),(193,.33),(201,.93),(240,.94)]:
        pb['Face']['lensFollow']=float(v);pb['Face'].keyframe_insert(data_path='["lensFollow"]',frame=f,group='Face')
    curves(r)
    return dict(face=p,body=BODY,camera=CAM,controls=[d[0] for d in DIALS],sockets=SOCKET,arms=arms)


def create():
    if not bpy.app.background:
        raise RuntimeError('Build the master in a fresh background Blender process.')
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'FaceStudio-Reach.blend'), use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;r=s.objects['FaceRig']
    s.frame_start=1;s.frame_end=240;s['Rig version']='FaceStudio 05 • Camera Grab'
    controls(s,r);strips(s)
    s.render.filepath='//renders/FaceStudio-Camera_'
    bpy.data.texts.new('05   •   Camera controls').write("""CAMERA GRAB  /  05
Camera Grip is an empty at the POV camera. Use Object Properties > Custom Properties to animate
truck, dolly, lift, pitch, pan and roll. Dolly moves the camera in space at a constant focal length.
The Grip socket empties are children of the moving camera rig. Adjust them in local space.
In Pose Mode, key cameraGrip under Bone Properties on Reach.R and Reach.L separately.
0 hands the wrist back to you. 1 follows the corresponding grip socket, even as the camera rolls.
Adjust bend and fan per digit to change the grip. The elbow poles still work during contact.
The tap uses a free wrist and point while the other wrist follows its socket.
With a wrist locked, inspect the fingers. In this example they curve into empty space.
There is no camera housing or collision solver. The wrist lock alone cannot prove contact.
""")
    s.frame_set(1);bpy.context.view_layer.update()
    guide=bpy.data.texts['00   •   Start here']
    guide.from_string('''CAMERA GRAB   /   FACE STUDIO 05

Use File > Save As to make an editable copy. Press Space to play a take.
See the Camera controls text block to change the roll, sockets and wrist locks.
Try frame 121 and inspect the curled fingers. What surface do they touch?
The scene demonstrates the difference between following a target and selling a grip.
Run python3 run.py camera from the project folder to open a copy with its sidebar.
''')
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER),compress=True,relative_remap=False)


if __name__ == '__main__':
    create()
