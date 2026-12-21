"""Hand checks for the keyed Catch the Light shot, independent of camera mirroring.

Run in Blender or use the Catch Light panel. These are staging limits for this
performance, not universal anatomy limits. Review the final pixels separately.
"""
from math import asin, degrees, hypot, isfinite
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reach_rig import hand_frame

MAX_BEND = 50.0
MAX_SIDE = 22.0
MAX_TURN = 30.0
FIRST, LAST = 49, 181
UP = Vector((0, 0, 1))


def unit(vector, label):
    if vector.length < .00001 or not all(map(isfinite, vector)):
        raise ValueError(f"Invalid {label} axis")
    return vector.normalized()


def measure(bones, side, world):
    """Measure from joint positions before finger flexion, not curled tips."""
    suffix = "." + side
    palm = bones["Palm" + suffix]
    wrist = world @ palm.head
    fore = unit(wrist - world @ bones["Fore" + suffix].head, "forearm")
    targets = {d: world @ bones[f"Grip.{d}.1" + suffix].head
               for d in ("Thumb", "Index", "Middle", "Ring", "Pinky")}
    long = unit((targets["Middle"] + targets["Ring"]) * .5 - wrist, "hand")
    across = targets["Index"] - targets["Pinky"]
    radial = unit(across - long * across.dot(long), "knuckles")
    sign = -1 if side == "R" else 1
    inward = -sign * radial.cross(long)
    # Independently compare the joint order against the rig's oriented palm.
    axes = (world @ palm.matrix).to_3x3() @ hand_frame(sign)
    thumb = targets["Thumb"] - wrist
    mirrored = (axes.determinant() <= 0 or inward.dot(-axes.col[1].normalized()) < .94
                or thumb.dot(radial) < .15 * across.length
                or thumb.dot(inward) < .04 * across.length)
    return dict(wrist=wrist, normal=inward, radial=radial, forward=long,
                fore=fore, mirrored=mirrored, bend=degrees(fore.angle(long)),
                side=abs(degrees(asin(max(-1., min(1., fore.dot(radial)))))),
                reach=(wrist - world @ bones["Reach" + suffix].head).length)


def check(scene):
    """Scan both arms at every sample. Report the worst frame for each fault."""
    frame, subframe = scene.frame_current, scene.frame_subframe
    if (scene.frame_start, scene.frame_end) != (1, 240):
        raise ValueError("Expected the whole Catch Light shot, frames 1 through 240.")
    rig = scene.objects["FaceRig"]
    light = scene.objects["Lumen"]
    socket = scene.objects["Light socket.R"]
    ctrl = scene.objects["Light Console"]
    previous, failures, peaks = {}, {}, {}
    if socket.parent != rig or socket.parent_bone != "Palm.R" or socket.parent_type != "BONE":
        raise ValueError("The orb socket must follow the right palm.")

    def test(label, score, limit, f):
        if not isfinite(score):
            raise ValueError(f"F{f} {label} is undefined")
        if score > limit and (label not in failures or failures[label][0] < score):
            failures[label] = (score, f)

    try:
        for f in range(1, 241):
            scene.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            obj = rig.evaluated_get(dg)
            bones = obj.pose.bones
            for side in ("R", "L"):
                try:
                    m = measure(bones, side, obj.matrix_world)
                except ValueError as exc:
                    raise ValueError(f"F{f} {side} {exc}") from exc
                test(side + " reversed hand or thumb", float(m["mirrored"]), 0, f)
                test(side + " unreachable wrist", m["reach"], .005, f)
                for key, limit in (("bend", MAX_BEND), ("side", MAX_SIDE)):
                    name = f"{side} {key} degrees"
                    peaks[name] = max(peaks.get(name, (0., 0)), (round(m[key], 2), f))
                    test(name, m[key], limit, f)
                old = previous.get(side)
                if old:
                    change = max(degrees(m[k].angle(old[k])) for k in ("radial", "normal", "forward"))
                    test(side + " sudden turn degrees", change, MAX_TURN, f)
                previous[side] = m
            hand = previous["R"]
            if 35 <= f <= 205:
                # Camera projection catches a thumb pointing straight into the lens.
                # Measure the last two segments as a fraction of picture width.
                base, tip = [world_to_camera_view(scene, scene.camera, obj.matrix_world @ v)
                             for v in (bones["Grip.Thumb.2.R"].head, bones["Grip.Thumb.3.R"].tail)]
                render = scene.render
                aspect = (render.resolution_y * render.pixel_aspect_y /
                          (render.resolution_x * render.pixel_aspect_x))
                span = hypot(base.x - tip.x, (base.y - tip.y) * aspect)
                test("thumb outside frame", float(tip.z <= 0 or not
                     (.02 <= tip.x <= .98 and .02 <= tip.y <= .98)), 0, f)
                test("thumb foreshortened", .04 - span, 0, f)
            held = FIRST <= f <= LAST
            test("incorrect palm lock", abs(ctrl["catch"] - int(held)), .001, f)
            if held:
                loc = light.matrix_world.translation
                offset = loc - hand["wrist"]
                test("socket slip", (loc - socket.matrix_world.translation).length, .001, f)
                test("palm facing down or sideways", 1 - hand["normal"].dot(UP), .22, f)
                # Position in a joint-derived basis catches an incorrectly moved socket too.
                test("light off palm", max(abs(offset.dot(hand[axis]) - expected)
                     for axis, expected in (("radial", .005), ("normal", .435), ("forward", .73))), .055, f)
                # The thumb side should face the audience for this right-hand catch.
                view = unit(scene.camera.matrix_world.translation - hand["wrist"], "camera")
                test("thumb turned away", -hand["radial"].dot(view), -.20, f)
                if f in (FIRST, LAST):
                    test("flight discontinuity", (scene.objects["Light path"].location - loc).length, .005, f)
            if f == 181:
                peaks["right bend at release"] = round(hand["bend"], 2)
    finally:
        scene.frame_set(frame, subframe=subframe)
    if failures:
        detail = [f"F{f} {name} ({value:.1f})" for name, (value, f) in failures.items()]
        print("Hand check failed:", *detail, sep="\n")
        raise ValueError(" | ".join(detail[:4]))
    return peaks


if __name__ == "__main__":
    print("Check Hands passed", check(bpy.context.scene))
