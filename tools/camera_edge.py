"""A/B grip study. Build a second camera take without overwriting the first."""
import math
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reach_rig import ROOT, SIDES, hand_frame

# Position and orientation in the optical axis frame. Grip sockets follow the camera.
OFFSET = (1.14, 2.40, -.29)
ANGLES = (95, -85, 0)
HOLD = {'R': ((85,181),(222,224)), 'L': ((91,224),)}
DIGITS = ('Thumb','Index','Middle','Ring','Pinky')

def restage(s):
    r = s.objects['FaceRig']
    for side, sign in SIDES:
        socket = s.objects['Grip socket.' + side]
        x,depth,height = OFFSET
        socket.location = (sign*x,depth,height)
        a,b,c = ANGLES
        q = Euler(tuple(math.radians(v) for v in (a,-sign*b,-sign*c)), 'XYZ').to_quaternion()
        socket.rotation_quaternion = q @ hand_frame(sign).to_quaternion().inverted()
        wrist = r.pose.bones['Reach.' + side]
        # Each previously authored hand key includes a curl channel for each digit.
        # Change only the grip and the nearby keys that ease the hand onto the edge.
        for digit in DIGITS:
            path = wrist.path_from_id() + '["bend' + digit + '"]'
            curve = r.animation_data.action.fcurves.find(path)
            target = .035 if digit=='Thumb' else .285
            for key in curve.keyframe_points:
                distance = min(max(lo-key.co.x,0,key.co.x-hi) for lo,hi in HOLD[side])
                if distance < 8:
                    weight = max(0,1-distance/8)
                    key.co.y += weight*(target-key.co.y)
            curve.update()
    r.update_tag()
    s.render.filepath = '//renders/CameraEdge_'
    bpy.data.texts.new('05   •   Edge study').write("""Play this take next to CameraGrab.blend.
At frame 121 the fingers wrap out of view. Only the thumbs and sides of the hands
enter the shot. The two socket orientations and finger curls changed.
The original lens, roll, expressions, audio, release and tap timing are intact.
Direction.json records the original take. See tools/camera_edge.py for the changes.
This is a camera-view staging exercise. It does not simulate actual surface contact.
""")
    s.frame_set(1)

def verify(s):
    """Verify on-screen thumb positions and off-screen fingertips during the holds."""
    rig = s.objects['FaceRig']
    inside = []
    outside = []
    for f in range(1,241):
        s.frame_set(f)
        p = rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones
        for side,sign in SIDES:
            wrist = p['Reach.'+side]
            assert (wrist.head-p['Palm.'+side].head).length < .001, (f,side)
            if not any(a<=f<=b for a,b in HOLD[side]):
                continue
            for name in DIGITS:
                tip = p['Grip.'+name+'.3.'+side].tail
                pt = world_to_camera_view(s,s.camera,rig.matrix_world @ tip)
                margin = pt.x if side=='R' else 1-pt.x
                (inside if name=='Thumb' else outside).append(margin)
    print('Thumb positions',min(inside),max(inside),'Other fingertips',max(outside))
    assert min(inside)>0 and max(inside)<.20 and max(outside)<0
    assert s.sequence_editor.strips[0].sound.packed_file
    s.frame_set(1)

if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('Build this study in a fresh Blender background process.')
    src = ROOT/'examples/CameraGrab.blend'
    dest = ROOT/'examples/CameraEdge.blend'
    if dest.exists() or dest.is_symlink():
        raise FileExistsError('Keep the example intact. Work in a fresh copy to rebuild.')
    bpy.ops.wm.open_mainfile(filepath=str(src), use_scripts=False)
    scene = bpy.context.scene
    restage(scene)
    verify(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)
