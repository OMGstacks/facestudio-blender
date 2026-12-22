# Lesson 06 · Can an open hand hold light?

**At frame 145 the fingers open. The light stays in the palm for three more beats.** How can you let the hand relax without dropping the ball?

[Download the ZIP](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip), extract it and open [CatchLight.blend](../examples/CatchLight.blend) in Blender 4.5 LTS. Choose **File → Save As** to make a working copy. Press **Space** to hear the ten-second score. The render has a brief bright flash at eight seconds.

## Open the hand early

1. Go to frame **121**. Press **F12** to render the red squeeze. Watch where the thumb touches the light. Press **F11** to return to the scene.
2. In **Object Mode**, select **Light Console** in the Outliner. Open **Object Properties → Custom Properties**. Leave **catch** at **1** and change **pressure** from **1** to **0**. Hover over **pressure** and press **I** to replace that key.
3. Render **121** again. The fingers open and the ball expands slightly. Its center still follows the palm. The studio still turns red on the beat.
4. Step forward to **125**. The fingers close again because the next pressure key is **0.96**. Reopen the original example to restore the squeeze.

For a shorter route, run `python3 run.py light` in the extracted project folder. Press **N** in the 3D View, choose **Catch Light** and click **121 Red**. The **Palm lock** and **Finger pressure** sliders control **catch** and **pressure**. See [launcher setup](running.md) for Windows and other systems.

![The original palm lock stays on from 49 through 181. Finger pressure peaks at 97 and 121, then returns to zero at 145.](catch-light.svg)

## Follow the light

In the Outliner, find **Light path**. It carries the visible sphere and a point light that illuminates the hand and face. In free flight, keyframes move the path. At frame **49**, a **Copy Location** constraint takes over. Its target, **Light socket.R**, is an empty attached to the right palm. As the wrist dips to absorb the catch, the light moves with it.

On **Light Console**, **pressure** curls each finger by a different amount. The **spectrum** slider changes the light from blue (**0**) to pink (**1**) to red (**2**). Raise **wash** to spread the color across the studio. Independent keys let the fingers start closing before the color changes. Use **eyeTrack** and **headTrack** to let the eyes notice the light before the head turns. In Solid view you can study the poses. Use **F12** to see the light spill and glow.

| Blender frame | Seconds | What to watch |
| ---: | ---: | --- |
| 48 → 49 | 2.00 at 49 | The gap closes. The blue light lands in the performer's right palm on screen left. |
| 97 | 4.00 | The fingers close and the room turns pink. |
| 121 | 5.00 | After easing open, the fingers squeeze a second time. The room turns red. |
| 145 | 6.00 | Pressure reaches zero. The palm still carries the ball. |
| 181 → 182 | 7.50 at 181 | The performer blows. The light leaves the hand after the last supported frame. |
| 193 | 8.00 | The light fills the lens. |
| 217 | 9.00 | The performer winks, then smiles into the lens. |

At 120 BPM and 24 fps, one beat lasts 12 frames. Count from **145** to **181**. Those 36 frames give the performer three beats to raise the open hand, breathe in and blow.

## Check the hand

The [hand check](../tools/hand_check.py) runs automatically when you build a named light take. After editing in the sidebar, **key your changes first**, then click **Check Hands**. It scans the animation and returns to the frame you were on. To check a saved edit from the project folder, substitute its path in this command. Use the path to Blender if `blender` is unavailable in your terminal.

```sh
blender -b output/MyLight.blend --python-exit-code 1 -P tools/hand_check.py
```

The check scans **both hands over all 240 frames**. It compares the thumb base and knuckle order with the palm bone, measures wrist bend and catches abrupt changes between frames. From frame 35 through 205 it flags a right thumb tip outside the safe area or a thumb that projects to less than 4% of the picture width. During the hold it also checks that the palm faces up, the thumb side faces the viewer and the light stays in place relative to the hand. These are staging checks for this shot. A different grip or hold interval needs its own settings.

If the check flags a frame, start a few frames earlier and use the left and right arrow keys to step through the turn.

1. **Trace the arm.** Start at the performer's right shoulder, follow the elbow to the wrist and locate the base of the thumb. Keep following the same hand as the fingers overlap. A thumb can cross the picture during a turn. Watch for a sudden swap of sides without a corresponding forearm rotation.
2. **Look from the side.** Orbit the view until the edge of the palm is clear. Check that the light sits over the palm, the fingers curl toward it and the wrist flows into the forearm. Inspect the rise and the lowering motion too. A wrist can look right at both ends of a turn and fold back in between.
3. **Fix the first bad pose.** Select **FaceRig** and enter **Pose Mode**. Adjust **Bend.R** to guide the elbow and rotate **Reach.R** to turn the wrist. If you move the palm at **49** or **181**, match the free path to the new socket position there so the light switches smoothly. Key the changes, rerun the check and watch the motion at playback speed.

**Check the finished pictures separately.** The script reads the Blender rig. A camera angle can hide a finger and a video model can redraw the thumb. Compare the guide and the final clip side by side at the same instant. Pause just before the catch, on each squeeze, during the open hold and after the flash. If the rig is sound but the picture looks wrong, show the thumb more clearly or change the viewing angle before the next render.

Start a new pose from [FaceStudio-Light.blend](../FaceStudio-Light.blend). Set **glow** to **1** to reveal the light in that neutral scene. The [rebuild guide](source.md#rebuild-the-light-scene) links the motion, lighting and original music scripts. Ben Crawshaw’s [lighting study](https://www.youtube.com/shorts/vvj4w7U_txk) inspired this exercise. FaceStudio uses the [USC ICT face and MakeHuman body](source.md#asset-notices).

[Lesson 05 · Camera grab](camera-grab.md) · [Lesson 07 · Don’t Turn Around](dont-turn-around.md) · [Setup](running.md) · [Credits and checks](source.md)
