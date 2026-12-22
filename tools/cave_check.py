"""Verify both hands, the right index perch and six foot contacts on Glow Cave."""
from math import isfinite
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cave_arm

LAND, RELEASE = 97, 193
MAX_PERCH_ERROR = .001
MAX_FOOT_ERROR = .002


def foot_contacts(scene, dg, seat=False):
    """Trace a short vertical ray through each foot against the deformed figure."""
    skin = scene.objects['Reach • Figure'].evaluated_get(dg)
    leg = scene.objects['Six tarsi']
    posed = leg.evaluated_get(dg)
    transform = posed.matrix_world.copy()
    inverse = skin.matrix_world.inverted()
    down = (inverse.to_3x3() @ Vector((0, 0, -1))).normalized()
    frame = scene.frame_current
    if len(posed.data.splines) != 6 or posed.hide_render or skin.hide_render:
        raise ValueError(f'F{frame} expected six visible legs and the figure')
    errors = []
    for i, spline in enumerate(posed.data.splines):
        foot = transform @ spline.points[-1].co.xyz
        origin = inverse @ (foot + Vector((0, 0, .16)))
        ok, point, _, _ = skin.ray_cast(origin, down, distance=.275)
        if not ok:
            raise ValueError(f'F{frame} foot {i+1} missed the skin')
        contact = skin.matrix_world @ point
        if seat:
            leg.data.splines[i].points[-1].co = (*(transform.inverted() @ contact), 1.)
        gap = (foot - contact).length
        if not seat and (not isfinite(gap) or gap > MAX_FOOT_ERROR):
            raise ValueError(f'F{frame} foot {i+1} is {gap:.5f} from the skin')
        errors.append(gap)
    return errors


def seat_feet(scene):
    """Set foot tips once at landing. The scan only reads these positions."""
    if scene.frame_current != LAND:
        raise ValueError(f'Seat the legs at frame {LAND}.')
    foot_contacts(scene, bpy.context.evaluated_depsgraph_get(), seat=True)


def check(scene):
    """One pass over the keyed take. The arm scan restores the starting frame."""
    root = scene.objects['Light path']
    ctrl = scene.objects['Glow Cave']
    lock = root.constraints.get('Perch on right index')
    if (not lock or lock.mute or lock.target != scene.objects['FaceRig']
            or lock.subtarget != 'Grip.Index.3.R' or lock.head_tail < .999):
        raise ValueError('The perch must follow the end of Grip.Index.3.R.')
    if scene.objects['Six tarsi'].parent != scene.objects['Morpho • thorax']:
        raise ValueError('The legs must follow the butterfly.')
    feet, distances = [], []

    def inspect(frame, dg):
        seated = LAND <= frame <= RELEASE
        if not abs(ctrl['perch'] - int(seated)) <= .001:
            raise ValueError(f'F{frame} expected perch = {int(seated)}')
        if not seated:
            return
        tip = cave_arm.perch(scene)
        gap = (root.evaluated_get(dg).matrix_world.translation - tip).length
        if not isfinite(gap) or gap > MAX_PERCH_ERROR:
            raise ValueError(f'F{frame} butterfly slipped {gap:.5f} from the index')
        if frame in (LAND, RELEASE) and (root.location - tip).length > .01:
            raise ValueError(f'F{frame} match the free path to the index before switching')
        distances.append(gap)
        feet.extend(foot_contacts(scene, dg))

    summary = cave_arm.check(scene, inspect_frame=inspect)
    return dict(**summary, supported_frames=len(distances), feet_checked=len(feet),
                perch_error=max(distances), foot_error=max(feet))


if __name__ == '__main__':
    print('Contact check passed', check(bpy.context.scene))
