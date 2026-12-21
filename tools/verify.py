"""Check a saved neutral FaceStudio rig or its look-back, smile and left-wink demo.

Run with Blender -b FILE.blend --python-exit-code 1 -P tools/verify.py.
No changes are saved. The motion checks are specific to the bundled demo.
"""
import json, sys
import math
from array import array
from pathlib import Path

import bpy


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def finite_coords(points, label):
    coords = array("f", [0]) * (3 * len(points))
    points.foreach_get("co", coords)
    require(len(coords) and all(map(math.isfinite, coords)), f"Bad geometry in {label}")


def rotation_change(start, current):
    angle = math.degrees(start.rotation_difference(current).angle)
    return min(angle, 360 - angle)


def check():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from channels import SHAPES as names
    require(len(set(names)) == 53, "Expected the 53 ICT expression targets")
    scene = bpy.context.scene
    head = scene.objects["ICT.Head"]
    rig = scene.objects["FaceRig"]
    eyes = [scene.objects[f"Eye.{side}"] for side in "LR"]
    require(any(m.type == "ARMATURE" and m.object == rig and m.show_viewport and m.show_render
                for m in head.modifiers), "Missing enabled FaceRig armature modifier")
    keys = head.data.shape_keys
    require(keys and keys.reference_key.name == "Basis", "No Basis shape")
    require(keys.animation_data, "No shape key animation data")
    paths = {f.data_path for f in keys.animation_data.drivers if not f.mute}
    for name in names:
        shape = keys.key_blocks[name]
        require(not shape.mute and shape.path_from_id("value") in paths, f"Undriven shape {name}")
        finite_coords(shape.data, name)
    for obj in eyes:
        finite_coords(obj.data.vertices, obj.name)

    action = rig.animation_data.action if rig.animation_data else None
    frames = range(scene.frame_start, scene.frame_end + 1) if action else [scene.frame_start]
    owners = [*scene.objects, rig.data, keys]
    drivers = [(owner.name, curve) for owner in owners if owner.animation_data
               for curve in owner.animation_data.drivers]
    rotations = {}
    changes = {}
    smiles, blinks = [], []
    for frame in frames:
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        face = head.evaluated_get(graph)
        finite_coords(face.data.vertices, f"evaluated head at frame {frame}")
        for owner, curve in drivers:
            if not curve.is_valid or not curve.driver.is_valid:
                raise RuntimeError(f"Broken driver on {owner} at frame {frame} — {curve.data_path}")
        evaluated = keys.evaluated_get(graph).key_blocks
        values = {name: evaluated[name].value for name in names}
        require(all(map(math.isfinite, values.values())), f"Bad channel at frame {frame}")
        if not action:
            active = [name for name, value in values.items() if abs(value) > 1e-4]
            require(not active, f"Expected neutral channels, found {active}")
        smiles.append(max(values["mouthSmile_L"], values["mouthSmile_R"]))
        blinks.append((values["eyeBlink_L"], values["eyeBlink_R"]))

        pose = rig.evaluated_get(graph)
        head_world = pose.matrix_world @ pose.pose.bones["Head"].matrix
        transforms = {"Head": head_world}
        for eye in eyes:
            transforms[eye.name] = head_world.inverted() @ eye.evaluated_get(graph).matrix_world
        for label, matrix in transforms.items():
            q = matrix.to_quaternion()
            require(all(map(math.isfinite, q)), f"Bad {label} rotation at frame {frame}")
            baseline = rotations.setdefault(label, q)
            changes[label] = max(changes.get(label, 0), rotation_change(baseline, q))

    wink = max(range(len(frames)), key=lambda i: blinks[i][0] - blinks[i][1])
    left, right = blinks[wink]
    smile_range = max(smiles) - min(smiles)
    if action:
        require(smile_range > .1, "Demo has no smile change")
        require(left > .7 and right < .3 and min(l for l, _ in blinks) < .3,
                "Demo needs an independent left wink and open eye")
        for label, degrees in changes.items():
            require(degrees > 1, f"No independent {label} motion in demo")
    return {
        "file": Path(bpy.data.filepath).name,
        "action": action.name if action else None,
        "frames_checked": len(frames),
        "ict_expressions": len(names),
        "drivers_checked": len(drivers),
        "degrees_from_start": {name: round(value, 2) for name, value in changes.items()},
        "smile_range": round(smile_range, 3),
        "left_wink_frame": frames[wink] if action else None,
        "blink_LR_at_wink": [round(value, 3) for value in (left, right)] if action else None,
    }


if __name__ == "__main__":
    print("FaceStudio verification passed", json.dumps(check(), sort_keys=True))
