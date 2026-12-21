# Lesson 04 · Reach through the screen

**Can you keep the fingertips together while the wrist moves?** At frame **169** the thumb and index finger meet on a musical accent. By **181** the whole hand has moved back toward the face, still pinching. The audience gets half a second to see the contact.

[Download the ZIP](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip), extract it and open [ScreenReach.blend](../examples/ScreenReach.blend) in Blender 4.5 LTS. Choose **File → Save As** to make a working copy. Press **Space** over the 3D View. The camera stays fixed for all 12 seconds. Watch how much larger the hand gets as it approaches the lens.

## Try one key

1. Pause at **169**. Press **F12** to see the little ring of space between the index finger and thumb. Press **F11** to return to the scene.
2. Select **FaceRig** in the Outliner, enter **Pose Mode** and select the orange wrist control **Reach.R**. The performer's right hand appears on the left of the picture. If the ring is hard to pick, expand the armature in the Outliner and look under **Pose**.
3. Open **Bone Properties → Custom Properties**. Change **pinch** from **1** to **0**. With the pointer over that field, press **I** to replace its key. Render the same frame again. The gap between the fingertips opens. The wrist, face and sound cue stay in place.
4. Scrub forward four frames to **173**. The fingers close again. Why? There is another key with **pinch** set to **1** there.

For a shorter route, run `python3 run.py reach` in the extracted project folder. In Blender press **N**, open **Reach**, click **169 Pinch** and select **Right**. The **Pinch** slider edits the same property. See [launcher setup](running.md) for Windows and other systems.

![The original pinch is 1 at frames 169, 173, 178 and 181. Setting only the first key to 0 moves full closure to frame 173.](screen-reach.svg)

At 120 BPM each beat lasts 0.5 seconds. At 24 fps that's **12 frames**. Frame 1 starts at time zero, so (169 − 1) ÷ 24 = **7.00 seconds**. The hand stays closed until **7.50 seconds**. With the edit, contact arrives four frames late. Listen for the pop while you compare both versions.

## Shape the whole hold

To relax the fingers for the entire hold, repeat the edit at **173**, **178** and **181**. Watch the result from **157** to **191**. The fingers still start to close on the approach because frame **166** has **pinch** set to **0.48**. Try lowering that key too. Reopen the original example to restore the performance.

| Frame | What to watch |
| ---: | --- |
| 73 | The index finger points at the viewer. |
| 133 | The open hand shows five fingers in front of the face. |
| 157 | The wrist turns to leave a visible gap between thumb and index finger. |
| 169–181 | The pinch stays closed as the hand draws back. |
| 185, 191 | The original pinch falls to 0.29 and then 0. |
| 253 | The performer winks and reaches again. |
| 283–288 | The palm covers the lens. Exposure drops for six black frames. |

## Build a reach of your own

Start from a copy of [FaceStudio-Reach.blend](../FaceStudio-Reach.blend). Pose the torso first. Move **Spine** and rotate **Chest** to lean in. Move **Lift.R** to bring the right shoulder forward. Select **Reach.R**, press **G** to position the wrist and **R** to rotate it. The arm bends to reach the wrist target using inverse kinematics. Move the **Bend.R** diamond to steer the elbow.

If the palm falls short, check the arm from the side. At full extension, move the shoulder closer or bring the target back. For a clean pinch, start with **point**, **spread** and the individual finger adjustments at zero. Raise **pinch** to 1. Check the contact from two angles before adding finger bends. The poses are authored by hand, so the fingers can pass through each other.

The [arm and wrist keys](../tools/screen_reach.py), [facial performance](../tools/reach_face.py) and [music](../tools/reach_music.py) build the [example](../examples/ScreenReach.blend). The [shot record](../shots/screen-reach.json) lists its face, wrist and body tracks.

[Lesson 03 · Three faces](three-faces.md) · [Lesson 05 · Camera grab](camera-grab.md) · [Setup](running.md) · [Credits and checks](source.md)
