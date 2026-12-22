"""Exercise the portable Suspense master, bundled take and two edits in memory."""
from pathlib import Path
import io
import sys
import wave

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_performance import verify_file
import dread_panel
from dread_check import check
from dread_rig import DIALS


def open_scene(path):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / path), use_scripts=False)
    s = bpy.context.scene
    assert set(DIALS).issubset(s.objects['Suspense'].keys())
    assert s.frame_end == 240 and s.render.fps == 24
    return s


def test_panel(s):
    dread_panel.register()
    assert dread_panel.DREAD_PT_panel.poll(bpy.context)
    for f, _ in dread_panel.CUES:
        assert bpy.ops.facestudio.jump_reach(frame=f) == {'FINISHED'}
        assert s.frame_current == f
    s.frame_set(49)
    assert bpy.ops.facestudio.check_suspense() == {'FINISHED'}
    assert s.frame_current == 49


def test_take(s):
    verify_file(s, 'dont-turn-around.json')
    assert sorted(m.frame for m in s.timeline_markers) == sorted([*range(1, 241, 12), 55])
    with wave.open(io.BytesIO(bpy.data.sounds[0].packed_file.data), 'rb') as w:
        assert any(w.readframes(8 * 48000))
        assert not any(w.readframes(2 * 48000))
    c = s.objects['Suspense']
    assert len(c.animation_data.action.fcurves) == len(DIALS)
    r = s.objects['FaceRig']
    assert all(not r.pose.bones['Reach.'+side]['cameraGrip'] for side in 'LR')
    lights, last = [], None
    for f in (1, 48, 49, 54, 55, 68, 120, 125, 138, 145, 164, 171, 176, 193, 207, *range(229, 241)):
        s.frame_set(f)
        rig = r.evaluated_get(bpy.context.evaluated_depsgraph_get())
        expected = .203 + .16 * c['pupils']
        for side in 'LR':
            for m in s.objects['Eye.'+side].data.materials:
                ramp = next(n.color_ramp for n in m.node_tree.nodes if n.type == 'VALTORGB')
                assert abs(ramp.elements[1].position - expected) < .0001, f
                assert abs(ramp.elements[2].position - expected - .029) < .0001, f
        if f in (1, 171):
            lights.append(s.objects['01   Softbox'].data.energy)
        if f >= 229:
            state = [x for b in rig.pose.bones for row in b.matrix for x in row]
            if last:
                assert max(abs(a-b) for a, b in zip(last, state)) < 1e-5
            last = state
    for d in [s, *s.objects, *bpy.data.lights, s.objects['ICT.Head'].data.shape_keys,
              *(m.node_tree for m in bpy.data.materials if m.node_tree)]:
        if d.animation_data:
            for fc in d.animation_data.drivers:
                assert fc.driver.is_valid, (d.name, fc.data_path)
    assert lights[1] < .24 * lights[0]


def test_lamp(s):
    """The lesson changes a single key. Verify both the shade and the facial light."""
    s.frame_set(171)
    ctrl = s.objects['Suspense']
    assert abs(ctrl['flicker'] - .98) < .0001
    shade = s.objects['Tungsten shade'].data.materials[0]
    emit = next(n for n in shade.node_tree.nodes if n.type == 'EMISSION')
    key = s.objects['01   Softbox'].data
    dim, low = emit.inputs[1].default_value, key.energy
    ctrl['flicker'] = 0.
    ctrl.keyframe_insert(data_path='["flicker"]', frame=171)
    s.frame_set(171)
    assert emit.inputs[1].default_value > dim * 10 and key.energy > low * 3
    print('Lamp exercise', dim, emit.inputs[1].default_value, low, key.energy)


def test_late_eyes(s):
    """Delay just the initial glance to frame 55. Leave the head action intact."""
    edits = 0
    shift = {48: 54, 49: 55, 51: 57, 54: 58, 57: 59, 60: 61}
    for curve in s.objects['FaceRig'].animation_data.action.fcurves:
        if 'Gaze' not in curve.data_path and 'lensFollow' not in curve.data_path:
            continue
        for point in curve.keyframe_points:
            f = round(point.co.x)
            if f in shift:
                point.co.x = shift[f]
                edits += 1
        curve.update()
    assert edits > 5
    s.frame_set(55)
    try:
        check(s)
    except ValueError as exc:
        print('Expected rejection', exc)
        assert 'F49' in str(exc) and 'eye late' in str(exc)
        assert s.frame_current == 55
    else:
        raise AssertionError('Accepted simultaneous eyes and head.')


if __name__ == '__main__':
    master = open_scene('FaceStudio-Suspense.blend')
    verify_file(master)
    ctrl = master.objects['Suspense']
    assert not ctrl.animation_data or not ctrl.animation_data.action
    sample = open_scene('examples/DontTurnAround.blend')
    test_take(sample)
    test_panel(sample)
    test_lamp(sample)
    test_late_eyes(open_scene('examples/DontTurnAround.blend'))
    print('PASS 07 • master, 240 frames, score, panel, lamp edit and delayed gaze')
