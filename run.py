#!/usr/bin/env python3
"""Open a FaceStudio working copy or build a named take with Blender."""
import argparse
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
LESSONS = {
    # command: (display title, example, neutral master, panel)
    "reach": ("Reach", "ScreenReach.blend", "FaceStudio-Reach.blend", "reach_panel.py"),
    "camera": ("Camera Grab", "CameraGrab.blend", "FaceStudio-Camera.blend", "grab_panel.py"),
    "suspense": ("Suspense", "DontTurnAround.blend", "FaceStudio-Suspense.blend", "dread_panel.py"),
    "light": ("Catch Light", "CatchLight.blend", "FaceStudio-Light.blend", "light_panel.py"),
    "cave": ("Glow Cave", "GlowCave.blend", "FaceStudio-Cave.blend", "cave_panel.py"),
}


def find_blender():
    """An explicit BLENDER setting takes priority over automatic discovery."""
    configured = os.environ.get("BLENDER")
    if configured:
        path = Path(configured).expanduser()
        if path.suffix.lower() == ".app":
            path = path / "Contents/MacOS/Blender"
        if path.is_file() and os.access(path, os.X_OK):
            return str(path.resolve())
        raise ValueError(f"Check BLENDER. No executable found at {path}. See docs/running.md.")

    if sys.platform == "darwin":
        for folder in (Path("/Applications"), Path.home() / "Applications"):
            path = folder / "Blender.app/Contents/MacOS/Blender"
            if path.is_file():
                return str(path)
    elif sys.platform == "win32":
        folder = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Blender Foundation"
        for path in sorted(folder.glob("Blender 4.5*/blender.exe"), reverse=True):
            if path.is_file():
                return str(path)

    binary = shutil.which("blender")
    if binary:
        return str(Path(binary).absolute())
    raise ValueError("Blender was not found. Set BLENDER to its executable. See docs/running.md.")


def take_args(args, output):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,60}", args.name):
        raise ValueError("Start the take name with a letter or digit. Use 1–61 letters, digits, _ or -.")
    if re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", args.name, re.IGNORECASE):
        raise ValueError("Choose a different name. This name is reserved on Windows.")
    for suffix in (".blend", ".json", ".mp4"):
        target = output / (args.name + suffix)
        if target.exists() or target.is_symlink():
            raise ValueError(f"{target.name} already exists in output. Choose a new take name.")

    params = [args.name]
    if args.command in LESSONS:
        return [args.command, *params] + (["--preview"] if args.preview else [])
    if args.command == "trio":
        return params + (["--together"] if args.together else [])
    if args.shot is not None:
        if args.bpm is not None:
            raise ValueError("Use --bpm with --prompt. A shot file already sets its timing.")
        shot = args.shot.expanduser().resolve()
        if not shot.is_file():
            raise ValueError(f"Shot file not found at {shot}")
        params.extend(["--shot", str(shot)])
    else:
        if not args.prompt.strip():
            raise ValueError("Enter at least one action, such as 'Blink, smile'.")
        params.extend(["--prompt", args.prompt])
        if args.bpm is not None:
            if not math.isfinite(args.bpm) or args.bpm <= 0:
                raise ValueError("BPM must be a positive, finite number.")
            params.extend(["--bpm", str(args.bpm)])
    if args.preview:
        params.append("--preview")
    return params


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", help="Omit to open the Blender panel.")
    take = sub.add_parser("take", help="Build a take in output/ without a window.", allow_abbrev=False)
    take.add_argument("name", help="New filename stem, e.g. FirstTake")
    source = take.add_mutually_exclusive_group(required=True)
    source.add_argument("--shot", type=Path, help="Path to a shot JSON file")
    source.add_argument("--prompt", help="Quoted action sequence, e.g. 'Blink, smile'")
    take.add_argument("--bpm", type=float, help="Tempo for a prompt (default 100)")
    take.add_argument("--preview", action="store_true", help="Render an MP4, including music for the Face Dance shot")
    trio = sub.add_parser("trio", help="Build three independent scenes on one beat.", allow_abbrev=False)
    trio.add_argument("name", help="New filename stem, e.g. MyTrio")
    trio.add_argument("--together", action="store_true", help="Start all three laughs on frame 145.")
    for key, (title, example, _, _) in LESSONS.items():
        lesson = sub.add_parser(key, help=f"Open {title} or rebuild a named take.", allow_abbrev=False)
        lesson.add_argument("name", nargs="?", help=f"New take name. Omit to open a copy of {example}.")
        lesson.add_argument("--preview", action="store_true", help="Render the new take to MP4 with sound.")
    args = parser.parse_args(argv)

    master = ROOT / "FaceStudio-Dance.blend"
    if not master.is_file():
        master = ROOT / "FaceStudio-Hands.blend"
    tools = ROOT / "tools"
    output = ROOT / "output"
    try:
        title, panel = "FaceStudio", "panel.py"
        builder = "trio.py" if args.command == "trio" else "take.py"
        if args.command in LESSONS:
            title, example, rig, panel = LESSONS[args.command]
            if args.preview and not args.name:
                parser.error("Add a fresh take name before --preview.")
            master = ROOT / rig if args.name else ROOT / "examples" / example
            builder = "perform.py"
        params = take_args(args, output) if getattr(args, "name", None) is not None else None
        required_files = [master, tools / "take.py", tools / "prompt.py", tools / "channels.py"]
        if params is None:
            required_files.append(tools / panel)
            if args.command in ("camera", "light", "suspense", "cave"):
                required_files.append(tools / "reach_panel.py")
            if args.command == "light":
                required_files.append(tools / "hand_check.py")
        elif args.command in ("suspense", "cave"):
            required_files.append(tools / "perform.py")
        elif args.command in LESSONS:
            required_files.extend(tools / path for path in
                                  ("perform.py", "reach_rig.py", "screen_reach.py", "reach_face.py"))
            if args.command == "light":
                required_files.extend(tools / path for path in
                                      ("catch_light.py", "light_rig.py", "light_wrist.py",
                                       "light_face.py", "light_music.py", "hand_check.py",
                                       "camera_grab.py", "grab_face.py"))
            elif args.command == "camera":
                required_files.extend(tools / path for path in
                                      ("camera_grab.py", "grab_face.py", "camera_grab_music.py"))
            else:
                required_files.append(tools / "reach_music.py")
        elif args.command == "trio":
            required_files.extend([ROOT / "FaceStudio-Dance.blend", tools / "trio.py",
                                   tools / "trio_moves.py", tools / "three_beat.py", tools / "dance_lights.py"])
        if args.command in ("suspense", "cave"):
            # Both lesson panels run geometry checks on the shared hand rig.
            required_files.extend(tools / path for path in
                                  ("hand_check.py", "reach_rig.py", "hand_data.py", "stage.py"))
            required_files.extend(ROOT / "source" / "MakeHuman" / path for path in
                                  ("base.obj", "default.mhskel", "default_weights.mhw"))
            if args.command == "suspense" or params is not None:
                required_files.extend(tools / path for path in
                                      ("light_rig.py", "camera_grab.py", "grab_face.py",
                                       "screen_reach.py", "reach_face.py"))
            if args.command == "suspense":
                required_files.extend(tools / path for path in
                                      ("dread_rig.py", "dread_face.py", "dread_check.py"))
                if params is not None:
                    required_files.append(tools / "dread_music.py")
            else:
                required_files.extend(tools / path for path in ("cave_check.py", "cave_arm.py"))
                if params is not None:
                    required_files.extend(tools / path for path in
                                          ("cave.py", "cave_wings.py", "cave_set.py", "cave_music.py"))
        for required in required_files:
            if not required.is_file():
                raise ValueError(f"Missing {required.name}. Extract the complete project before running.")
        with master.open("rb") as source_file:
            if source_file.read(64).startswith(b"version https://git-lfs.github.com/spec/"):
                raise ValueError("The master is a Git LFS pointer. Download the full Blender file first.")
        blender = find_blender()
        output.mkdir(exist_ok=True)
        if params is None:
            folder = Path(tempfile.mkdtemp(prefix="Session-", dir=str(output)))
            copy = folder / "Session.blend"
            shutil.copyfile(master, copy)
            print(f"Opening the working copy at {copy}", flush=True)
            print(f"In the 3D View, press N if needed and choose {title}.", flush=True)
            command = [blender, str(copy), "--python-exit-code", "1", "--python", str(tools / panel)]
        else:
            command = [blender, "--background", "--factory-startup", "--python-exit-code", "1",
                       "--python", str(tools / builder), "--", *params]
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode == 0 and params is not None:
            print(f"Take saved to {output / (args.name + '.blend')}")
        return result.returncode
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
