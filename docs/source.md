# Source data and reproducible builds

The ready-to-play files do not need the original OBJ collection. To rebuild the neutral master, work in a **separate copy** because the builders replace the master files in that copy.

1. Install Blender 4.5 LTS and Git. Run the following commands from the project root. Replace `blender` with the Blender executable path if needed.
2. The first builder checks the expression list and constructs the face, controls, eyes, camera and lighting. The second adapts the hand geometry and adds wrist and cheek drivers.
3. The supplied examples preserve their original direction. Running the first cheek shot again uses a slightly refined wrist path as the hands turn inward.

```sh
git clone https://github.com/USC-ICT/ICT-FaceKit.git source/ICT-FaceKit
git -C source/ICT-FaceKit checkout da5f95a607f5e6b37755b38d3385d7f2853732e5
blender -b --factory-startup --python-exit-code 1 -P tools/build.py
blender -b --factory-startup --python-exit-code 1 -P tools/hands.py
```

## Run the checks

```sh
python3 -B tools/test_prompt.py
blender -b FaceStudio-Hands.blend --python-exit-code 1 -P tools/panel.py -P tools/test_hands.py
blender -b --factory-startup --python-exit-code 1 -P tools/test_elastic.py
blender -b examples/SecondLook.blend --python-exit-code 1 -P tools/verify.py
```

The hands check tests both sides, all ten curl offsets, the default prompt and a face-only reset. The elastic test compares the two example files. The wink checks in `verify.py` are specific to SecondLook. The optional `test_panel.py` is for the face-only master produced by the first builder.

## Asset notices

[USC ICT-FaceKit](https://github.com/USC-ICT/ICT-FaceKit) provides the generic face, internal mouth, eyes and 53 expressions. Copyright © 2020 USC Institute for Creative Technologies. The [MIT notice](../ICT-LICENSE.txt) is also embedded in the Blender files.

The three data files in [source/MakeHuman](../source/MakeHuman) retain the original notices. The CC0 [base mesh](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj), [skeleton](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default.mhskel) and [weights](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default_weights.mhw) credit Data Collection AB, Joel Palmius and Jonas Hauquier. See the [CC0 dedication](https://creativecommons.org/publicdomain/zero/1.0/). FaceStudio extracts the hands, mirrors them and supplies its own joint poses, camera and animation.

Keep portraits, generated footage, credentials and working copies outside contributions. Report problems with the Blender version, the shot name and the first affected frame.
