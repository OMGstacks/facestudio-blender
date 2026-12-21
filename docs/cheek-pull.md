# Lesson 01 · Make the grip believable

Open `examples/CheekTest.blend` and save a working copy. In Pose Mode, select the cyan wrist hexagon **Hand.L**. Open **Bone Properties → Custom Properties**. The suffix `_L` refers to the character’s own left side. The orange wrist controls the other side.

Start by scrubbing the existing example. To build your own version from scratch, open a working copy of the neutral master instead. Hover over each slider and press **I** to insert a key. At the first frame, key every slider you’ll use at zero. Repeat the setup on the right hand for a two-handed gesture.

| Frame | Raise | Pinch | Pull | Squish | What to check |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 0 | 0 | 0 | 0 | Hands start out of frame |
| 20 | 1 | 0 | 0 | 0 | Index finger above the cheek and thumb below |
| 25 | 1 | 1 | 0 | 0 | Pinch makes a fold before the cheek moves sideways |
| 37 | 1 | 1 | 1 | 0 | Both fingers follow the fold |
| 46 | 1 | 1 | 1 | 0 | A brief hold lets the viewer read the pose |
| 54 | 1 | 1 | 0 | 0 | Let the cheek return while the fingers stay closed |
| 60 | 1 | 0 | 0 | 0 | Release the grip |
| 76–86 | 1 | 0 | 0 | 1 | Key both ends of the hold. The palms press inward |
| 98 | 1 | 0 | 0 | 0 | Take pressure off the face |
| 106 | 0 | 0 | 0 | 0 | Drop both hands |

These are simplified practice keys. The corresponding property names on the left hand are `handRaise_L`, `handPinch_L`, `cheekPull_L` and `faceSquish_L`. Five curl offsets for the thumb, index, middle, ring and pinky run from −1 to 1. Small offsets are usually enough.

## Give the face something to do

Open the eyes wide during the stretch. At the squeeze, move the center lip control toward the camera with **G Y**, pull the eyelid controls down, and hold for a few frames. Let the hands leave before the smile. Look at the side of the face to find gaps and intersections, then return to camera view with **Numpad 0**.

## Change one thing and compare

In a copy of [the extreme shot](../shots/cheek-extreme.json), find the key at 1.666667 seconds (frame 41 at 24 fps). Set both `cheekPull` values there to 1. Generate the new take and compare the two versions. Did the second tug disappear? The dip in the curve makes the second tug readable.

The top-level setting `"cheek_style": "elastic"` increases cheek travel, changes the wrist paths and widens the camera on a fresh take. Omit it to use the standard poses. Each key's `t` is time in seconds from frame 1. Its `v` lists only channels you want to key. Repeat a value at the end of a hold.

## Optional video transfer

Render the five-second shot and use it as a motion reference with an image of a character you own or have permission to use. For Happy Wan Prime reference-to-video, use the portrait as Image 1 and the Blender clip as Video 1. Try this direction.

> Lock the camera on the character from Image 1. Use Video 1 for timing and both hands. Pinch each cheek, pull it past the ear, ease back and pull again without losing the grip. Release, press both cheeks inward and up, pucker, drop the hands and grin. Keep the character’s identity, hands and background consistent.

Review frames 25, 46, 85 and 110 side by side. Look for fingers losing contact, cheeks moving before the grip, and an expression that fails to settle. Generated motion can differ from the rig. Check the service’s price and privacy options before uploading any files. Label AI-generated footage when sharing the result.
