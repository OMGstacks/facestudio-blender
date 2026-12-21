# Lesson 02 · Make a face dance at 120 BPM

**Can you make one cheek hit a beat late?** Open [FaceDance.blend](../examples/FaceDance.blend) in Blender 4.5 LTS, choose **File → Save As** and make a working copy. Press **Space** over the 3D View. Listen for the kick drum as the face winks, sucks in both cheeks and blows a raspberry. The music is packed into the scene.

## Hear the timing

At 120 beats per minute, a beat lasts half a second. At 24 frames per second, that gives you **12 frames per beat**. Blender starts this take on frame 1, so the fifth beat lands on frame 49. The Timeline markers give you the accents. Scrub a few frames before each marker to see the preparation.

| Beats | Marker frames | Movement |
| --- | --- | --- |
| 1–2 | 1, 13 | Lift one brow, then the other |
| 3–4 | 25, 37 | Nod twice and wink on the second nod |
| 5–6 | 49, 61 | Hollow the cheeks and look across |
| 7–8 | 73, 85 | Extend the tongue and flutter the tip |
| 9–10 | 97, 109 | Glance sideways and roll the eyes |
| 11–12 | 121, 133 | Pout and blow a kiss |
| 13–14 | 145, 157 | Lift the shoulders and open wide for a silent scream |
| 15–16 | 169, 181 | Snap the jaw shut and settle back to neutral |

## Delay the right cheek

1. In **Pose Mode**, select the gold forehead hexagon named **Face**. Open **Bone Properties → Custom Properties**. The character's right cheek appears on your left. At frame 49, both `cheekSuck_L` and `cheekSuck_R` have a weight of 1.
2. Go back to **frame 46**. Set `cheekSuck_R` to **0**. Hover over its value and press **I** to replace the existing key. Do the same at **frame 49**. These two keys keep the right cheek relaxed while the left pulls in.
3. Go to **frame 61**. Set `cheekSuck_R` to **1** and press **I** over that value again. Keep the existing keys at frames 65, 68 and 70 so the cheeks release together.
4. Play from frame 37 through 73. You should see one cheek on the first kick of the second bar and both cheeks by the next kick. The lips and lights keep their original timing.

![Cheek key values. The left cheek reaches full weight at 49, the edited right cheek at 61. Both return to zero at 70.](cheek-delay.svg)

Try changing the new weight at frame 61 to **0.5**. Key it again and replay the sequence. Which made a bigger difference, the timing or the depth of the hollow?

## Shape the other expressions

The [dance master](../FaceStudio-Dance.blend) adds nine sliders to the **Face** bone. You can also reach them in **Performance controls** when you [launch the prompt panel](running.md). The master starts without music or animated lights.

| Control | Range | How to use it |
| --- | --- | --- |
| `cheekSuck_L`, `cheekSuck_R` | 0 to 1 | Draw each cheek inward. Move the center lip control toward the camera to add a pucker. |
| `tongueOut` | 0 to 1 | Open the jaw first. Try frame 73, where `jawOpen` is 0.57 and reach is 1. A closed jaw suppresses extension. |
| `tongueCurl`, `tongueSide` | −1 to 1 | Positive curl lifts the tip. Positive side moves it toward the character's left. Watch the curl alternate every two frames from 73 to 89. |
| `eyeRoll`, `kiss` | 0 to 1 | Add upward rotation to the gaze or gather the lip corners around a pucker. Inspect frames 109 and 133. |
| `shoulder_L`, `shoulder_R` | −1 to 1 | Positive weights lift and roll the shoulders forward. Try a low anticipation pose at 142 before the jump at 145. |

## Change the lights

Press **F12** at frame 73 to see the gold and pink lights. In **Object Mode**, select **FaceRig** and open **Object Properties → Custom Properties**. Change `stageIntensity` from **1** to **0** and render the same frame. The colored edges and background washes fade out while the neutral portrait lights remain. Restore **1** for the original look.

For a different palette, edit the **Color** keyframes of the **Kicker** and **Edge** lights and the **Left color cues** and **Right color cues** nodes in the **Backdrop** material. To change the lights and backdrop together on a fresh build, edit the corresponding row in [dance_lights.py](../tools/dance_lights.py). Each row of `CUES` sets two colors followed by two intensity multipliers. The extra light keys outside frames 1–192 help the colors loop.

## Make your own eight seconds

Copy [face-dance.json](../shots/face-dance.json) to `shots/my-dance.json`. Keep `face_dance` enabled, 24 fps, 120 BPM and eight seconds. Each `t` is time in seconds from frame 1. For the exercise above, change `cheekSuck_R` in the `v` maps at 1.875 and 2.0 seconds to 0, then add it at 2.5 seconds with value 1. Marker labels are separate from pose keys.

```sh
python3 run.py take MyRemix --shot shots/my-dance.json --preview
```

On Windows use `py -3` instead of `python3`. The command creates an editable take and a video with music in `output/`. Omit `--preview` to skip the video render. See [how to rebuild the music](source.md#rebuild-the-music) or return to [Lesson 01](cheek-pull.md).

Next up · [Lesson 03 · Pass a laugh across three faces](three-faces.md)
