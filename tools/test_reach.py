"""Open the saved Reach files and evaluate both arms at every frame in Blender."""
import math
import sys
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_performance import verify_file, verify_panel
import reach_panel

SIDES = ('R', 'L')
FINGERS = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')

def check_controls(scene, rig):
    assert scene.frame_start == 1 and scene.frame_end == 288
    assert scene.render.fps / scene.render.fps_base == 24
    assert scene.render.resolution_x*4 == scene.render.resolution_y*3
    assert scene.objects['Reach • Figure'].find_armature() == rig
    assert 'lensFollow' in rig.pose.bones['Face']
    for side in SIDES:
        suffix = '.' + side
        wrist = rig.pose.bones['Reach'+suffix]
        assert all(k in wrist for k in ('point','spread','pinch'))
        assert 'lensPush_'+side in rig
        for digit in FINGERS:
            assert 'bend'+digit in wrist and 'fan'+digit in wrist
            assert all(f'Grip.{digit}.{i}{suffix}' in rig.pose.bones for i in (1,2,3))
        ik = next(c for c in rig.pose.bones['Fore'+suffix].constraints if c.type == 'IK')
        assert ik.chain_count == 2 and not ik.use_stretch and ik.target == ik.pole_target == rig
        assert ik.subtarget == wrist.name and ik.pole_subtarget == 'Bend'+suffix
        assert scene.objects['Hand'+suffix].hide_render and wrist.custom_shape
        assert not wrist.bone.hide
    assert not [d.data_path for d in rig.animation_data.drivers if not d.is_valid]

def verify():
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'FaceStudio-Reach.blend'), use_scripts=False)
    s = bpy.context.scene
    r = s.objects['FaceRig']
    s.frame_set(1)
    check_controls(s,r)
    verify_file(s)
    # Exercise the unkeyed sliders independently on the neutral character.
    for side in SIDES:
        w = r.pose.bones['Reach.'+side]
        thumb = r.pose.bones['Grip.Thumb.3.'+side]
        index = r.pose.bones['Grip.Index.3.'+side]
        for d in FINGERS:
            w['bend'+d] = 0.
        w['spread'] = 1.
        r.update_tag()
        bpy.context.view_layer.update()
        assert (index.tail-thumb.tail).length > .60
        w['spread'] = 0.
        w['pinch'] = 1.
        r.update_tag()
        bpy.context.view_layer.update()
        distance = (index.tail-thumb.tail).length
        print('PINCH',side,round(distance,5))
        assert distance < .04
        old = w.head.copy()
        r['lensPush_'+side] = .25
        r.update_tag()
        bpy.context.view_layer.update()
        assert abs(old.y-w.head.y-.15) < .0001
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'examples/ScreenReach.blend'), use_scripts=False)
    s = bpy.context.scene
    r = s.objects['FaceRig']
    s.frame_set(1)
    check_controls(s,r)
    verify_file(s, 'screen-reach.json')
    assert sorted(t.frame for t in s.timeline_markers) == list(range(1,289,12))
    music, = [v for v in s.sequence_editor.strips if v.type == 'SOUND']
    assert music.sound.packed_file and music.frame_final_duration == 288 and music.frame_final_start == 1
    camera = s.camera.matrix_world.copy()
    moves = {side: [] for side in SIDES}
    gaps = {side: [] for side in SIDES}
    previous = {}
    dark = []
    for f in range(1,289):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        p = r.evaluated_get(dg).pose.bones
        assert camera == s.camera.matrix_world
        if s.view_settings.exposure < -15:
            dark.append(f)
        for side in SIDES:
            elbow, palm, target = [p[n+'.'+side].head.copy() for n in ('Fore','Palm','Reach')]
            assert all(math.isfinite(c) for v in (elbow,palm,target) for c in v)
            gaps[side].append(((palm-target).length, f))
            if previous.get(side) is not None:
                moves[side].append(((elbow-previous[side]).length, f))
            previous[side] = elbow
        if f in (73,133,157,169,181,253):
            tips = [p['Grip.'+d+'.3.R'].tail.copy() for d in FINGERS]
            gap = (tips[0]-tips[1]).length
            coords = [world_to_camera_view(s, s.camera, r.matrix_world@pt) for pt in tips]
            print('KEY', f, round(gap,4), [(round(t.x,2),round(t.y,2)) for t in coords])
            assert all(0<t.x<1 and 0<t.y<1 and t.z>0 for t in coords[:2])
            if f == 169:
                assert gap < .04
            if f in (133,157):
                assert gap > .3
    print('BLACK', dark)
    assert dark == list(range(283,289))
    for side in SIDES:
        print('ARM',side,'max wrist error and frame',max(gaps[side]),'max elbow step and frame',max(moves[side]))
    assert all(max(gaps[k])[0] < .01 and max(moves[k])[0] < .55 for k in SIDES)
    verify_panel(reach_panel)
    print('PASS 04 • 288 poses • stereo track packed')

if __name__ == '__main__':
    verify()
