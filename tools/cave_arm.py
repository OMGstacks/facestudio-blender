"""Experiment 08. A right index perch with a slight yield at contact."""
from pathlib import Path
from math import radians, degrees, sin, cos, sqrt
import sys, bpy
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reach_rig import put
from hand_check import measure, MAX_BEND, MAX_SIDE, MAX_TURN

LAND = (-.60,-1.78,-.98)
NEAR = (-.71,-1.66,-.19)
# Time, target index pad center, elbow pole (world coordinates)
HOLDS = [
    (93, LAND, (-3.55,.18,-2.96)),
    (97, LAND, (-3.55,.18,-2.96)),
    (101,(-.60,-1.78,-1.07),(-3.55,.18,-3.03)),
    (108,(-.59,-1.77,-.956),(-3.55,.18,-2.93)),
    (114,(-.59,-1.76,-.984),(-3.55,.18,-2.96)),
    (125,(-.60,-1.75,-.81),(-3.57,.16,-2.88)),
    (137,(-.66,-1.69,-.34),(-3.65,.12,-2.65)),
    (145,NEAR,(-3.70,.10,-2.55)),
    (159,(-.718,-1.65,-.171),(-3.70,.10,-2.55)),
    (175,(-.704,-1.67,-.192),(-3.70,.10,-2.55)),
    (190,NEAR,(-3.70,.10,-2.55)),
    (193,NEAR,(-3.70,.10,-2.55)),
    (197,(-.703,-1.66,-.161),(-3.70,.10,-2.53)),
    (202,NEAR,(-3.70,.10,-2.55)),
]


def perch(scene):
    obj=scene.objects['FaceRig'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return obj.matrix_world @ obj.pose.bones['Grip.Index.3.R'].tail


def _aim(yaw, elevation, roll):
    a,b,c=map(radians,(yaw,elevation,roll))
    long=Vector((cos(a)*cos(b),-sin(a)*cos(b),sin(b)))
    side=Vector((-sin(a),-cos(a),0))
    radial=side.cross(long)*cos(c)+side*sin(c)
    return Matrix((radial,long.cross(radial),long)).transposed().to_quaternion()


def _ease(q,wrist,pole):
    # Two-link IK preview. Keep the palm aligned as the elbow swings forward.
    sh=Vector((-1.677,.014,-1.774))
    d=wrist-sh
    length=d.length
    axis=d.normalized()
    t=(2.2761**2-2.2632**2+length**2)/(2*length)
    offset=pole-sh
    bend=(offset-axis*axis.dot(offset)).normalized()
    el=sh+axis*t+bend*sqrt(max(0.,2.2761**2-t**2))
    forward=q @ Vector((0,0,1))
    turn=forward.rotation_difference((wrist-el).normalized())
    from mathutils import Quaternion
    return Quaternion().slerp(turn,max(0.,1.-radians(13)/max(.001,turn.angle))) @ q


def pose(scene,rig):
    b=rig.pose.bones
    pole=b['Bend.R']
    target=b['Reach.R']
    rest=Euler(tuple(map(radians,(178.26,-27.82,-65.56)))).to_quaternion()
    ready=_aim(24,16,14)
    def apply(wrist,q,k,f=None,p=None):
        put(rig,'R',wrist,tuple(map(degrees,q.to_euler())),point=.89*k,frame=f)
        for name,v in [('fanIndex',.45),('bendIndex',-.01),('fanThumb',.39),
                       ('bendThumb',-.17),('bendMiddle',.075),('bendRing',.045),('bendPinky',.02)]:
            target[name]=.12*(1-k)+v*k if name.startswith('bend') else v*k
            if f: target.keyframe_insert(data_path='["'+name+'"]',frame=f,group=target.name)
        if f:
            pole.location=Vector(p)-pole.bone.head_local
            pole.keyframe_insert(data_path='location',frame=f,group=pole.name)

    put(rig,'L',(1.74,-1.1,-5.72),(180.99,31.87,61.73),bend=.14)
    apply((-1.9,-1.,-1.8),ready,1.)
    rig.update_tag()
    bpy.context.view_layer.update()
    delta=b['Grip.Index.3.R'].tail-b['Palm.R'].head
    def lift(f,k,end,goal):
        w=Vector((-1.75,-1.1,-5.80)).lerp(Vector(end)-delta,k)
        w.y-=.57*sin(k*3.14159)
        p=Vector((-3.3,.6,-3.7)).lerp(Vector(goal),k)
        q=_ease(rest.slerp(ready,min(1.,k*2.3)),w,p)
        apply(w,q,min(1.,max(0.,(k-.31)*2.)),f,p)
    for f,k in [(1,0),(52,0),(59,.06),(65,.22),(71,.48),(77,.75),(84,.93),(89,.989)]:
        lift(f,k,LAND,HOLDS[0][2])
    for f,xyz,p in HOLDS:
        apply(Vector(xyz)-delta,ready,1.,f,p)
    for f,k in [(206,.973),(211,.84),(216,.64),(221,.38),(226,.16),(231,.03),(235,0),(240,0)]:
        lift(f,k,NEAR,HOLDS[-1][2])
    for fc in rig.animation_data.action.fcurves:
        if not fc.data_path.startswith(('pose.bones["Reach.R"]','pose.bones["Bend.R"]')):continue
        for key in fc.keyframe_points:
            key.interpolation='BEZIER'
            key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
        fc.update()
    scene.frame_set(scene.frame_current, subframe=scene.frame_subframe)
    return dict(index_track=HOLDS)


def check(scene, inspect_frame=None):
    """Inspect both arms on every sample. Check the insect against perch separately."""
    original, sub = scene.frame_current, scene.frame_subframe
    if (scene.frame_start,scene.frame_end)!=(1,240) or abs(scene.render.fps/scene.render.fps_base-24)>.001:
        raise ValueError('Expected the full 240 frame shot at 24 fps.')
    rig=scene.objects['FaceRig']
    previous, peaks = {}, {}
    marks={f:Vector(coords) for f, coords, _ in HOLDS}
    pads={}
    def test(ok,label):
        if not ok:
            raise ValueError(f'F{f} {label}')
    def peak(label,value,limit):
        test(value<=limit,f'{label} {value:.4f} exceeds {limit}')
        if label not in peaks or value>peaks[label][0]:
            peaks[label]=(value,f)
    try:
        for f in range(1,241):
            scene.frame_set(f)
            dg=bpy.context.evaluated_depsgraph_get()
            rig_eval=rig.evaluated_get(dg)
            b, world=rig_eval.pose.bones,rig_eval.matrix_world
            camera=scene.camera.evaluated_get(dg)
            def uv(xyz):
                return world_to_camera_view(scene,camera,xyz)
            for side in 'RL':
                try:
                    hand=measure(b,side,world)
                except ValueError as exc:
                    raise ValueError(f'F{f} {side} {exc}') from exc
                test(not hand['mirrored'],f'{side} reversed hand or thumb')
                peak(side+'_bend_deg',hand['bend'],MAX_BEND)
                peak(side+'_side_deg',hand['side'],MAX_SIDE)
                peak(side+'_reach_error',hand['reach'],.005)
                old=previous.get(side)
                if old:
                    change=max(degrees(hand[k].angle(old[k])) for k in ('normal','radial','forward','fore'))
                    peak(side+'_step_deg',change,MAX_TURN)
                previous[side]=hand
                if side=='L' or f<=52 or f>=235:
                    test(uv(hand['wrist']).y<0,f'{side} wrist enters at rest')
            if inspect_frame is not None:
                inspect_frame(f, dg)
            if not 93<=f<=202:
                continue
            tip=pads[f]=perch(scene)
            if f in marks:
                peak('pad_error',(tip-marks[f]).length,.01)
            if f>93:
                peak('pad_step',(tip-pads[f-1]).length,.09)
            chain=[world@b[f'Grip.Index.{j}.R'].head for j in (1,2,3)]+[tip]
            axis=tip-chain[0]
            peak('index_flex_deg',max(degrees((c-a).angle(axis)) for a,c in zip(chain,chain[1:])),18)
            point=uv(tip)
            base=uv(chain[0])
            test(point.z>0 and .12<point.x<.47 and .23<point.y<.82,'index tip outside the landing area')
            test(point.x-base.x>.093 and base.x>.035 and -.015<point.y-base.y<.09,
                 'index must point screen right with its base in frame')
            thumb=uv(world@b['Grip.Thumb.3.R'].tail)
            test(.015<thumb.x<point.x-.045 and .05<thumb.y<.92,'thumb obscures the perch')
            for digit in ('Middle','Ring','Pinky'):
                other=uv(world@b[f'Grip.{digit}.3.R'].tail)
                test(other.y<point.y-.025,f'{digit} obscures the index')
        if not (.075 < pads[97].z - pads[101].z < .105 and pads[108].z > pads[97].z):
            raise ValueError('F97–108 missing give and rebound at contact')
    finally:
        scene.frame_set(original,subframe=sub)
    return dict(frames=240,peaks={name:(round(value,5),f) for name,(value,f) in peaks.items()},
                contact={str(i):tuple(round(c,4) for c in pads[i]) for i in (97,101,145,193)})


if __name__=='__main__':
    print('Perch check passed',check(bpy.context.scene))
