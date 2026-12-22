"""Experiment 07 anatomy checks for the ICT rig. Use Blender -b TAKE --python-exit-code 1 -P tools/dread_check.py.

Limits and cues are specific to this 3:4 chest-up take. Review the generated
pixels separately. This checks the evaluated Blender guide, including lids,
lips and optical axes, independent of the names of the performance controls.
"""
from math import atan2, degrees, hypot, isfinite
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hand_check import measure, MAX_BEND, MAX_SIDE, MAX_TURN

# Upper and lower edge samples at the center of each opening on ICT.Head.
LIDS = {'L': (2924, 3729), 'R': (683, 1515)}
LIPS = (5533, 5517)
FORWARD = Vector((0, -1, 0))


def angles(v):
    """Horizontal and vertical angles in a right/up, negative-Y-forward frame."""
    return degrees(atan2(v.x, -v.y)), degrees(atan2(v.z, hypot(v.x, v.y)))


def check(scene):
    frame, sub = scene.frame_current, scene.frame_subframe
    try:
        return _scan(scene)
    except (KeyError, IndexError, AttributeError, ZeroDivisionError) as exc:
        raise ValueError(f'F{scene.frame_current} invalid or incomplete ICT rig: {exc}') from exc
    finally:
        scene.frame_set(frame, subframe=sub)


def _scan(scene):
    r = scene.render
    if (scene.frame_start, scene.frame_end) != (1, 240) or abs(r.fps/r.fps_base - 24) > .001:
        raise ValueError('Expected frames 1–240 at 24 fps.')
    if abs(r.resolution_x*r.pixel_aspect_x/(r.resolution_y*r.pixel_aspect_y) - .75) > .001:
        raise ValueError('Expected a 3:4 picture.')
    rig = scene.objects['FaceRig']
    mesh = scene.objects['ICT.Head']
    keys = mesh.data.shape_keys
    if len(mesh.data.vertices) != 21781:
        raise ValueError('Recalibrate lid and lip vertex indices for this face topology.')
    orb = scene.objects.get('Lumen')
    previous, peaks, cues = {}, {}, {}
    closed = 0

    for f in range(1, 241):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        obj = rig.evaluated_get(dg)
        bones, world = obj.pose.bones, obj.matrix_world
        camera = scene.camera.evaluated_get(dg)
        face = mesh.evaluated_get(dg)
        vertices = face.data.vertices
        shapes = keys.evaluated_get(dg).key_blocks
        head = world @ bones['Head'].matrix
        to_head = head.inverted() @ face.matrix_world

        def require(ok, label):
            if not ok:
                raise ValueError(f'F{f} {label}')

        def peak(label, value, limit):
            require(isfinite(value) and value <= limit, f'{label}: {value:.4f} exceeds {limit}')
            if label not in peaks or value > peaks[label][0]:
                peaks[label] = (value, f)

        def gap(pair):
            high, low = (to_head @ vertices[i].co for i in pair)
            return high.z - low.z

        def shape(name):
            k = shapes[name]
            require(not k.mute and 0 <= k.value <= 1, f'bad shape {name}')
            return k.value

        def rotation(name, transform, limit):
            require(transform.determinant() > 0, f'{name} collapsed or mirrored')
            q = transform.to_quaternion()
            if name in previous:
                step = degrees(previous[name].rotation_difference(q).angle)
                step = min(step, 360-step)
                require(isfinite(step) and step <= limit, f'{name} turns {step:.2f}° in one frame')
                peak('max_turn_deg', step, MAX_TURN)
            previous[name] = q

        require(orb is None or orb.evaluated_get(dg).hide_render, 'Lumen enabled for render')
        require(not face.hide_render, 'face hidden')
        for bone in bones:
            rotation(bone.name, world @ bone.matrix, 15 if bone.name == 'Head' else MAX_TURN)
            if bone.name.startswith(('Palm.', 'Grip.')):
                for joint in (bone.head, bone.tail):
                    p = world_to_camera_view(scene, camera, world @ joint)
                    require(p.z > 0 and p.y < -.01, f'{bone.name} enters the crop')

        eyes, blinks = {}, {}
        for side in 'LR':
            try:
                hand = measure(bones, side, world)
            except ValueError as exc:
                raise ValueError(f'F{f} {side}: {exc}') from exc
            require(not hand['mirrored'], f'{side} reversed hand or thumb')
            peak(side+'_wrist_deg', hand['bend'], MAX_BEND)
            peak(side+'_side_deg', hand['side'], MAX_SIDE)
            peak(side+'_reach_error', hand['reach'], .005)

            eye = scene.objects['Eye.'+side].evaluated_get(dg)
            require(not eye.hide_render, f'{side} eye hidden')
            local = head.inverted() @ eye.matrix_world
            rotation(eye.name, local, 24)
            x = .316 if side == 'L' else -.316
            offset = local.translation - Vector((x, -.716, .313))
            peak(side+'_socket_error', offset.length, .035)
            axis = local.to_3x3() @ FORWARD
            eyes[side] = angles(axis)
            peak(side+'_eye_deg', degrees(axis.angle(FORWARD)), 36)
            p = world_to_camera_view(scene, camera, eye.matrix_world.translation)
            require(p.z > 0 and .05 < p.x < .95 and .05 < p.y < .95, f'{side} eye outside crop')
            blink = blinks[side] = shape('eyeBlink_'+side)
            aperture = gap(LIDS[side])
            require(-.04 <= aperture <= .23, f'{side} lid gap {aperture:.3f}')
            if blink > .9:
                require(aperture < .05, f'{side} blink failed to close')
            if blink < .1:
                require(aperture > .02, f'{side} eyelids stuck closed')

        vergence = eyes['R'][0] - eyes['L'][0]
        require(-3 <= vergence <= 16, f'eye divergence or crossing {vergence:.2f}°')
        peak('vergence_deg', vergence, 16)
        peak('vertical_mismatch_deg', abs(eyes['R'][1]-eyes['L'][1]), 5)
        peak('blink_mismatch', abs(blinks['L']-blinks['R']), .38)
        closed = closed+1 if max(blinks.values()) > .8 else 0
        peak('closed_frames', closed, 13)
        peak('blink', min(blinks.values()), 1)
        jaw, opening = shape('jawOpen'), gap(LIPS)
        require(-.055 < opening < .62, f'lip gap {opening:.3f}')
        if f == 193:
            require(min(blinks.values()) > .8, 'missing recovery blink')
        if f > 1:
            peak('jaw_step', abs(jaw-last_jaw), .48)
            peak('lip_step', abs(opening-last_gap), .20)
        last_jaw, last_gap = jaw, opening
        if 175 <= f <= 185:
            peak('scream_jaw', jaw, 1)
            peak('scream_gap', opening, .62)
            require(jaw < .7 or opening > .16, 'jaw opens behind sealed lips')
        if f >= 229:
            require(jaw <= .1 and opening < .05, 'lips do not close for the final smile')
            require(min(shape('mouthSmile_'+side) for side in 'LR') > .15, 'final smile missing')
            require(max(blinks.values()) < .25, 'eyes shut on final smile')

        # Camera X and Y are screen right and up. Use rotation only for directions.
        view = camera.matrix_world.to_quaternion().inverted()
        def screen(transform):
            v = view @ (transform.to_3x3() @ FORWARD)
            return angles(Vector((v.x, -v.z, v.y)))
        if f == 48:
            start = head.to_quaternion()
            base = screen(head)
            gaze = {s: screen(scene.objects['Eye.'+s].evaluated_get(dg).matrix_world) for s in 'LR'}
        if 49 <= f <= 54:
            peak('head_during_dart_deg', degrees(start.rotation_difference(head.to_quaternion()).angle), 3)
            if f in (49, 54):
                for side in 'LR':
                    xy = screen(scene.objects['Eye.'+side].evaluated_get(dg).matrix_world)
                    dx, dy = [a-b for a,b in zip(xy, gaze[side])]
                    if f == 49:
                        require(dx > .25 and dy > .05, f'{side} eye late on first knock')
                        continue
                    require(dx > 4 and dy > 1 and blinks[side] < .4,
                            f'{side} eye must dart up and screen right before the head ({dx:.1f}, {dy:.1f})')
                    cues[side+'_dart_deg'] = (round(dx, 2), round(dy, 2))
        if f == 55:
            require(screen(head)[0]-base[0] > .25, 'head late after eye dart')
        if 55 <= f <= 72:
            peak('head_follow_deg', screen(head)[0]-base[0], 45)
        if f == 207:
            peak('head_return_deg', degrees(start.rotation_difference(head.to_quaternion()).angle), 15)
    for label, value in [('blink', .8), ('head_follow_deg', 3), ('scream_jaw', .65), ('scream_gap', .19)]:
        if peaks[label][0] < value:
            raise ValueError(f'{label} only reaches {peaks[label][0]:.3f}, expected at least {value}')
    return dict(frames=240, **cues, peaks={k: (round(v, 5), f) for k,(v,f) in peaks.items()})


if __name__ == '__main__':
    print('Anatomy checks passed', check(bpy.context.scene))
