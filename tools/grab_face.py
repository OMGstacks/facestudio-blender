"""FaceStudio 05. Grab the camera, inspect the viewer and send them back smiling.

Each facial track has its own timing. Values in pairs are anatomical left,
then right. The camera supplies the large roll and both shakes.
"""

BEATS = (
    "Notice the viewer", "One eyebrow", "Really?", "Smirk",
    "Reach", "Both hands", "Find the edges", "Catch both sides",
    "Draw closer", "Peer in", "Wide eyes", "What is this?",
    "Brace for shake one", "Breathe before two", "Chuckle", "Level again",
    "Inspect the lens", "Tap", "Wink", "Push back and smile",
)


def shot(lens_offsets=True):
    """Make a fresh ten-second take.bake score for a lens-following rig.

    Leave lens_offsets on for the moving camera. With no lens constraint,
    passing False provides the static head compensation used in Screen Reach.
    """
    # Local yaw, pitch, roll in degrees. Let the camera do the big movements.
    head = {
        1: (0, 0, 0), 5: (0, -1, 0), 11: (-3, 2, -4), 16: (-4, 2, -6),
        23: (-3, -1, -5), 29: (-1, -3, -2), 36: (4, 1, 3), 41: (4, 1, 4),
        45: (2, -2, 2), 51: (0, 1, 0), 61: (-2, 0, -1), 69: (-1, 1, -1),
        77: (2, 0, 1), 82: (1, 1, 1), 86: (-1, -2, -1), 89: (0, 0, 0),
        92: (1, -2, 1), 97: (0, 1, 0), 103: (-1, 0, 0), 111: (-2, -2, -1),
        121: (1, -3, 4), 127: (2, -2, 4), 134: (2, 1, 2), 141: (1, 0, 1),
        146: (0, -3, 0), 151: (-2, 3, -2), 154: (-3, 5, -2),
        158: (-2, -2, -1), 163: (2, 4, 2), 166: (3, 6, 3), 171: (2, -2, 1),
        176: (0, 2, -1), 181: (-1, 0, -2), 188: (-2, -1, -2),
        194: (-4, -2, -3), 200: (-3, -2, -2), 204: (-1, 0, -1),
        206: (0, 3, 0), 211: (1, 0, 2), 217: (2, -3, 6), 220: (2, -3, 6),
        225: (2, 1, 3), 231: (0, 2, 1), 236: (-1, 1, -2), 240: (-1, 1, -2),
    }
    # Small shifts toward the frame edges, always back to the lens on an accent.
    gaze = {
        1: (-.10, -.08), 3: (-.10, -.08), 6: (0, 0), 20: (0, 0),
        23: (.04, .01), 27: (0, 0), 55: (0, 0), 58: (-.12, -.05),
        64: (-.12, -.05), 67: (0, 0), 71: (.11, -.04), 76: (.11, -.04),
        79: (0, 0), 102: (0, 0), 105: (.03, .04), 111: (0, 0),
        129: (0, 0), 132: (-.04, -.01), 137: (0, 0), 189: (0, 0),
        192: (-.15, -.04), 198: (-.15, -.04), 202: (0, 0), 240: (0, 0),
    }
    if not lens_offsets:
        from reach_face import _relative_gaze, _sample
        gaze = {f: _relative_gaze(_sample(head, f), _sample(gaze, f))
                for f in sorted(head.keys() | gaze.keys())}

    keys = {}

    def track(names, poses, paired=True):
        """Key complete poses within a group. Preserve both ends of every hold."""
        names = names.split()
        frames = sorted(poses)
        for f in frames:
            if not 1 <= f <= 240 or len(poses[f]) != len(names):
                raise ValueError(f"Check the {names[0]} pose at frame {f}")
        for column, name in enumerate(names):
            for side, suffix in enumerate(("_L", "_R") if paired else ("",)):
                values = [poses[f][column] for f in frames]
                values = [v[side] if isinstance(v, tuple) else v for v in values]
                for i, (f, value) in enumerate(zip(frames, values)):
                    if 0 < i < len(frames)-1 and values[i-1] == value == values[i+1]:
                        continue
                    keys.setdefault(f, {})[name + suffix] = value

    track("yaw pitch roll", head, paired=False)
    track("lookX lookY", gaze, paired=False)

    # The eyebrow rises before the chin. Each grip creates a separate small
    # reaction, followed by a longer open-eyed hold at the peak camera roll.
    track("browOuterUp browInnerUp browDown", {
        1: (0, 0, 0), 6: (.24, .19, 0), 12: ((.08, .95), (0, .68), (.32, 0)),
        18: ((0, .83), (0, .5), (.41, 0)), 26: ((0, .46), (0, .2), (.53, 0)),
        31: ((0, .35), 0, (.37, 0)), 37: ((.62, .12), (.23, 0), 0),
        43: ((.42, .07), 0, 0), 49: ((.67, .32), .21, 0),
        58: (.37, .2, 0), 65: (.27, .15, 0), 73: (.15, .1, 0),
        80: (0, 0, .18), 85: (0, 0, (.11, .51)), 88: (0, 0, (.09, .21)),
        91: (0, 0, (.52, .1)), 96: (0, .12, .18),
        104: ((.22, .04), .24, 0), 110: (.49, .53, 0), 117: ((.97, .86), .76, 0),
        121: ((.95, .84), .79, 0), 127: ((.86, .76), .69, 0),
        134: ((.22, .81), (.13, .47), 0), 141: ((0, .3), 0, (.22, 0)),
        146: (0, 0, .28), 151: (.59, .37, 0), 155: (.37, .16, 0),
        159: (.19, .08, 0), 163: (.64, .34, 0), 167: (.43, .12, 0),
        172: (.19, 0, 0), 177: (.46, .16, 0), 183: ((.38, .16), .08, 0),
        192: ((.36, 0), 0, (0, .36)), 199: ((.61, 0), (.29, 0), (0, .31)),
        205: (.91, .64, 0), 209: (.6, .32, 0), 213: ((.13, .6), (0, .29), 0),
        217: ((0, .93), (0, .57), (.32, 0)), 220: ((0, .88), (0, .53), (.28, 0)),
        225: ((.47, .61), .19, 0), 232: ((.32, .43), .1, 0),
        236: ((.27, .38), .09, 0), 240: ((.27, .38), .09, 0),
    })

    track("eyeWide eyeSquint", {
        1: (0, 0), 7: (.42, 0), 12: ((0, .16), (.28, 0)),
        18: ((0, .12), (.35, 0)), 26: (0, (.6, .23)), 34: (0, (.26, .13)),
        41: (0, .12), 44: (0, 0), 51: (.24, 0), 61: (.15, 0), 73: (.18, 0),
        80: (0, .11), 85: (0, (.13, .45)), 88: (0, .14), 91: (0, (.4, .13)),
        98: (0, .13), 104: (.12, 0), 112: (.47, 0), 119: (.91, 0),
        121: (.93, 0), 126: (.85, 0), 131: (.44, 0), 137: (0, (.28, .07)),
        142: (0, .12), 146: (0, .23), 151: (0, .47), 154: (0, .64),
        158: (0, .28), 163: (0, .53), 166: (0, .68), 171: (0, .37),
        176: (0, .42), 182: (0, .21), 190: (0, .11), 197: (0, (.09, .37)),
        202: (0, 0), 205: (.67, 0), 210: (.25, 0), 214: (0, 0),
        217: ((0, .24), 0), 220: ((0, .19), 0), 224: (0, 0),
        231: (0, .17), 236: (0, .19), 240: (0, .19),
    })
    # Avoid blinking across the two grips or the tap. The wink is on screen
    # right, opposite the tapping hand, with the other eye still on the viewer.
    track("eyeBlink", {f: (value,) for f, value in (
        (1, 0), (41, 0), (43, 1), (44, 1), (47, 0),
        (138, 0), (140, 1), (141, .86), (144, 0),
        (149, 0), (154, .14), (159, .04), (166, .19), (173, 0),
        (213, 0), (216, (1, 0)), (220, (1, 0)), (224, 0), (240, 0),
    )})

    # Keep a small rounded "oh" through the inspection. The jaw then opens
    # on both shakes with a low catch between them, and softens on the push.
    track("jawOpen mouthFunnel mouthPucker", {
        1: (0, 0, 0), 8: (.11, .09, 0), 15: (.08, .07, 0), 23: (0, 0, 0),
        44: (0, 0, 0), 52: (.09, 0, 0), 65: (.05, 0, 0),
        76: (0, 0, 0), 95: (0, 0, 0), 103: (.08, .17, .12),
        111: (.15, .35, .26), 121: (.26, .62, .43), 126: (.23, .55, .38),
        132: (.1, .22, .14), 138: (0, 0, 0), 145: (0, 0, 0),
        149: (.32, 0, 0), 151: (.73, 0, 0), 154: (.85, 0, 0),
        158: (.22, 0, 0), 163: (.82, 0, 0), 166: (.88, 0, 0),
        171: (.19, 0, 0), 176: (.38, 0, 0), 182: (.12, 0, 0),
        190: (0, 0, 0), 197: (0, 0, 0), 202: (.08, .19, .21),
        205: (.17, .38, .46), 208: (.1, .22, .23), 212: (0, 0, 0),
        220: (0, 0, 0), 227: (.19, 0, 0), 233: (.13, 0, 0),
        236: (.09, 0, 0), 240: (.09, 0, 0),
    }, paired=False)

    def smile(corners=0, cheek=0, dimple=0, press=0, lift=0):
        return corners, cheek, dimple, press, lift

    finish = smile((.82, .73), .36, (.16, .08), lift=.06)
    track("mouthSmile cheekSquint mouthDimple mouthPress mouthUpperUp", {
        1: smile(), 13: smile(), 23: smile(dimple=(.11, .32), press=.22),
        29: smile((.08, .31), dimple=(0, .39), press=.12),
        37: smile((.16, .78), (.07, .32), (0, .48)),
        42: smile((.15, .72), (.07, .29), (0, .41)),
        48: smile((.21, .64), (.09, .26), (0, .32)),
        55: smile((.44, .6), .2), 65: smile((.34, .49), .12),
        76: smile((.21, .29), .09, .17), 80: smile(press=.26),
        85: smile(cheek=(0, .25), press=(.31, .57)), 88: smile(press=.24),
        91: smile(cheek=(.24, 0), press=(.55, .28)), 97: smile(press=.14),
        102: smile(), 129: smile(), 134: smile((.21, .41), .1),
        140: smile((.45, .67), .19, (0, .27)), 146: smile(.67, .32, press=.17),
        151: smile(.96, .59, lift=.19), 154: smile(1, .69, lift=.29),
        158: smile(.89, .46, lift=.14), 163: smile(1, .64, lift=.25),
        166: smile(1, .72, lift=.29), 171: smile(.88, .48, lift=.14),
        176: smile(.91, .52, lift=.17), 182: smile((.8, .72), .33, lift=.08),
        189: smile((.62, .29), (.31, .12), (.26, 0)),
        196: smile((.43, .14), (.22, .1), (.34, 0), .1),
        201: smile(), 207: smile(), 212: smile((.65, .32), (.32, .08)),
        217: smile((.96, .4), (.57, .18), (.33, .03)),
        220: smile((.9, .46), (.53, .19), (.28, .04)),
        226: smile((.87, .78), .43, lift=.12), 232: smile(.82, .38, lift=.09),
        236: finish, 240: finish,
    })
    return {
        "prompt": "Notice the viewer, grab the camera, look closer, laugh twice, tap the lens, wink and smile.",
        "fps": 24, "duration": 10, "bpm": 120,
        "markers": [{"t": i / 2, "label": f"{i+1:02}  {cue}"} for i, cue in enumerate(BEATS)],
        "keys": [{"t": (f-1) / 24, "v": keys[f]} for f in sorted(keys)],
    }
