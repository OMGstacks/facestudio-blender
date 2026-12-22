"""Shared checks on the portable Lesson 04 through 08 scenes."""
import io
import json
from pathlib import Path
import wave

import bpy

ROOT = Path(__file__).resolve().parents[1]


def verify_file(scene, shot=None):
    assert len(bpy.data.scenes) == 1 and not bpy.data.libraries
    assert not bpy.data.movieclips and not bpy.data.cache_files
    assert all(not image.filepath for image in bpy.data.images)
    assert all(not t.filepath and not t.use_module for t in bpy.data.texts)
    assert any("ICT-FaceKit" in t.name and "MIT" in t.name for t in bpy.data.texts)
    assert any("MakeHuman" in t.as_string() and "CC0" in t.as_string() for t in bpy.data.texts)
    assert scene.render.filepath.startswith("//renders/")
    if shot is None:
        assert not bpy.data.sounds and not scene.objects["FaceRig"].animation_data.action
        return

    expected = json.loads((ROOT / "shots" / shot).read_text(encoding="utf-8"))
    assert json.loads(bpy.data.texts["Direction.json"].as_string()) == expected
    strip, = scene.sequence_editor.strips
    sound, = bpy.data.sounds
    assert strip.type == "SOUND" and strip.sound == sound
    assert strip.frame_final_duration == scene.frame_end and strip.frame_final_start == 1
    assert not strip.mute and sound.packed_file and sound.filepath.startswith("//")
    with wave.open(io.BytesIO(sound.packed_file.data), "rb") as score:
        assert score.getnchannels() == 2 and score.getsampwidth() == 2
        assert score.getframerate() == 48000 and score.getnframes() == scene.frame_end * 2000
    if shot == "catch-light.json":
        from hand_check import check
        print("Hand check", check(scene), flush=True)
    elif shot == "dont-turn-around.json":
        from dread_check import check
        print("Performance check", check(scene), flush=True)
    elif shot == "glow-cave.json":
        from cave_check import check
        result = check(scene)
        assert result["supported_frames"] == 97 and result["feet_checked"] == 582
        print("Contact check", result, flush=True)


def verify_panel(panel, right_only=False):
    """Exercise the frame shortcuts and selection operators without opening a window."""
    panel.register()
    scene = bpy.context.scene
    original = scene.frame_current
    for frame, _ in panel.CUES:
        assert 'FINISHED' in bpy.ops.facestudio.jump_reach(frame=frame)
        assert scene.frame_current == frame
    for side in ('R' if right_only else 'RL'):
        if not right_only:
            scene.reach_side = side
        for stem in ('Lift', 'Bend', 'Reach'):
            name = stem + '.' + side
            assert 'FINISHED' in bpy.ops.facestudio.select_reach(bone=name)
            assert bpy.context.active_pose_bone.name == name
    scene.frame_set(original)
