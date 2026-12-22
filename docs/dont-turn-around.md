# Lesson 07 · Don’t Turn Around

A knock comes from the window. **The eyes move at frame 49. The head waits until frame 55.** For a quarter of a second, the audience knows where the performer is looking while the smile still holds.

[Download the project ZIP](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip), extract it and open [DontTurnAround.blend](../examples/DontTurnAround.blend) in Blender 4.5 LTS. Choose **File → Save As** to make a working copy. Start with the volume low. The score rises to a synthesized shriek at seven seconds and cuts to silence at eight.

## Watch the eyes lead

Press **Space** to play the ten-second take. Pause, go to frame **48** and step forward with the right arrow. Use **F12** to see the amber irises and pupils under the studio lights. **F11** switches back to the scene.

![The eyes start moving at 49. The head stays still through 54 and starts turning at 55.](dont-turn-around.svg)

| Frame | What to compare |
| ---: | --- |
| 48 | The performer looks into the lens. Pick a point on the nose as a reference. |
| 49 | A wooden knock sounds on the right. The eyes begin moving up and to screen right. |
| 54 | The eyes have reached the window. Compare the nose with frame 48. |
| 55 | The head starts to turn. Watch the eyes ease back in their sockets as the head catches up. |
| 121 | A second knock interrupts the held breath. The pupils widen and the lower lip trembles. |
| 169–176 | The body pulls back. The lamp dims and the jaw opens. |
| 193 | The score stops on a blink. The eyes return to the lens. |
| 229–240 | The performer holds an uneven smile for half a second. |

At 24 fps, **55 − 49 = 6 frames**, or **0.25 seconds**. That is half a beat at 120 BPM. To see how the turn works, select **FaceRig** and enter **Pose Mode**. The **Gaze** bone aims the eyes relative to the head. On **Face**, the **lensFollow** property blends that aim toward the camera. As the head turns, the gaze shifts back toward the center so the eyes keep tracking the same spot.

## Try one key at frame 171

How much of the recoil comes from the light falling away? Keep every facial key in place and change only the lamp.

1. Go to **171** and press **F12**. Look at the lampshade on screen left and the warm light on the cheek. Press **F11** to return.
2. In **Object Mode**, select **Suspense** in the Outliner. Open **Object Properties → Custom Properties**.
3. Change **flicker** from **0.98** to **0**. Hover over the value and press **I** to replace the key at **171**.
4. Render **171** again. The shade glows and the cheek brightens while the pose stays the same. Step to **176** to see the next lamp key take over. Reopen the original example to restore the dip.

For the sidebar version, run `python3 run.py suspense` from the extracted folder. Press **N** in the 3D View, open **Suspense** and choose **171 Lamp**. **Lamp dip** controls the same **flicker** property. Hover over the slider and press **I** after editing. See [setup](running.md) for Windows commands.

## Direct the performance

The [clean master](../FaceStudio-Suspense.blend) has nine controls on **Suspense**. Each ranges from 0 to 1.

| Sidebar control | Property | Effect |
| --- | --- | --- |
| Pupil size | `pupils` | Expands the pupil inside each iris. Render to see it. |
| Eye jitter | `saccade` | Adds small coordinated movements around the gaze target. |
| Lip tremble | `tremor` | Moves the lower lip and jaw together. |
| Inhale | `breath` | Raises the chest and shoulders. |
| Hold breath | `hold` | Suppresses the resting breathing cycle while you control the inhale. |
| Neck tension | `tension` | Lifts the shoulders and pulls the chin back. |
| Recoil | `startle` | Draws the upper body away from the camera. |
| Lamp dip | `flicker` | Dims the shade and the warm light on the face together. |
| Cold fill | `unease` | Strengthens the blue window light and cool rim. |

## Check the timing

Key your changes, then click **Check performance** in the sidebar. The [scan](../tools/dread_check.py) checks all 240 frames and returns to your frame. It looks for the early glance, head response, eye alignment, blinks, lip opening and final smile. It also checks both wrists and keeps the hands below the crop. A deliberately different performance may need new timing limits.

To scan a saved take from the project folder, substitute your file path below.

```sh
blender -b output/MySuspense.blend --python-exit-code 1 -P tools/dread_check.py
```

The [test](../tools/test_dread.py) delays the first glance until **55** in memory. The checker should report a late eye at **49**. Neither edit in the test is saved. When comparing a finished video with the Blender guide, check the eyes and nose again at **48**, **54** and **55**. A video model can change the timing even when the Blender scan passes.

Ben Crawshaw’s [horror portrait](https://www.youtube.com/shorts/lM6_BnxN1qc) inspired the expression study. The staging, direction and music are original. See the [asset credits](source.md#asset-notices) for the USC ICT face and MakeHuman body.

[Lesson 06 · Catch the Light](catch-light.md) · [Lesson 08 · Glow Cave](glow-cave.md) · [Rebuild the scene](source.md#rebuild-the-suspense-scene) · [Setup](running.md)
