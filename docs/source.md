# Source data and reproducible builds

The ready-to-play files do not need the original OBJ collection. To rebuild the neutral master, work in a **separate copy** because the builders replace the master files in that copy.

1. Install Blender 4.5 LTS and Git. Run the following commands from the project root. Replace `blender` with the Blender executable path if needed.
2. The first builder checks the expression list and constructs the face, controls, eyes, camera and lighting. The second adapts the hand geometry and adds wrist and cheek drivers. The third reads that hands master and writes `FaceStudio-Dance.blend` with the extra facial and shoulder controls. The next two add the upper body and camera controls in sequence. [The light master](#rebuild-the-light-scene) builds on the camera master. Both [Suspense](#rebuild-the-suspense-scene) and [Glow Cave](#rebuild-the-cave-scene) start from the light master.
3. The supplied examples preserve their original direction. Running the first cheek shot again uses a slightly refined wrist path as the hands turn inward.

```sh
git clone https://github.com/USC-ICT/ICT-FaceKit.git source/ICT-FaceKit
git -C source/ICT-FaceKit checkout da5f95a607f5e6b37755b38d3385d7f2853732e5
blender -b --factory-startup --python-exit-code 1 -P tools/build.py
blender -b --factory-startup --python-exit-code 1 -P tools/hands.py
blender -b --factory-startup --python-exit-code 1 -P tools/dance_rig.py
blender -b --factory-startup --python-exit-code 1 -P tools/reach_rig.py
blender -b --factory-startup --python-exit-code 1 -P tools/camera_grab.py
```

## Rebuild the music

[FaceDance.blend](../examples/FaceDance.blend) has a packed sound strip. To create another musical performance, run the command below. The [take builder](../tools/take.py) uses Blender's bundled NumPy to synthesize `audio/FaceDance-120.wav` if missing, packs it into the new take and adds the [stage light cues](../tools/dance_lights.py). The repository omits the separate WAV.

```sh
python3 run.py take FaceDanceNew --shot shots/face-dance.json --preview
```

After changing [the synth](../tools/beat120.py), run `python3 tools/beat120.py` to replace the local WAV. Then build a take with a fresh name. Earlier Blender files retain their packed audio. On Windows, use `py -3` in place of `python3`. The synth produces 384,000 stereo sample frames at 48 kHz and 16 bits. Its four bars use original synthesized sounds. The synthesizer code and tutorials share the [MIT license](../LICENSE).

## Rebuild the three-face scene

Run `python3 run.py trio MyTrio` from the extracted folder. [The builder](../tools/trio.py) starts from the public dance master three times and appends the scenes into one edit. It uses Blender’s NumPy to create the [four-bar instrumental](../tools/three_beat.py) in a temporary directory. The finished file packs the sound and includes each performance as a text block. Start from [the pose generator](../tools/trio_moves.py) to change the timing. The [trio test](../tools/test_trio.py) compares the default keys with the three JSON files and verifies the synchronized variation.

## Rebuild the reach and camera scenes

The [reach builder](../tools/reach_rig.py) starts from the dance master and writes [FaceStudio-Reach.blend](../FaceStudio-Reach.blend). It hides the cheek hands, binds an upper body to the existing armature and gives each wrist a target. The [camera builder](../tools/camera_grab.py) reads the reach master and writes [FaceStudio-Camera.blend](../FaceStudio-Camera.blend) with two grip sockets and an animated viewpoint control.

The supplied masters are ready to use. To rebuild the performances, run the following commands from the project folder.

```sh
python3 run.py reach MyReach
python3 run.py camera MyCamera
```

[The take builder](../tools/perform.py) uses Blender's NumPy to synthesize each 120 BPM score in a temporary directory. It packs the stereo audio into the new scene and saves the directions as both a JSON file and a Blender text block. The examples and neutral masters stay intact.

| Take | Body and wrist keys | Face keys | Music |
| --- | --- | --- | --- |
| [Screen Reach](screen-reach.md) | [screen_reach.py](../tools/screen_reach.py) | [reach_face.py](../tools/reach_face.py) | [12 seconds](../tools/reach_music.py) |
| [Camera Grab](camera-grab.md) | [camera_grab.py](../tools/camera_grab.py) | [grab_face.py](../tools/grab_face.py) | [10 seconds](../tools/camera_grab_music.py) |

[CameraEdge.blend](../examples/CameraEdge.blend) is a separate staging experiment based on [CameraGrab.blend](../examples/CameraGrab.blend). [The study script](../tools/camera_edge.py) changes the two grip sockets and the finger curls. It measures the projected tips while the wrists are locked. The thumbs should fall inside the outer fifth of the picture and the other fingertips should be outside the frame.

To reproduce the study in a separate project copy, move the supplied `examples/CameraEdge.blend` aside first. Keep `examples/CameraGrab.blend` in place. The builder refuses to overwrite an existing result.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/camera_edge.py
```

## Rebuild the light scene

For another [Catch the Light](catch-light.md) performance, use the supplied [light master](../FaceStudio-Light.blend). Run the following command from the project folder. Append `--preview` to render the movie.

```sh
python3 run.py light MyLight
```

The [builder](../tools/perform.py) creates `output/MyLight.blend` and `output/MyLight.json` after checking the hand motion. It packs the [original score](../tools/light_music.py) into the take. At 48 kHz, five bars at 120 BPM give 480,000 stereo sample frames. The [face keys](../tools/light_face.py), [wrist and elbow keys](../tools/light_wrist.py) and [body, flight and lighting cues](../tools/catch_light.py) produce the [shot record](../shots/catch-light.json).

To change the rig itself, start in a separate project copy with [FaceStudio-Camera.blend](../FaceStudio-Camera.blend) in place. Move the supplied `FaceStudio-Light.blend` aside in that copy. The [light builder](../tools/light_rig.py) refuses to overwrite it. Run the command below, then build a fresh named take.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/light_rig.py
```

## Rebuild the suspense scene

For [Don’t Turn Around](dont-turn-around.md), use the bundled [Suspense master](../FaceStudio-Suspense.blend). Run the following command from the project folder. Append `--preview` for a movie with audio.

```sh
python3 run.py suspense MySuspense
```

The [builder](../tools/perform.py) combines [face, gaze and lamp keys](../tools/dread_face.py) with the [rig](../tools/dread_rig.py). The [performance scan](../tools/dread_check.py) runs before saving `output/MySuspense.blend` and `output/MySuspense.json`. The [original score](../tools/dread_music.py) includes two synthesized knocks and ends with two seconds of silence. The [example](../examples/DontTurnAround.blend) packs the stereo score and a copy of the [shot data](../shots/dont-turn-around.json).

To rebuild the master, use a separate project copy. Keep [FaceStudio-Light.blend](../FaceStudio-Light.blend) in place and move `FaceStudio-Suspense.blend` aside. The rig builder refuses to overwrite it. Run the command below before building a new named take.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/dread_rig.py
```

## Rebuild the cave scene

To make another [Glow Cave](glow-cave.md) take from the [Cave master](../FaceStudio-Cave.blend), run the following command in the project folder. Append `--preview` to render a movie with music.

```sh
python3 run.py cave MyCave
```

The [builder](../tools/perform.py) uses the [performance keys](../tools/cave.py), [arm poses](../tools/cave_arm.py) and [wing and flight controls](../tools/cave_wings.py). It checks both hands and the six foot contacts before writing `output/MyCave.blend` and `output/MyCave.json`. The [shot record](../shots/glow-cave.json) includes the face, arm targets, flight and control keys. Each flight row contains the frame, three position coordinates and the bank angle in degrees.

The [original score](../tools/cave_music.py) synthesizes the wing sounds, musical parts and cave reflections. The example packs all 480,000 stereo sample frames. The [crystal set](../tools/cave_set.py) uses a fixed random seed and stores each face’s lighting delay in the alpha channel of the **Veins** color attribute.

To rebuild the clean master, work in a separate project copy. Keep [FaceStudio-Light.blend](../FaceStudio-Light.blend) in place and move `FaceStudio-Cave.blend` aside. The builder refuses to overwrite it. Run the command below, then create a new named take.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/cave.py
```

## Run the checks

```sh
python3 -B tools/test_prompt.py
blender -b FaceStudio-Hands.blend --python-exit-code 1 -P tools/panel.py -P tools/test_hands.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_elastic.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_dance.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_trio.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_reach.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_camera_grab.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_light.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_dread.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_cave.py
blender -b examples/SecondLook.blend --python-exit-code 1 -P tools/verify.py
```

The hands check tests both sides, all ten curl offsets, the default prompt and a face-only reset. The elastic test compares the two example files. The wink checks in `verify.py` are specific to SecondLook. The optional `test_panel.py` is for the face-only master produced by the first builder.

The [dance check](../tools/test_dance.py) opens the bundled example and the freshly built master. It checks the packed music, 16 timing markers, light cues and pose values. It also creates two temporary panel takes to check that controls reset.

The [reach check](../tools/test_reach.py) evaluates both arms over all 288 frames, including the fingertip gap and six-frame blackout. The [camera check](../tools/test_camera_grab.py) checks both wrists against their targets, measures fingertip drift during the hold and tests the tap at frame 205. The visual impression of contact still needs a camera-view check.

The [light test](../tools/test_light.py) checks the master and the bundled performance, including the packed beat and the [hand check](../tools/hand_check.py). At the end it deliberately flips the right palm at frame **73**, keeping frames **72** and **74** intact. Look for `Expected rejection` followed by `PASS 06`. The test discards the flipped pose without saving it.

For a saved edit of your own, use the [single-file check](catch-light.md#check-the-hand). Watch the finished movie separately to catch a thumb or wrist that looks wrong in the final view.

The [suspense test](../tools/test_dread.py) checks both files, the score, the 240-frame performance and its [sidebar](../tools/dread_panel.py). It tries the lamp edit at **171**, then reopens the sample and delays the eyes to **55**. Look for an expected rejection at **49** followed by `PASS 07`. The test saves neither edit.

The [cave test](../tools/test_cave.py) checks the master, the animated example, the [sidebar](../tools/cave_panel.py), the score, both hands and 582 foot measurements. It raises a single foot, restores it and switches off the perch at **145**. Look for two expected rejections and `PASS 08`. The changes stay in memory. For your own saved file, run the [contact check](glow-cave.md#check-contact).

## Asset notices

[USC ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit) provides the generic face, internal mouth, eyes and 53 expressions. Copyright © 2020 USC Institute for Creative Technologies. The [MIT notice](../ICT-LICENSE.txt) is also embedded in the Blender files.

The three data files in [source/MakeHuman](../source/MakeHuman) retain the original notices. The CC0 [base mesh](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj), [skeleton](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default.mhskel) and [weights](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default_weights.mhw) credit Data Collection AB, Joel Palmius and Jonas Hauquier. See the [CC0 dedication](https://creativecommons.org/publicdomain/zero/1.0/). The cheek master adapts the hand geometry. The reach, camera, light, suspense and cave masters adapt the torso, both arms, palms and fingers. FaceStudio supplies the poses, camera and animation.

Keep portraits, generated footage, credentials and working copies outside contributions. Report problems with the Blender version, the shot name and the first affected frame.
