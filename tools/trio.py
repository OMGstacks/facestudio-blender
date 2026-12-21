"""Assemble three editable portrait scenes and one packed score in Blender 4.5."""
import argparse
import json
import re
from pathlib import Path
import sys
import tempfile

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import dance_lights as lights
import take
import three_beat
from trio_moves import LANES, shot


def lighting(index):
    """Keep a recognizable color family on each screen. Accent the lead on the beat."""
    palettes = [
        [(lights.CYAN, lights.BLUE), (lights.ICE, lights.CYAN),
         (lights.BLUE, lights.CYAN), (lights.CYAN, lights.ICE)],
        [(lights.VIOLET, lights.PINK), (lights.PINK, lights.VIOLET),
         (lights.BLUE, lights.PINK), (lights.VIOLET, lights.ROSE)],
        [(lights.GOLD, lights.ROSE), (lights.ROSE, lights.GOLD),
         (lights.GOLD, lights.PINK), (lights.ROSE, lights.GOLD)],
    ]
    palette = palettes[index]
    cues = []
    for beat in range(16):
        accent = beat % 4
        left, right = palette[(beat // 4 + (accent == 2)) % 4]
        gain = 1.17 if accent == index else (.96 if accent == 3 else .64)
        if beat == 15:
            left, right = palette[0]
        cues.append((left, right, gain * .88, gain))
    return tuple(cues)


def portrait(folder, index, data):
    """Start from a clean rig so each set of drivers targets its own armature."""
    lane = LANES[index]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "FaceStudio-Dance.blend"), use_scripts=False)
    scene = bpy.context.scene
    scene.name = f"0{index + 1}   {lane}"
    if (data["fps"], data["duration"], data["bpm"]) != (24, 8, 120) or data.get("face_dance"):
        raise ValueError("Use three 8-second shots at 24 fps and 120 BPM without individual soundtracks.")
    take.bake(scene, scene.objects["FaceRig"], data, "Trio " + lane)
    original = lights.CUES
    try:
        lights.CUES = lighting(index)
        lights.setup(scene)
    finally:
        lights.CUES = original
    scene.render.resolution_x = 640
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.use_sequencer = False
    scene.camera.data.lens = 84
    scene.camera.data.shift_y = -.025
    scene.render.filepath = "//renders/ThreeFaces_"
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / (lane + ".blend")), relative_remap=False)


def assemble(folder, performances, dest, together):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    master = bpy.context.scene
    master.name = "00   Three Faces, One Beat"
    master.render.resolution_x = 1920
    master.render.resolution_y = 1080
    master.render.resolution_percentage = 100
    master.render.fps, master.render.fps_base = 24, 1
    master.frame_start, master.frame_end = 1, 192
    master.render.use_sequencer = True
    master.render.filepath = "//renders/ThreeFaces_"
    master.render.image_settings.file_format = "PNG"
    master.view_settings.view_transform = "AgX"
    master.view_settings.look = "AgX - Medium High Contrast"
    master.sync_mode = "AUDIO_SYNC"
    master["Tempo"] = 120
    strips = master.sequence_editor_create().strips
    music = folder / "ThreeFaces-120.wav"
    three_beat.write_score(music)
    track = strips.new_sound("One Beat   /   120 BPM", str(music), channel=1, frame_start=1)
    for i, lane in enumerate(LANES):
        with bpy.data.libraries.load(str(folder / (lane + ".blend")), link=False) as (src, dst):
            dst.scenes = src.scenes[:1]
        scene = dst.scenes[0]
        strip = strips.new_scene(lane, scene, channel=i + 2, frame_start=1)
        strip.scene_input = "CAMERA"
        strip.blend_type = "ALPHA_OVER"
        strip.transform.offset_x = (i - 1) * 640
        strip.select = False
        bpy.data.texts.new(lane + ".json").write(json.dumps(performances[i], indent=2))
    # Text blocks do not belong to any one scene. Retain them on save.
    with bpy.data.libraries.load(str(ROOT / "FaceStudio-Dance.blend"), link=False) as (src, dst):
        dst.texts = list(src.texts)
    for text in dst.texts:
        text.use_fake_user = True
    if not any("ICT-FaceKit" in text.name for text in dst.texts):
        raise ValueError("Check the license in FaceStudio-Dance.blend.")
    for cue in performances[0]["markers"]:
        master.timeline_markers.new(cue["label"], frame=1 + round(24 * cue["t"]))
    bpy.ops.file.pack_all()
    if not track.sound.packed_file or track.frame_final_duration != 192:
        raise RuntimeError("Check the eight-second packed score.")
    track.sound.filepath = "//" + music.name
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.type = "SEQUENCE_EDITOR"
            space = area.spaces.active
            space.view_type = "SEQUENCER_PREVIEW"
            space.show_region_ui = False
    timing = "All three laugh at 145." if together else "Laughter travels at frames 145, 151 and 157."
    bpy.data.texts.new("00  Three Faces").write(f"""THREE FACES, ONE BEAT     /     FaceStudio 03

Use Save As to make a working copy. Press Space in scene 00 for a preview.
Press F12 at frame 61 for the kiss. Try 97, 109 and 121 for the head tilts.
{timing} Everyone returns to neutral at 181.

Switch scenes in the top bar to edit 01 Left, 02 Center or 03 Right.
In the Animation workspace select that scene's FaceRig in Pose Mode.
Head, Gaze, Lips and Jaw are pose controls. The Face bone has custom
properties for the kiss, shoulders and tongue. Return to scene 00 and
the Layout workspace to see the three shots together.

One beat is 12 frames at 24 fps. All three scenes share one packed score.
See docs/three-faces.md in the project for the timing exercise and credits.
""")
    master.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    parser.add_argument("--together", action="store_true")
    args = parser.parse_args(argv)
    if not bpy.app.background:
        raise RuntimeError("Run this builder in a fresh Blender background process.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,60}", args.name):
        parser.error("Use a short take name.")
    dest = ROOT / "output" / (args.name + ".blend")
    dest.parent.mkdir(exist_ok=True)
    if dest.exists() or dest.is_symlink():
        raise FileExistsError("Choose a new take name.")
    performances = [shot(lane, together=args.together) for lane in LANES]
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        for i, data in enumerate(performances):
            portrait(Path(tmp), i, data)
        assemble(Path(tmp), performances, dest, args.together)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:])
