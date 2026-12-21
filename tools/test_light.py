"""Check the portable Catch Light scene, including a deliberately reversed wrist."""
from pathlib import Path
from math import pi
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Quaternion
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_performance import verify_file, verify_panel
from hand_check import check
from light_rig import DIALS, RADIUS
import light_panel


def scene(filename):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / filename), use_scripts=False)
    s = bpy.context.scene
    assert s.frame_end == 240 and s.frame_start == 1 and s.render.fps == 24
    ctrl = s.objects['Light Console']
    assert all(k in ctrl for k in DIALS)
    path = s.objects['Light path']
    assert path.constraints['Land on palm'].target == s.objects['Light socket.R']
    for side in 'LR':
        assert s.objects['Eye.' + side].constraints['Watch light'].target == path
    assert s.objects['FaceRig'].pose.bones['Head'].constraints['Watch light'].target == path
    return s


def test_master():
    s = scene('FaceStudio-Light.blend')
    verify_file(s)
    ctrl = s.objects['Light Console']
    assert not ctrl.animation_data or not ctrl.animation_data.action
    ctrl['glow'], ctrl['pressure'], ctrl['spectrum'], ctrl['catch'] = 1., 1., 2., 1.
    ctrl.update_tag()
    bpy.context.view_layer.update()
    assert s.objects['Moving light'].data.color[0] > .99 and s.objects['Lumen'].scale.x < .93
    assert (s.objects['Light path'].matrix_world.translation -
            s.objects['Light socket.R'].matrix_world.translation).length < .0002


def test_take(s):
    verify_file(s, 'catch-light.json')
    verify_panel(light_panel, right_only=True)
    assert light_panel.LIGHT_PT_catch.poll(bpy.context)
    assert bpy.ops.facestudio.jump_reach(frame=121) == {'FINISHED'}
    assert bpy.ops.facestudio.check_hands() == {'FINISHED'} and s.frame_current == 121
    assert sorted(m.frame for m in s.timeline_markers) == list(range(1, 241, 12))
    r, ctrl = s.objects['FaceRig'], s.objects['Light Console']
    ball, sock = s.objects['Lumen'], s.objects['Light socket.R']
    mesh = s.objects['Reach • Figure']
    keys = s.objects['ICT.Head'].data.shape_keys
    materials = list(bpy.data.materials)
    blocks = [keys, s, *s.objects, *bpy.data.lights, *materials,
              *(m.node_tree for m in materials if m.use_nodes)]
    bad = [(block.name, fc.data_path) for block in blocks if block.animation_data
           for fc in block.animation_data.drivers if not fc.is_valid]
    assert not bad, bad
    error, held, clearance = [], [], []
    for f in range(1, 241):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        bones = r.evaluated_get(dg).pose.bones
        loc = ball.matrix_world.translation
        for side in 'RL':
            delta = bones['Reach.' + side].head - bones['Palm.' + side].head
            error.append((delta.length, f, side))
        if 49 <= f <= 181:
            held.append(((loc - sock.matrix_world.translation).length, f))
            assert ctrl['catch'] > .999
            if f in (49, 181):
                assert (s.objects['Light path'].location - loc).length < .0002
            xyz = world_to_camera_view(s, s.camera, loc)
            assert .08 < xyz.x < .6 and .12 < xyz.y < .6, (f, xyz)
            # Socket tracking alone cannot confirm surface contact. Measure the gap too.
            vertices = mesh.evaluated_get(dg).data.vertices
            points = np.empty(len(vertices) * 3, dtype=np.float32)
            vertices.foreach_get('co', points)
            nearest = np.min(np.linalg.norm(points.reshape((-1, 3)) - np.array(loc), axis=1))
            clearance.append((float(nearest) - RADIUS * ball.scale.x, f))
        else:
            assert ctrl['catch'] < .001
        if f in (97, 121):
            assert ctrl['pressure'] > .95 and abs(ctrl['spectrum'] - (1 if f == 97 else 2)) < .01
        if f in (145, 181):
            assert ctrl['pressure'] < .001
        if f == 193:
            assert ctrl['flare'] > .99
        if f == 217:
            assert keys.key_blocks['eyeBlink_L'].value > .92 and keys.key_blocks['eyeBlink_R'].value < .1
        if f >= 229:
            assert keys.key_blocks['mouthSmile_L'].value > .45
            assert max(keys.key_blocks['eyeBlink_' + k].value for k in 'LR') < .1
    print('Worst IK', max(error), 'socket error', max(held), 'surface clearance range',
          min(clearance), max(clearance), flush=True)
    assert max(held)[0] < .0001 and len(held) == 133
    assert max(error)[0] < .005
    assert min(clearance)[0] > -.045 and max(clearance)[0] < .05


def test_reversed_hand(s):
    """Flip the palm around its long axis on one frame. Never save this test pose."""
    bones = s.objects['FaceRig'].pose.bones
    wrist = bones['Reach.R']
    # Hold the neighboring poses so this is a single bad frame, even between good keys.
    for f in (72, 74):
        s.frame_set(f)
        wrist.keyframe_insert(data_path='rotation_quaternion', frame=f)
    s.frame_set(73)
    axis = (bones['Grip.Middle.1.R'].head - bones['Palm.R'].head).normalized()
    wrist.rotation_quaternion = Quaternion(axis, pi) @ wrist.rotation_quaternion
    wrist.keyframe_insert(data_path='rotation_quaternion', frame=73)
    bpy.context.view_layer.update()
    try:
        check(s)
    except ValueError as exc:
        print('Expected rejection', exc)
    else:
        raise AssertionError('The hand check accepted an upside-down palm at frame 73.')


if __name__ == '__main__':
    test_master()
    animated = scene('examples/CatchLight.blend')
    test_take(animated)
    test_reversed_hand(animated)
    print('PASS 06 • both files, all 240 frames, 133 supported frames, score and reversed wrist')
