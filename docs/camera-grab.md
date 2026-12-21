# Lesson 05 · Why does the grip look like air?

**Pause at frame 121.** The whole room tilts, the performer leans in and both hands hold their places at the sides of the picture. Now look at the fingers. They curl inward around an invisible edge. What tells you the hands are holding the camera?

Use this first take to separate two questions. **Do the wrists follow the camera?** And **can you see where the fingers press against it?**

[Download the ZIP](https://github.com/OMGstacks/facestudio-blender/archive/refs/heads/main.zip), extract it and open [CameraGrab.blend](../examples/CameraGrab.blend) in Blender 4.5 LTS. Choose **File → Save As** to make a working copy. Press **Space** to play the 10-second take with its packed score.

## Level the camera at frame 121

1. Go to **121**, exactly five seconds in. Press **F12**. Find the cyan light on the left wall and the fingertips nearest it. Press **F11** to return to the scene.
2. Switch to **Object Mode**. In the Outliner select **Camera Grip**, the empty that carries the camera controls. Under **Object Properties → Custom Properties** change **roll** from **−18.5** to **0**. Hover over the field and press **I** to replace the key.
3. Render the same frame. The lights and performer turn together. The fingers stay in the same part of the picture. The slight tilt of the head belongs to the face animation.
4. Undo the edit or reopen the example. The adjacent roll keys are still there, so leaving a single zero in the middle of the tilt makes the view snap back.

For a shorter route, run `python3 run.py camera` in the extracted folder. Press **N** in the 3D View, open **Camera Grab**, click **121 Roll** and use **Roll °**. The two **Grip strength** sliders let you release either hand independently. See [launcher setup](running.md).

![Three views of frame 121. Leveling the camera turns the room but keeps the fingers in place. The edge study restores the original angle and hides the curled fingers.](camera-grab.svg)

## Trace the grip

Expand **Camera Grip → Optical axis** in the Outliner. The camera and two targets named **Grip socket.R** and **Grip socket.L** all move with this parent. Each socket is an empty, a reference point with no physical surface.

Select **FaceRig**, switch to **Pose Mode** and inspect **Reach.R → Bone Properties → Custom Properties → cameraGrip**. At **1**, a Copy Transforms constraint places the wrist on the moving socket. At **0**, the wrist follows its own animation. The elbow and shoulder bend to reach it. Separate finger controls set the curl.

At frame **121**, temporarily set **cameraGrip** on **Reach.R** to **0**. Keep the left grip at **1**. Only the hand on the **left of the picture** should leave its target. Undo the change. At **205** the animation uses this same release to let the right index finger tap the lens while the left hand stays attached.

## Give the fingers something to hold

Open [CameraEdge.blend](../examples/CameraEdge.blend) and render **121**. Compare it with the same frame of [CameraGrab.blend](../examples/CameraGrab.blend). The original passes the wrist test, yet the curled fingers suggest a grip on a narrow, unseen object. In the [second Blender study](../tools/camera_edge.py), most of each hand falls outside the picture. A little of each thumb pad reaches in from the edge. The lens, face and sound cues are the same. Look at the silhouette first, then play the tilt. This change stages contact for the camera. There is no physical collision simulation.

To explore another grip, work on a copy of **CameraGrab.blend**.

1. At **121**, keep both grip values at **1**. In **Object Mode** select a grip socket and experiment with its position. Use the camera view to judge the crop. Watch the knuckles as well as the tips.
2. Rotate the socket so the fingers wrap around the **outside** of the frame. Aim to leave a sliver of thumb pad just inside the picture. Keep the center clear for the face. In **Pose Mode**, adjust the individual **bend** and **fan** properties on the corresponding wrist. The edge study uses **0.035** for **bendThumb** and **0.285** for the bends of the other four fingers during the hold.
3. Check a side view. Imagine the side wall of a camera body between the thumb and the other fingers. If all the fingertips hang in front of that plane, change the wrist angle before curling the fingers farther.
4. Scrub through **85**, **91**, **121** and **181**. Does the hand arrive at the edge before the view moves? Does the edge stay covered during the tilt? Check the entrance and release whenever you move a socket, since that change affects the whole grip.

| Frame | Camera and hand cue |
| ---: | --- |
| 85, 91 | The right and left wrists lock six frames apart. |
| 121 | Both hands follow the camera through an 18.5° clockwise tilt in the picture. |
| 151, 163 | Two shakes land one beat apart. |
| 181–191 | The camera levels out and the right wrist becomes free. |
| 205 | The right index finger taps the center on the glass sound at 8.5 seconds. |
| 217, 222 | The performer winks, then the right wrist locks again. |
| 223–240 | The camera moves back, the hands open and the smile stays visible. |

The focal length stays at **34.4 mm**. Use **dolly** to move the camera closer or farther away. The [camera rig and animation](../tools/camera_grab.py), [face keys](../tools/grab_face.py), [score](../tools/camera_grab_music.py) and [shot record](../shots/camera-grab.json) are included. Start a fresh pose in [FaceStudio-Camera.blend](../FaceStudio-Camera.blend).

[Lesson 04 · Screen reach](screen-reach.md) · [Setup](running.md) · [Credits and checks](source.md)
