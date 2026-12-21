# Source data and reproducible builds

The ready-to-play files do not need the original OBJ collection. To rebuild the neutral master, work in a **separate copy** because the builders replace the master files in that copy.

1. Install Blender 4.5 LTS and Git. Run the following commands from the project root. Replace `blender` with the Blender executable path if needed.
2. The first builder checks the expression list and constructs the face, controls, eyes, camera and lighting. The second adapts the hand geometry and adds wrist and cheek drivers. The third reads that hands master and writes `FaceStudio-Dance.blend` with the extra facial and shoulder controls.
3. The supplied examples preserve their original direction. Running the first cheek shot again uses a slightly refined wrist path as the hands turn inward.

```sh
git clone https://github.com/USC-ICT/ICT-FaceKit.git source/ICT-FaceKit
git -C source/ICT-FaceKit checkout da5f95a607f5e6b37755b38d3385d7f2853732e5
blender -b --factory-startup --python-exit-code 1 -P tools/build.py
blender -b --factory-startup --python-exit-code 1 -P tools/hands.py
blender -b --factory-startup --python-exit-code 1 -P tools/dance_rig.py
```

## Rebuild the music

[FaceDance.blend](../examples/FaceDance.blend) has a packed sound strip. To create another musical performance, run the command below. The [take builder](../tools/take.py) uses Blender's bundled NumPy to synthesize `audio/FaceDance-120.wav` if missing, packs it into the new take and adds the [stage light cues](../tools/dance_lights.py). The repository omits the separate WAV.

```sh
python3 run.py take FaceDanceNew --shot shots/face-dance.json --preview
```

After changing [the synth](../tools/beat120.py), run `python3 tools/beat120.py` to replace the local WAV. Then build a take with a fresh name. Earlier Blender files retain their packed audio. On Windows, use `py -3` in place of `python3`. The synth produces 384,000 stereo sample frames at 48 kHz and 16 bits. Its four bars use original synthesized sounds. The synthesizer code and tutorials share the [MIT license](../LICENSE).

## Rebuild the three-face scene

Run `python3 run.py trio MyTrio` from the extracted folder. [The builder](../tools/trio.py) starts from the public dance master three times and appends the scenes into one edit. It uses Blender’s NumPy to create the [four-bar instrumental](../tools/three_beat.py) in a temporary directory. The finished file packs the sound and includes each performance as a text block. Start from [the pose generator](../tools/trio_moves.py) to change the timing. The [trio test](../tools/test_trio.py) compares the default keys with the three JSON files and verifies the synchronized variation.

## Run the checks

```sh
python3 -B tools/test_prompt.py
blender -b FaceStudio-Hands.blend --python-exit-code 1 -P tools/panel.py -P tools/test_hands.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_elastic.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_dance.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_trio.py
blender -b examples/SecondLook.blend --python-exit-code 1 -P tools/verify.py
```

The hands check tests both sides, all ten curl offsets, the default prompt and a face-only reset. The elastic test compares the two example files. The wink checks in `verify.py` are specific to SecondLook. The optional `test_panel.py` is for the face-only master produced by the first builder.

The [dance check](../tools/test_dance.py) opens the bundled example and the freshly built master. It checks the packed music, 16 timing markers, light cues and pose values. It also creates two temporary panel takes to check that controls reset.

## Asset notices

[USC ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit) provides the generic face, internal mouth, eyes and 53 expressions. Copyright © 2020 USC Institute for Creative Technologies. The [MIT notice](../ICT-LICENSE.txt) is also embedded in the Blender files.

The three data files in [source/MakeHuman](../source/MakeHuman) retain the original notices. The CC0 [base mesh](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj), [skeleton](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default.mhskel) and [weights](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default_weights.mhw) credit Data Collection AB, Joel Palmius and Jonas Hauquier. See the [CC0 dedication](https://creativecommons.org/publicdomain/zero/1.0/). FaceStudio extracts the hands, mirrors them and supplies its own joint poses, camera and animation.

Keep portraits, generated footage, credentials and working copies outside contributions. Report problems with the Blender version, the shot name and the first affected frame.
