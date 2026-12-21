# FaceStudio

Make a face blink, glance sideways, pull its cheeks past its ears and spring back. FaceStudio is a **Blender 4.5 LTS** rig with two articulated hands, editable keyframes and a small local prompt panel. You can play the sample scenes without installing any add-ons or signing up for a service.

[**Download the project ZIP**](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip) · [Setup on Mac, Windows and Linux](docs/running.md) · [First lesson](docs/cheek-pull.md)

![Timing diagram for the five-second demo. Pinch at frame 25, pull twice, then release before pressing inward.](docs/timing.svg)

## See it work in a minute

1. Extract the ZIP. Open [examples/CheekExtreme.blend](examples/CheekExtreme.blend) in Blender. Put the pointer over the 3D View and press **Space**.
2. Scrub between frames **35**, **41** and **46**. The grip stays closed as the cheeks relax slightly, then stretch a second time.
3. Pause at **85**. Press **F12** to see the hands press the cheeks upward under the studio lights. Choose **File → Save As** before making edits.

| Start with | Learn to control | Inspect these frames |
| --- | --- | --- |
| [SecondLook](examples/SecondLook.blend) | Eye direction, head turns and a wink | 7 and 19 |
| [CheekTest](examples/CheekTest.blend) | Contact between a fingertip and the cheek | 20, 25 and 37 |
| [CheekExtreme](examples/CheekExtreme.blend) | A double tug, quick release and strong squeeze | 35, 41, 46, 54 and 85 |

## Direct a take

With Python 3 installed, open a terminal in the extracted folder. Run `python3 run.py` on macOS or Linux, or `py -3 run.py` on Windows. This opens a fresh working copy of [the neutral rig](FaceStudio-Hands.blend). In the 3D View press **N**, choose **FaceStudio**, type the following and click **Create take**.

> Pull both cheeks outward, squish my face, release, smile

Press **Space** to play. Save to keep your edits. Opening a scene directly gives you playback and manual controls. The launcher loads the prompt panel for that session.

The panel understands a [small set of phrases](docs/running.md). For precise timing, edit one of the [shot files](shots). These commands make new takes in `output/`.

```sh
python3 run.py take Wink --prompt "Blink, smirk, wink left on beat 4" --bpm 100
python3 run.py take DoubleTug --shot shots/cheek-extreme.json --preview
```

## What drives the movement?

The 53 expression channels come from the USC ICT Face Model Light. Each hand has 15 finger joints, a wrist and nine controls. Eight additional shapes gather the skin, pull it outward and compress it as the hands move. The authored poses keep contact in the examples. There is no collision solver, so check a side view when changing the grip.

The [cheek lesson](docs/cheek-pull.md) explains the sliders, contact order and optional motion transfer. The animation runs locally. No image, voice, API key or AI service is required. You can use your own character references for an optional video experiment.

## Source and credits

FaceStudio code and original tutorial text are available under the [MIT license](LICENSE). The original underlying assets retain their own terms.

- The generic head and expression targets come from [USC ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit/tree/da5f95a607f5e6b37755b38d3385d7f2853732e5). See the [USC MIT license](ICT-LICENSE.txt) and [contributor credits](source/ICT-CREDITS.md).
- The hands use [MakeHuman](https://github.com/makehumancommunity/makehuman) mesh, skeleton and weighting data released under CC0. See [sources and rebuild steps](docs/source.md).

The facial performance experiments of [Ben Crawshaw](https://www.instagram.com/bencrawshaw3d/) inspired this exercise. FaceStudio is an independent implementation with its own rig controls and choreography.
