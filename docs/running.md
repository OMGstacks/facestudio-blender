# Run FaceStudio

## Play a finished example

In Blender 4.5 LTS, open a file from [examples](../examples), move your pointer over the 3D View or Sequencer and press **Space**. If you changed Blender's spacebar shortcut, use the timeline's play button. You can inspect these keyframes without the launcher.

| File | What to watch |
| --- | --- |
| [SecondLook.blend](../examples/SecondLook.blend) | Eyes lead the head turn, then a raised brow and a wink |
| [CheekTest.blend](../examples/CheekTest.blend) | Fingers pinch and release the cheeks before both palms press inward |
| [CheekExtreme.blend](../examples/CheekExtreme.blend) | A larger double tug, spring back and squeeze |
| [FaceDance.blend](../examples/FaceDance.blend) | An eight-second performance with 16 beat markers, colored lights and the packed 120 BPM instrumental |
| [ThreeFaces.blend](../examples/ThreeFaces.blend) | Three independent faces on one beat. Open scene 00 and render frame 148. |
| [ScreenReach.blend](../examples/ScreenReach.blend) | The hand closes on a pop at frame 169 and holds for half a second. |
| [CameraGrab.blend](../examples/CameraGrab.blend) | Level the camera at frame 121, then inspect the one-handed tap at 205. |
| [CameraEdge.blend](../examples/CameraEdge.blend) | Compare its thumb placement with CameraGrab at frame 121. |
| [CatchLight.blend](../examples/CatchLight.blend) | Watch the wrist dip on the catch at 49. Compare the red squeeze at 121 with the open palm at 145. A bright flash fills the frame at eight seconds. |
| [DontTurnAround.blend](../examples/DontTurnAround.blend) | The eyes move at 49 and the head follows at 55. Start with the volume low for the shriek at seven seconds. |
| [GlowCave.blend](../examples/GlowCave.blend) | Watch the finger dip at 101, lift the butterfly at 145 and let go after 193. |

Use **File → Save As** to keep an edited copy of an example.

## Make your first take

For the launcher, install Blender 4.5 LTS and Python 3. The launcher uses the Python standard library. Blender runs the animation scripts with its own Python. No extra Python packages, add-on installation or account are needed.

1. Extract the whole download to a folder where you can save files. Keep `run.py`, the seven master files and the `examples/`, `source/`, `tools/` and `shots/` folders together.
2. Open Terminal on macOS or Linux, or PowerShell on Windows. Type `cd ` followed by the quoted path to the folder containing `run.py`. For example, `cd "Downloads/facestudio-blender-main"` works from your home folder if the extracted folder has that name.
3. Run the command for your system.

   | System | Open a working copy | Check Python |
   | --- | --- | --- |
   | macOS or Linux | `python3 run.py` | `python3 --version` |
   | Windows PowerShell | `py -3 run.py` | `py -3 --version` |

   If your Python 3 command is `python`, use `python run.py`. Leave the terminal open while Blender is running. Each launch copies the master to a unique `output/Session-…/Session.blend`. The terminal prints the exact path.

4. In the 3D View, press **N** if the sidebar is hidden. Choose **FaceStudio** and try this sequence.

   > Pull both cheeks outward, squish my face, release, smile

5. Click **Create take**, then press **Space** to play. Save the working copy with **Ctrl S** on Windows or Linux, or **Cmd S** on macOS.

The panel accepts short actions separated by commas or “then”. Try “Glance right, blink, raise left eyebrow, smirk, wink on beat 6”. Left and right are the character's own sides. Set **BPM** for beat timing. Beat 1 starts at frame 1.

The launcher prefers the dance master and falls back to the hands master if the dance file is absent. On the dance master the panel starts at **120 BPM** and offers **Performance controls**. Try “Fish face, blow a raspberry, roll eyes, kiss, shrug left, scream”. These prompts make silent poses. The [timed dance shot](face-dance.md) adds the instrumental and stage lighting.

The panel loads for this Blender session. Reopening a saved file directly gives you the rig and the editable animation. Run the launcher again for a fresh panel session. Use **Dope Sheet → Action Editor** to revisit earlier takes in the same session file.

## Open the lesson sidebars

Use the following commands in the extracted project folder. Each opens a fresh copy of the animated example. Press **N** in the 3D View to see the sidebar. The lesson controls also work through Blender's built-in properties if you open the example directly.

| Example | macOS or Linux | Windows PowerShell | Sidebar |
| --- | --- | --- | --- |
| [Lesson 04](screen-reach.md) | `python3 run.py reach` | `py -3 run.py reach` | **Reach** |
| [Lesson 05](camera-grab.md) | `python3 run.py camera` | `py -3 run.py camera` | **Camera Grab** |
| [Lesson 06](catch-light.md) | `python3 run.py light` | `py -3 run.py light` | **Catch Light** |
| [Lesson 07](dont-turn-around.md) | `python3 run.py suspense` | `py -3 run.py suspense` | **Suspense** |
| [Lesson 08](glow-cave.md) | `python3 run.py cave` | `py -3 run.py cave` | **Glow Cave** |

Add a fresh name to rebuild an animated take in the background. The commands below write an editable scene and JSON record in `output/`. With `--preview` Blender also renders a movie with music. On Windows replace `python3` with `py -3`.

```sh
python3 run.py reach MyReach
python3 run.py camera MyCamera --preview
python3 run.py light MyLight --preview
python3 run.py suspense MySuspense --preview
python3 run.py cave MyCave --preview
```

The [reach](../shots/screen-reach.json), [camera](../shots/camera-grab.json), [light](../shots/catch-light.json), [suspense](../shots/dont-turn-around.json) and [cave](../shots/glow-cave.json) JSON files record the poses for inspection. To change the timing, edit a copy of a Blender example or change the scripts for [Reach and Camera Grab](source.md#rebuild-the-reach-and-camera-scenes), [Catch Light](source.md#rebuild-the-light-scene), [Suspense](source.md#rebuild-the-suspense-scene) or [Glow Cave](source.md#rebuild-the-cave-scene) and build another named take.

The light builder checks the hand before saving the take. For a manual edit, use **Catch Light → Check Hands** in the sidebar. [Lesson 06](catch-light.md#check-the-hand) explains how to inspect a flagged frame and rerun the check on a saved file.

The suspense builder checks the full ten-second performance. After keying an edit, click **Suspense → Check performance**. [Lesson 07](dont-turn-around.md#check-the-timing) explains how to check the eyes, head and hands and scan a saved file.

The cave builder checks both hands and the butterfly’s six feet. Key your edits and use **Glow Cave → Check contact** to inspect the lift. [Lesson 08](glow-cave.md#check-contact) explains how to find a gap under a foot and scan a saved take.

## Make a take from the terminal

The `take` command runs Blender in the background. Choose a new name each time. Start with a letter or digit and use letters, digits, underscores or hyphens. Quote prompts and paths containing spaces.

**macOS or Linux**

```sh
python3 run.py take FirstPull --prompt "Pull both cheeks outward, hold for 1 second, release, grin"
python3 run.py take TimedWink --prompt "Blink, smirk, wink on beat 6" --bpm 100
python3 run.py take BigStretch --shot shots/cheek-extreme.json --preview
python3 run.py take DanceMoves --prompt "Fish face, blow a raspberry, roll eyes, kiss, shrug left, scream" --bpm 120
python3 run.py take MyDance --shot shots/face-dance.json --preview
```

**Windows PowerShell**

```powershell
py -3 run.py take FirstPull --prompt "Pull both cheeks outward, hold for 1 second, release, grin"
py -3 run.py take TimedWink --prompt "Blink, smirk, wink on beat 6" --bpm 100
py -3 run.py take BigStretch --shot "shots\cheek-extreme.json" --preview
py -3 run.py take DanceMoves --prompt "Fish face, blow a raspberry, roll eyes, kiss, shrug left, scream" --bpm 120
py -3 run.py take MyDance --shot "shots\face-dance.json" --preview
```

Look in `output/` for the editable `.blend` and a copy of the take's `.json` directions. Adding `--preview` also renders an MP4. The [Face Dance shot](../shots/face-dance.json) includes AAC audio. Other shots passed to `take` and plain prompts render silently. Rendering takes longer than creating keyframes. To save time, try your first pass without `--preview`.

The command line defaults to 100 BPM for prompts. Set `--bpm 120` for a 12-frame beat at 24 fps. This option sets the tempo for directions such as “wink on beat 4”. Shot files supply their own timing, so omit `--bpm` when using `--shot`.

Use either `--prompt` or `--shot`. The phrase parser works best with short, literal actions. For overlapping gestures or separate left and right timing, edit a copy of [cheek-test.json](../shots/cheek-test.json), [cheek-extreme.json](../shots/cheek-extreme.json) or [second-look.json](../shots/second-look.json). Shot timing is in seconds. The elastic shot includes `"cheek_style": "elastic"` for the stronger stretch and wider framing. Relative shot paths start in your terminal's current folder. Outputs always go under the project folder.

## Point the launcher to Blender

The launcher checks the usual macOS application folders or Windows Blender 4.5 installation, then looks for `blender` on your command path. If Blender is elsewhere, set `BLENDER` to your actual executable in the same terminal. This setting takes priority and lasts for that terminal session.

**macOS**

```sh
export BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
python3 run.py
```

**Windows PowerShell**

```powershell
$env:BLENDER = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
py -3 run.py
```

**Linux**

```sh
export BLENDER="/usr/bin/blender"
python3 run.py
```

## Build the trio

Run `python3 run.py trio MyTrio` to bake three portraits and the original music into `output/MyTrio.blend`. Add `--together` to synchronize the laughter. The examples and masters are preserved. See [the six-frame timing exercise](three-faces.md).

## If something goes wrong

- **Missing master or tools.** Extract the full project. Check that your chosen example and its matching master are present. A tiny Git LFS pointer only contains a reference to the file. The dance shot and its nine extra pose controls require `FaceStudio-Dance.blend`.
- **No music.** For the trio, return to scene 00. The portrait scenes are silent. For the dance, use `examples/FaceDance.blend` or a take from `shots/face-dance.json`. For Reach, Camera Grab, Catch Light, Suspense and Glow Cave, use the animated files in `examples/`. The neutral masters are silent. Check the sound strip in the Video Sequencer. See [rebuilding the beat](source.md#rebuild-the-music).
- **No light.** For the full glow and colored reflections, render frame **97** in `examples/CatchLight.blend` with **F12**. If starting from `FaceStudio-Light.blend`, select **Light Console** in Object Mode and set **glow** to **1** in **Object Properties → Custom Properties**.
- **No panel.** Launch with `run.py` and check the 3D View sidebar in the new session. The terminal displays script errors.
- **Unsupported action.** Try “Blink, smile” or use a shot file. The panel validates a new prompt before replacing the current action.
- **Take name taken.** Pick a fresh name. A previous run may already have saved the Blender file even if rendering was interrupted.
- **More options.** Run `python3 run.py take --help` or `py -3 run.py take --help`.
