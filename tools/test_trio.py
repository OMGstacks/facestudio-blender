"""Check the bundled three-scene performance in Blender 4.5 without saving changes."""
import io
import json
import math
import sys
import wave
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from channels import ROOT, AIM, ANGLES, HANDLES
from take import check
from trio_moves import shot as make_shot

LANES = ("Left", "Center", "Right")
BEATS = list(range(1, 193, 12))


def score(master):
    assert len(bpy.data.scenes) == 4 and not bpy.data.libraries
    assert any("ICT-FaceKit" in text.name and "MIT" in text.name for text in bpy.data.texts)
    assert any("Hand controls" in text.name for text in bpy.data.texts)
    assert master.render.use_sequencer and master.sequence_editor
    assert (master.render.resolution_x, master.render.resolution_y) == (1920, 1080)
    for scene in bpy.data.scenes:
        assert (scene.frame_start, scene.frame_end) == (1, 192)
        assert scene.render.fps / scene.render.fps_base == 24
        assert sorted(m.frame for m in scene.timeline_markers) == BEATS, scene.name
    strips = master.sequence_editor.strips
    assert len(strips) == 4
    for strip in strips:
        assert not strip.mute and strip.frame_final_start == 1
        assert strip.frame_final_duration == 192, strip.name
    sound, = (s.sound for s in strips if s.type == "SOUND")
    assert sound.packed_file, "The score must travel with the example"
    with wave.open(io.BytesIO(sound.packed_file.data), "rb") as wav:
        assert wav.getframerate() == 48000 and wav.getnchannels() == 2
        assert wav.getnframes() == 8 * wav.getframerate()


def check_exercise(lane, index, original):
    """The alternate score synchronizes just the laughter, leaving the wave intact."""
    assert check(make_shot(lane)) == check(original), lane
    alternate = make_shot(lane, together=True)
    fps, last, tracks = check(alternate)
    assert (fps, last, alternate["bpm"]) == (24, 192, 120)
    assert [1 + round(m["t"] * fps) for m in alternate["markers"]] == BEATS
    assert tracks["roll"][97 + 12 * index] == -22
    for frame, amount in ((142, 0), (145, .67), (148, .91), (152, .32), (156, .91),
                          (160, .32), (164, .91), (169, .91), (181, 0), (192, 0)):
        assert tracks["jawOpen"][frame] == amount, (lane, frame)


def check_keys(rig, shot):
    """Match every authored key to its bone transform or custom property."""
    fps, last, channels = check(shot, rig)
    assert (fps, last, shot["bpm"]) == (24, 192, 120)
    curves = rig.animation_data.action.fcurves
    assert len(curves) == len(channels)
    for name, track in channels.items():
        if name in ANGLES:
            bone, axis, factor = ANGLES[name]
            prop = ".rotation_euler"
        elif name in HANDLES or name in AIM:
            bone, axis, factor = (AIM if name in AIM else HANDLES)[name]
            prop = ".location"
        else:
            bone, axis, factor = "Face", 0, 1
            prop = f'["{name}"]'
        curve = curves.find(f'pose.bones["{bone}"]{prop}', index=axis)
        assert curve, (rig.name, name)
        assert sorted(track) == [p.co.x for p in curve.keyframe_points], (rig.name, name)
        for frame, value in track.items():
            assert abs(curve.evaluate(frame) - factor * value) < 1e-5, (rig.name, name, frame)


def check_actor(scene, index, shot):
    # Switch the active scene so Blender evaluates this actor's own driver graph.
    bpy.context.window.scene = scene

    def find(prefix):
        obj, = (o for o in scene.objects if o.name.startswith(prefix))
        return obj

    rig = find("FaceRig")
    head = find("ICT.Head").data.shape_keys
    tongue = find("Tongue").data.shape_keys
    check_keys(rig, shot)
    for owner in (head, tongue, find("Eye.L"), find("Eye.R")):
        drivers = owner.animation_data.drivers
        targets = {t.id for c in drivers for v in c.driver.variables for t in v.targets if t.id}
        assert rig in targets and not any(t != rig and t.name.startswith("FaceRig") for t in targets)
        assert all(c.is_valid and c.driver.is_valid for c in drivers), owner.name

    def pose(frame):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        return head.evaluated_get(graph).key_blocks

    if index == 0:
        wink = pose(49)
        assert wink["eyeBlink_L"].value > .99 and wink["eyeBlink_R"].value < .01
    elif index == 1:
        assert pose(61)["Kiss"].value > .99
    else:
        scene.frame_set(73)
        assert tongue.evaluated_get(bpy.context.evaluated_depsgraph_get()).key_blocks["Reach"].value > .99

    roll = 97 + 12 * index
    for frame, degrees in ((roll, -22), (roll + 10, 22)):
        scene.frame_set(frame)
        angle = rig.pose.bones["Head"].rotation_euler.y
        assert abs(math.degrees(angle) - degrees) < .001, (scene.name, frame)

    laugh = 145 + 6 * index
    assert pose(laugh - 3)["jawOpen"].value < .01
    assert abs(pose(laugh)["jawOpen"].value - .67) < .001
    for frame in (laugh + 3, 169):
        smile = pose(frame)
        assert smile["jawOpen"].value > .9 and smile["mouthSmile_L"].value > .99
    for frame in (1, 181, 192):
        neutral = pose(frame)
        assert all(abs(k.value) < 1e-5 for k in list(neutral)[1:] if k.name != "Portrait crop")
    print(f"{scene.name}: verified roll at {roll}, laugh at {laugh} and neutral finish")
    return rig.animation_data.action


def test(example, shots):
    bpy.ops.wm.open_mainfile(filepath=str(example))
    master = bpy.context.scene
    score(master)
    actions = set()
    for i, lane in enumerate(LANES):
        strip = master.sequence_editor.strips[lane]
        assert strip.type == "SCENE" and strip.scene_input == "CAMERA" and strip.scene.camera
        assert strip.transform.offset_x == (i - 1) * 640 and strip.transform.offset_y == 0
        render = strip.scene.render
        assert (render.resolution_x, render.resolution_y) == (640, 1080)
        shot = json.loads((shots / f"trio-{lane.lower()}.json").read_text(encoding="utf-8"))
        check_exercise(lane, i, shot)
        actions.add(check_actor(strip.scene, i, shot))
    assert len(actions) == 3
    print("PASS: 3 independent actors, packed stereo score, 16 beats, 12-frame rolls and 6-frame laughs.")


if __name__ == "__main__":
    test(ROOT / "examples" / "ThreeFaces.blend", ROOT / "shots")
