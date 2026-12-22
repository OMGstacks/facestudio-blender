# FaceStudio

Animate a blink, a cheek pull, a camera move or a hand catching a ball of light. FaceStudio is a set of **Blender 4.5 LTS** rigs with editable keyframes, articulated hands and optional control panels. Play the example scenes without installing add-ons or creating an account.

[**Download the project ZIP**](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip) · [Setup](docs/running.md) · [01 · Cheek pull](docs/cheek-pull.md) · [02 · Face dance](docs/face-dance.md) · [03 · Three faces](docs/three-faces.md) · [04 · Screen reach](docs/screen-reach.md) · [05 · Camera grab](docs/camera-grab.md) · [06 · Catch the light](docs/catch-light.md) · [07 · Don’t Turn Around](docs/dont-turn-around.md) · [08 · Glow Cave](docs/glow-cave.md)

## Lesson 08 · How much does a butterfly weigh?

Open [GlowCave.blend](examples/GlowCave.blend) and step from **97** to **101**. The butterfly has landed. The finger is still sinking. By **108** it has sprung back just above its starting height.

![Four fingertip poses show the landing at 97, the dip at 101, the rebound at 108 and the settling pose at 114.](docs/glow-cave.svg)

[Release the perch at frame 145](docs/glow-cave.md#release-the-perch-at-frame-145) and watch the butterfly slip away from the hand. The [contact check](tools/cave_check.py) measures all six feet against the posed skin through the entire lift.

## Lesson 07 · What gives away the knock?

Open [DontTurnAround.blend](examples/DontTurnAround.blend) and step from frame **48** to **55**. The eyes move at **49**. Six frames later the head turns. Watch the nose to see how long the performer stays still.

![The eyes start moving at frame 49 and the head follows at 55.](docs/dont-turn-around.svg)

[Change the lamp at frame 171](docs/dont-turn-around.md#try-one-key-at-frame-171) and render the same recoil under two lighting conditions. The ten-second example includes an original score with a sudden shriek at seven seconds. Start with the volume low.

## Lesson 06 · Can an open hand hold light?

Open [CatchLight.blend](examples/CatchLight.blend) and render frame **121** with **F12**. The fingers squeeze a glowing red ball. Render **145**. The fingers have opened, yet the light still sits in the palm. What keeps it there?

![The palm holds the light from frame 49 through 181. Finger pressure peaks at 97 and 121, then drops to zero at 145.](docs/catch-light.svg)

[Try changing one key](docs/catch-light.md) and follow the thumb through the turn. The [hand check](tools/hand_check.py) tests the rig as you build a take. The lesson shows how to check the resulting pictures for a wrist that looks backwards.

## Lesson 05 · Why does the grip look like air?

Open [CameraGrab.blend](examples/CameraGrab.blend) and press **F12** at frame **121**. The fingers curl around an invisible edge. Set **roll** on **Camera Grip** from **−18.5** to **0**. The room levels out while the fingers stay put.

![A camera roll changes the angle of the lights and performer. Both hands stay at the edges of the picture.](docs/camera-grab.svg)

[Try the wrist lock test](docs/camera-grab.md), then render the same frame in [CameraEdge.blend](examples/CameraEdge.blend). This second staging moves the fingers outside the central view and lets the thumb pads peek inside the frame. Which one makes you feel the camera in the performer's hands?

## Lesson 04 · How long does a pinch last?

In [ScreenReach.blend](examples/ScreenReach.blend), the performer reaches out and pinches the air on a musical accent. The fingertips stay together from **169** to **181** as the wrist moves back. That's one beat at 120 BPM.

[Change just the first key](docs/screen-reach.md) and press **Space**. Listen for the pop. How many frames pass before the fingers meet?

## Lesson 03 · Can you pass a laugh across the screen?

Open [ThreeFaces.blend](examples/ThreeFaces.blend) in Blender 4.5 LTS. In scene **00**, press **F12** at frame **148**. One face has cracked up. The other two are still watching. At **154** the center face joins in.

![Three head tilts spaced 12 frames apart and three laughs spaced 6 frames apart.](docs/three-faces.svg)

[Try the six-frame delay](docs/three-faces.md). Change where the middle face looks, then make all three laugh at once. The three rigs and original 120 BPM score are packed into one eight-second example.

## Lesson 02 · Can you make one cheek hit a beat late?

Extract the ZIP, open [FaceDance.blend](examples/FaceDance.blend) and press **Space**. The eight-second scene includes its original music, 16 beat markers and animated lights. Press **F12** at frame **49** for the fish face, then at **73** for the raspberry.

At 120 BPM and 24 fps, **one beat is 12 frames**. [Delay the right cheek from frame 49 to 61](docs/face-dance.md) and watch the cheeks land on consecutive kicks. The lighting and music stay in place.

## Lesson 01 · See the grip work in a minute

![Timing diagram for the five-second demo. Pinch at frame 25, pull twice, then release before pressing inward.](docs/timing.svg)

1. Extract the ZIP. Open [examples/CheekExtreme.blend](examples/CheekExtreme.blend) in Blender. Put the pointer over the 3D View and press **Space**.
2. Scrub between frames **35**, **41** and **46**. The grip stays closed as the cheeks relax slightly, then stretch a second time.
3. Pause at **85**. Press **F12** to see the hands press the cheeks upward under the studio lights. Choose **File → Save As** before making edits.

| Start with | Learn to control | Inspect these frames |
| --- | --- | --- |
| [SecondLook](examples/SecondLook.blend) | Eye direction, head turns and a wink | 7 and 19 |
| [CheekTest](examples/CheekTest.blend) | Contact between a fingertip and the cheek | 20, 25 and 37 |
| [CheekExtreme](examples/CheekExtreme.blend) | A double tug, quick release and strong squeeze | 35, 41, 46, 54 and 85 |
| [FaceDance](examples/FaceDance.blend) | Cheek hollows, tongue flutter, eye rolls, shoulders and beat lighting | 49, 73, 109, 133 and 145 |
| [ThreeFaces](examples/ThreeFaces.blend) | Independent performances, reaction timing and split-screen composition | 97, 109, 121, 148, 154 and 160 |
| [ScreenReach](examples/ScreenReach.blend) | Shoulder, elbow, wrist and finger timing with a fixed lens | 73, 133, 157, 169, 181 and 283 |
| [CameraGrab](examples/CameraGrab.blend) | Two independent wrist locks, a roll and a lens tap | 85, 91, 121, 181, 205 and 223 |
| [CameraEdge](examples/CameraEdge.blend) | A second way to stage the grip | Compare both camera examples at 121 |
| [CatchLight](examples/CatchLight.blend) | A moving light, palm contact, two squeezes and a release | 49, 97, 121, 145, 181 and 193 |
| [DontTurnAround](examples/DontTurnAround.blend) | Eye timing, pupil size, breath and a sudden change of light | 48, 49, 54, 55, 171 and 193 |
| [GlowCave](examples/GlowCave.blend) | Wing hinges, fingertip contact and a traveling wave of light | 97, 101, 108, 145, 193 and 229 |

## Open the lesson panels

With Python 3 installed, run `python3 run.py reach`, `python3 run.py camera`, `python3 run.py light`, `python3 run.py suspense` or `python3 run.py cave` from the extracted folder. Press **N** in the 3D View and choose **Reach**, **Camera Grab**, **Catch Light**, **Suspense** or **Glow Cave**. Each command opens a working copy of the animated example. On Windows use `py -3` in place of `python3`. The [setup guide](docs/running.md) includes rebuild and preview commands.

## Direct a take

With Python 3 installed, open a terminal in the extracted folder. Run `python3 run.py` on macOS or Linux, or `py -3 run.py` on Windows. This opens a fresh working copy of [the dance rig](FaceStudio-Dance.blend), which includes the [hand controls](FaceStudio-Hands.blend). In the 3D View press **N**, choose **FaceStudio**, type the following and click **Create take**.

> Pull both cheeks outward, squish my face, release, smile

Press **Space** to play. Save to keep your edits. Opening a scene directly gives you playback and manual controls. The launcher loads the prompt panel for that session.

The panel understands a [small set of phrases](docs/running.md). For precise timing, edit one of the [shot files](shots). These commands make new takes in `output/`.

```sh
python3 run.py take Wink --prompt "Blink, smirk, wink left on beat 4" --bpm 100
python3 run.py take DoubleTug --shot shots/cheek-extreme.json --preview
python3 run.py take MyDance --shot shots/face-dance.json --preview
python3 run.py trio Together --together
```

## What drives the movement?

The 53 expression channels come from the USC ICT Face Model Light. The cheek rig has 15 finger joints and nine controls per hand. Eight additional shapes gather, pull and compress the skin.

The [Reach rig](FaceStudio-Reach.blend) adds a clothed torso and two arms. Guide the wrists and elbows, then set individual finger bends. The [Camera rig](FaceStudio-Camera.blend) adds six camera controls and a grip target for each wrist. The [Light rig](FaceStudio-Light.blend) lets the eyes and head track a moving light that can follow the right palm. The [Suspense rig](FaceStudio-Suspense.blend) adds nine controls for pupils, breathing, posture and lighting. The [Cave rig](FaceStudio-Cave.blend) gives a butterfly a place to land on the right index finger. The rigs have no collision solver. Check fingertip contact from the side and judge the silhouette in camera view.

The [cheek lesson](docs/cheek-pull.md) explains the sliders, contact order and optional motion transfer. The [dance lesson](docs/face-dance.md) adds nine pose controls and shows how to time them to music. The animation runs locally. No image, voice, API key or AI service is required. You can use your own character references for an optional video experiment.

## Source and credits

The FaceStudio code and tutorials are available under the [MIT license](LICENSE). This includes the [dance](tools/beat120.py), [trio](tools/three_beat.py), [reach](tools/reach_music.py), [camera](tools/camera_grab_music.py), [light](tools/light_music.py), [suspense](tools/dread_music.py) and [cave](tools/cave_music.py) music generators. The original underlying assets retain their own terms.

- The generic head and expression targets come from [USC ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit/tree/da5f95a607f5e6b37755b38d3385d7f2853732e5). See the [USC MIT license](ICT-LICENSE.txt) and [contributor credits](source/ICT-CREDITS.md).
- The upper body and hands use [MakeHuman](https://github.com/makehumancommunity/makehuman) mesh, skeleton and weighting data released under CC0. See [sources and rebuild steps](docs/source.md).

The facial performance experiments of [Ben Crawshaw](https://www.instagram.com/bencrawshaw3d/) inspired this exercise. FaceStudio is an independent implementation with its own rig controls and choreography.
