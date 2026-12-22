"""Bake a new Lesson 04 through 08 performance, keeping the bundled sample intact."""
import argparse
import json
from pathlib import Path
import re
import sys
import tempfile

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from channels import ROOT
from take import preview


def pack_score(scene, title, filename, write_score):
    """Build the original score in scratch space and include it in the scene."""
    # Keep machine-specific temporary folders out of the saved sequencer data.
    with tempfile.TemporaryDirectory(dir=ROOT / "output") as tmp:
        wav = Path(tmp) / filename
        write_score(wav)
        editor = scene.sequence_editor_create()
        sound = editor.strips.new_sound(title + "  /  120 BPM", bpy.path.relpath(str(wav)), 1, 1)
        bpy.ops.file.pack_all()
        if not sound.sound.packed_file or sound.frame_final_duration != scene.frame_end:
            raise RuntimeError("Check the packed score length.")
        sound.sound.filepath = "//" + wav.name
    scene.sync_mode = "AUDIO_SYNC"
    scene["Tempo"] = 120


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("lesson", choices=("reach", "camera", "light", "suspense", "cave"))
    parser.add_argument("name")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args(argv)
    if not bpy.app.background:
        parser.error("Use a fresh background process.")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,60}", args.name):
        parser.error("Use a short take name with letters, digits, _ or -.")
    dest = ROOT / "output" / args.name
    dest.parent.mkdir(exist_ok=True)
    for suffix in (".blend", ".json", ".mp4"):
        path = dest.with_suffix(suffix)
        if path.exists() or path.is_symlink():
            raise FileExistsError(f"{path.name} exists. Choose a fresh take name.")

    if args.lesson == "reach":
        from screen_reach import animate
        from reach_music import write as write_score
        master = "FaceStudio-Reach.blend"
        title, filename = "Screen Reach", "ScreenReach-120.wav"
    elif args.lesson == "camera":
        from camera_grab import animate
        from camera_grab_music import write_score
        master = "FaceStudio-Camera.blend"
        title, filename = "Camera Grab", "CameraGrab-120.wav"
    elif args.lesson == "light":
        from catch_light import animate
        from light_music import write_score
        master = "FaceStudio-Light.blend"
        title, filename = "Catch the Light", "CatchLight-120.wav"
    elif args.lesson == "suspense":
        from dread_rig import animate
        from dread_music import write_score
        master = "FaceStudio-Suspense.blend"
        title, filename = "Don’t Turn Around", "DontTurnAround-120.wav"
    else:
        from cave import animate
        from cave_music import write_score
        master = "FaceStudio-Cave.blend"
        title, filename = "Glow Cave", "GlowCave-120.wav"

    bpy.ops.wm.open_mainfile(filepath=str(ROOT / master), use_scripts=False)
    scene = bpy.context.scene
    shot = animate(scene, scene.objects["FaceRig"], args.name)
    if args.lesson == "light":
        from hand_check import check
        # Reject an invalid pose before writing any new take, JSON or preview.
        print("Hand check", check(scene), flush=True)
    elif args.lesson == "suspense":
        from dread_check import check
        print("Performance check", check(scene), flush=True)
    elif args.lesson == "cave":
        from cave_check import check
        print("Contact check", check(scene), flush=True)
    directions = json.dumps(shot, ensure_ascii=False, indent=2) + "\n"
    bpy.data.texts["Direction.json"].from_string(directions)
    pack_score(scene, title, filename, write_score)
    scene.render.filepath = "//renders/" + args.name + "_"
    scene.frame_set(1)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest.with_suffix(".blend")), compress=True, relative_remap=False)
    dest.with_suffix(".json").write_text(directions, encoding="utf-8")
    if args.preview:
        preview(scene, dest.with_suffix(".mp4"))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:])
