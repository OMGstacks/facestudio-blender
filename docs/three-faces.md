# Lesson 03 · Three faces, one beat

**Pause at frame 148.** The face on the left is already laughing. The other two are looking at it. A quarter of a second later the center face is laughing too. That short wait gives the audience time to see who started it.

[Download the project ZIP](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip), extract it and open [ThreeFaces.blend](../examples/ThreeFaces.blend) in Blender 4.5 LTS. Choose **File → Save As** to make your own copy. The three rigs, lights and stereo beat are inside the file. No Python setup is needed to play or edit it.

## Watch two different delays

Start in scene **00   Three Faces, One Beat**. Press **Space** over the Sequencer to play, or scrub to a frame and press **F12** for the fully lit shot. If live playback skips frames, compare stills at **148**, **154** and **160**. Watch the eyes of the two faces waiting to join in.

![Left, center and right tilt on frames 97, 109 and 121. They start laughing on 145, 151 and 157, twice as fast.](three-faces.svg)

The music stays at 120 BPM. Each beat lasts 60 ÷ 120 = 0.5 seconds. At 24 fps that's **12 frames**. The head tilts cross the screen on whole beats. The laugh crosses on half beats, **6 frames** apart.

| Action | Left | Center | Right | What to watch |
| --- | ---: | ---: | ---: | --- |
| Raised brow | 5 | 13 | 25 | A short preparation leaves frame 1 neutral. |
| Solo gesture | 49 | 61 | 73 | A wink, a kiss, then a tongue poke. The neighbors look toward the soloist. |
| Head tilt | 97 | 109 | 121 | The same tilt travels from left to right over one second. |
| First open laugh | 145 | 151 | 157 | The same distance takes half a second. |
| Deadpan | 181 | 181 | 181 | All three reset at once and hold through 192. |

Frame numbers start at 1. To locate a key in the video, subtract 1 and divide by 24. Frame 145 is 6.00 seconds, frame 151 is 6.25 and frame 157 is 6.50.

## Change who the center face watches

1. Switch to the **Animation** workspace and choose scene **02   Center** from the scene selector. Go to **frame 148**. Select the armature named **FaceRig** with its numeric suffix, enter **Pose Mode** and select the **Gaze** control between the eyes.
2. In the 3D View press **N** and open **Item → Transform**. The Gaze bone's **Location X** is about **−0.243**. Change it to **0.24**, hover over the location field and press **I** to replace that key.
3. Return to **Layout** and scene **00**. Render frame **148** again. The middle face now glances to the right while its head still points toward the first laugh. Play frames 145–157. Does it look like the center face is checking whether the other one saw it too?

Undo the edit or reopen the original example before the next comparison.

## Make them laugh together

With Python 3 installed, open a terminal in the extracted project folder and run the following command. On Windows substitute `py -3` for `python3`.

```sh
python3 run.py trio Together --together
```

Open `output/Together.blend` and render **frame 148**. This time all three mouths are open. The music, lighting and first three bars stay in place. The last bar gives all three performers the same laugh timing, including the little bounces that follow. Compare the two versions with the sound off. Which one feels like a shared joke?

To rebuild the original version, use `python3 run.py trio MyTrio`. Each run needs a fresh name. Both versions use [the choreography](../tools/trio_moves.py), [the three-scene builder](../tools/trio.py) and [an original synth score](../tools/three_beat.py). The exported [left](../shots/trio-left.json), [center](../shots/trio-center.json) and [right](../shots/trio-right.json) shot files let you study or animate one face at a time with [the take command](running.md). The trio builder reads the choreography directly.

## How the split screen works

Each portrait has its own 640 × 1080 camera, armature, action and lights. Scene 00 combines three live scene strips at horizontal offsets of −640, 0 and +640 pixels on a 1920 × 1080 canvas. One packed sound strip starts at frame 1. Edit expressions inside each portrait scene and keep the three strips aligned so the reaction timing stays attached to the beat.

For a video export select scene 00, set **Output Properties → File Format** to **FFmpeg Video**, choose **MPEG-4**, **H.264** and **AAC**, then choose **Render → Render Animation**. By default the scene renders a sequence of PNGs.

[Lesson 02 · Make a face dance](face-dance.md) · [Lesson 04 · Screen reach](screen-reach.md) · [Project setup](running.md) · [Credits and checks](source.md)
