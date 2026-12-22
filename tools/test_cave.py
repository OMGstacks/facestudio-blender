"""Run in Blender 4.5. Check both portable files and break contact in memory."""
import io
from pathlib import Path
import sys
import wave

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from channels import ROOT
from check_performance import verify_file, verify_panel
from cave_arm import perch
from cave_check import check, foot_contacts
import cave_music
import cave_panel


def open_file(path):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / path), use_scripts=False)
    s = bpy.context.scene
    ctrl = s.objects['Glow Cave']
    assert all(k in ctrl for k, _ in cave_panel.DIALS)
    assert s.frame_end == 240 and s.render.fps == 24 and s['Tempo'] == 120
    assert s.objects['Morpho • thorax'].parent == s.objects['Light path']
    assert s.objects['Lumen'].hide_render
    stone = s.objects['Grotto • Vaults and crystal gardens'].data
    assert 'Veins' in stone.color_attributes and 'Stone' in stone.color_attributes
    for side in 'RL':
        hinge = s.objects['Morpho • hinge.' + side]
        for wing in ('Forewing.', 'Hindwing.'):
            assert s.objects[wing + side].parent == hinge
    return s


def test_score(s):
    """Compare the packed stereo strip with a fresh synthesis, allowing PCM rounding."""
    data = s.sequence_editor.strips[0].sound.packed_file.data
    with wave.open(io.BytesIO(data), 'rb') as w:
        assert w.getnframes() == 480000 and w.getframerate() == 48000
        stereo = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').reshape(-1, 2)
    expected = cave_music.render()
    error = abs(expected.astype(np.int32) - stereo)
    assert np.max(error) <= 2, np.max(error)
    assert [step*3+1 for step in cave_music.CUES.values()] == [49, 97, 121, 145, 193, 229]


def test_take(s):
    verify_file(s, 'glow-cave.json')
    test_score(s)
    assert sorted(m.frame for m in s.timeline_markers) == list(range(1, 241, 12))
    ctrl = s.objects['Glow Cave']
    rock = s.objects['Grotto • Vaults and crystal gardens'].data.materials[0]
    ramp = next(n for n in rock.node_tree.nodes if n.label == 'Crystal ripple')
    for f, expected in ((193, 0), (211, .5), (229, 1)):
        s.frame_set(f)
        assert abs(ctrl['ripple'] - expected) < .0001
        assert abs(ramp.outputs[0].default_value - expected) < .0001
    for f, expected in ((94, .82), (97, .06), (109, .58), (145, .06), (196, .82)):
        s.frame_set(f)
        assert abs(ctrl['fold'] - expected) < .0001
        for side, sign in [('L', 1), ('R', -1)]:
            hinge = s.objects['Morpho • hinge.' + side]
            assert abs(hinge.rotation_euler.y - sign*(.08 - 1.03*expected)) < .0001
    for d in [s, *s.objects, *bpy.data.lights, s.objects['ICT.Head'].data.shape_keys,
              *(m.node_tree for m in bpy.data.materials if m.node_tree)]:
        if d.animation_data:
            for curve in d.animation_data.drivers:
                assert curve.driver.is_valid, (d.name, curve.data_path)
    verify_panel(cave_panel, right_only=True)
    assert cave_panel.CAVE_PT_panel.poll(bpy.context)
    assert bpy.ops.facestudio.jump_reach(frame=145) == {'FINISHED'}
    assert bpy.ops.facestudio.check_cave() == {'FINISHED'} and s.frame_current == 145


def test_foot(s):
    """A bad leg should fail even with the perch locked to the index."""
    s.frame_set(145)
    foot = s.objects['Six tarsi'].data.splines[0].points[-1]
    before = foot.co.copy()
    try:
        foot.co.z += .025
        bpy.context.view_layer.update()
        foot_contacts(s, bpy.context.evaluated_depsgraph_get())
    except ValueError as exc:
        print('Expected rejection', exc, flush=True)
        assert 'F145 foot 1' in str(exc)
    else:
        raise AssertionError('Accepted a floating front foot.')
    finally:
        foot.co = before
        bpy.context.view_layer.update()


def test_release(s):
    """Isolate the lesson edit by keeping the two neighboring perch keys at 1."""
    ctrl = s.objects['Glow Cave']
    for f in (144, 146, 145):
        s.frame_set(f)
        ctrl['perch'] = 0. if f == 145 else 1.
        ctrl.keyframe_insert(data_path='["perch"]', frame=f)
    s.frame_set(145)
    gap = (s.objects['Light path'].matrix_world.translation - perch(s)).length
    print('F145 separation with perch off', gap, flush=True)
    assert gap > .30
    try:
        check(s)
    except ValueError as exc:
        print('Expected rejection', exc, flush=True)
        assert 'F145' in str(exc) and 'perch' in str(exc)
    else:
        raise AssertionError('Accepted release before frame 194.')
    assert s.frame_current == 145


if __name__ == '__main__':
    master = open_file('FaceStudio-Cave.blend')
    verify_file(master)
    ctrl = master.objects['Glow Cave']
    assert not ctrl.animation_data or not ctrl.animation_data.action
    sample = open_file('examples/GlowCave.blend')
    test_take(sample)
    test_foot(sample)
    test_release(sample)
    print('PASS 08 • master, take, hands, 582 foot contacts, score, sidebar and two failures')
