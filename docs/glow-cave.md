# Lesson 08 · Glow Cave

**How do you give a butterfly weight?** Watch the fingertip after the landing. It drops for four frames, springs back a little too far, then settles. The wings keep moving while all six feet ride the hand.

[Download the project ZIP](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip), extract it and open [GlowCave.blend](../examples/GlowCave.blend) in Blender 4.5 LTS. Choose **File → Save As** before experimenting. Press **Space** to play the ten-second take with its original stereo score. Use **F12** to see the blue wings, light on the face and glowing quartz.

## Watch the finger

Pause at **96** and step forward with the right arrow. Follow the tip of the performer’s right index finger on screen left. Keep an eye on the thumb as the hand lifts. Its separation from the index helps you read the landing.

![Height of the fingertip at four keyed poses. The finger dips after frame 97, rebounds at 108 and settles at 114.](glow-cave.svg)

| Frame | What to inspect |
| ---: | --- |
| 49 | A blue glimmer enters from the left. The eyes turn toward it. |
| 96 → 97 | The butterfly lands. The index takes over from the flight path. |
| 101 | The finger reaches its lowest point, four frames after contact. |
| 108 → 114 | The finger rises slightly above its landing height and settles again. |
| 145 | The performer lifts the butterfly to cheek height. The wings still open and close. |
| 193 → 194 | The final supported frame gives way to free flight. Light starts to travel through the crystals. |
| 229 | The final chord lands. The performer holds the smile and follows the exit. |

At **24 fps** and **120 BPM**, a beat lasts 12 frames. The finger gives way in a third of a beat. The wings complete one cycle every six frames in flight and every 24 frames on the hand. Try counting the four slow cycles from **97** to **193**.

## Release the perch at frame 145

Keep the arm moving and switch off the part that carries the butterfly. You can see the difference in two renders.

1. Render **145** with **F12**. Notice where the feet touch the skin. Press **F11** to return to the scene.
2. In **Object Mode**, select **Glow Cave** in the Outliner. Open **Object Properties → Custom Properties**.
3. Set **perch** from **1** to **0**. Hover over the value and press **I** to insert a key.
4. Render **145** again. The hand stays high. The butterfly drops to the position of the free flight path.

A single new key also affects the frames on either side. To isolate one bad frame, first key **perch** at **1** on **144** and **146**, then set it to **0** on **145**. Reopen the original to restore contact.

For the sidebar version, run `python3 run.py cave` from the extracted project folder. Press **N** in the 3D View and choose **Glow Cave → 145 Lift**. **Perch** is the same control. The launcher opens a fresh working copy. See [setup](running.md) for Windows commands.

## How the landing works

**Light path** carries the butterfly and a small blue light. It has location keys for free flight. The **Perch on right index** constraint copies the position of the end of **Grip.Index.3.R**, the last joint of the right index finger. The **perch** slider sets the influence of that constraint. The free path meets the fingertip at both ends of the hold, so there is no jump when the control switches.

A bone ends inside the finger. To place the feet on the surface, the builder casts a short ray down through each leg tip at **97** and sets the endpoint where the ray hits the posed skin. The hand and butterfly then travel together. A later check measures any gap on every supported frame.

| Sidebar | Object and property | What changes |
| --- | --- | --- |
| Perch | Glow Cave · `perch` | Blend from free flight to the index tip. |
| Wing fold | Glow Cave · `fold` | Rotate both wing hinges while the feet stay still. |
| Butterfly glow | Glow Cave · `shine` | Brighten the wing markings and the light on the hand. |
| Crystal ripple | Glow Cave · `ripple` | Advance a wave of light through the crystal veins. |
| Portrait light | Glow Cave · `lift` | Brighten the face and shoulders. |
| Breath | Glow Cave · `breath` | Raise the chest. |
| Eyes follow | Light Console · `eyeTrack` | Blend the eye direction toward the butterfly. |
| Truck and Dolly | Camera Grip · `truck`, `dolly` | Slide the camera sideways or push toward the face. |

## Check contact

Key your edits before clicking **Check contact** in the sidebar. The [arm check](../tools/cave_arm.py) inspects both wrists on all **240 frames**, looks for a reversed hand or thumb and checks the landing pose. The [contact check](../tools/cave_check.py) follows the index and measures all six feet from **97 through 193**, inclusive. That gives **582 foot measurements** over 97 pictures. The scan returns to your starting frame.

Try the check after the exercise. It should flag the early release. If the warning comes before 145, inspect the curve leading into your new key. The scan expects this particular landing and timing. A different flight or grip may call for other limits.

To check a saved take from the project folder, replace the example path with yours.

```sh
blender -b output/MyCave.blend --python-exit-code 1 -P tools/cave_check.py
```

Review the final pictures separately. Pause at **97**, **101**, **145** and **193**. Trace the wrist to the thumb, look for a gap under the feet and check where both eyes point. A video model may redraw the fingers or change the timing.

The title of Ben Crawshaw’s [Glow Cave Short](https://www.youtube.com/shorts/iNh0Jg1HRKk) suggested the setting. The encounter, butterfly, cave geometry, lighting and music were made for this lesson. See the [asset credits](source.md#asset-notices) for the USC ICT face and MakeHuman body.

[Lesson 07 · Don’t Turn Around](dont-turn-around.md) · [Clean master](../FaceStudio-Cave.blend) · [Rebuild the scene](source.md#rebuild-the-cave-scene) · [Setup](running.md)
