"""Catch the Light. One ten-second acting pass for take.bake.

Frame 1 is time zero. Pairs are the performer's left and right. The moving
target and camera constraints supply the gaze independently of this score.
"""

BEATS = (
    "Look here", "Something blue", "Track left", "Palm up",
    "Catch", "Absorb", "Settle", "Did you see?",
    "Squeeze pink", "Surprise", "Squeeze red", "An idea",
    "Open hand", "Lift", "Draw breath", "Blow",
    "Flash", "Peek", "Wink", "Smile",
)


def shot():
    """Build fresh sparse keys. Delay reactions slightly past the beat."""
    keys = {}

    def track(names, rows, paired=False):
        # Each row is a complete pose within this group. Keep both ends of
        # flat holds so the tangents on adjacent moves don't shorten them.
        names = names.split()
        frames = sorted(rows)
        if any(not 1 <= f <= 240 or len(rows[f]) != len(names) for f in frames):
            raise ValueError(f"Invalid {names[0]} pose")
        for column, name in enumerate(names):
            for side, suffix in enumerate(("_L", "_R") if paired else ("",)):
                values = [rows[f][column] for f in frames]
                values = [v[side] if isinstance(v, tuple) else v for v in values]
                for i, (f, v) in enumerate(zip(frames, values)):
                    if 0 < i < len(frames) - 1 and values[i-1] == v == values[i+1]:
                        continue
                    keys.setdefault(f, {})[name + suffix] = v

    # Leave the chin still while the eyes pick up the light. The dip after
    # the catch follows the wrist down and returns with a smaller rebound.
    track("yaw pitch roll", {
        1: (0, 0, 0), 9: (0, 0, 0), 15: (-10, 7, -3), 20: (-8, 8, -2),
        29: (-18, 4, -6), 35: (-19, 1, -7), 42: (-17, -6, -4),
        49: (-16, -13, 0), 56: (-18, -18, 3), 64: (-17, -11, 5),
        73: (-15, -14, 6), 79: (-15, -13, 6), 87: (-5, -4, 4),
        90: (-5, -4, 4), 97: (-15, -14, -2), 102: (-12, -8, -4),
        110: (-16, -12, -5), 117: (-18, -14, -5), 121: (-18, -16, -3),
        126: (-13, -7, 1), 131: (-12, -9, 2), 138: (-3, -2, 6),
        143: (-2, 0, 7), 151: (-12, -13, 2), 158: (-10, -12, -2),
        166: (-7, -9, -3), 173: (-6, -5, -2), 177: (-6, -4, -2),
        182: (-7, -11, 0), 187: (-5, -8, 0), 191: (-3, -2, 1),
        195: (-2, 5, 2), 201: (-2, 1, 1), 207: (-3, -1, 0),
        212: (-2, 1, 2), 217: (1, -4, 8), 220: (1, -3, 8),
        225: (-2, 1, 4), 229: (-2, 0, 3), 240: (-2, 0, 3),
    })

    # The pink squeeze earns a surprised "oh". For red, lean in with
    # determination, then let the idea land on one raised brow.
    track("browOuterUp browInnerUp browDown", {
        1: (.1, 0, 0), 6: (.1, 0, 0), 11: ((.37, .68), .46, 0),
        18: (.52, .39, 0), 26: ((.06, .56), (0, .28), (.33, 0)),
        34: ((0, .31), 0, (.42, 0)), 43: (.09, 0, .19),
        49: (.27, .18, 0), 54: (.61, .55, 0), 62: (.39, .28, 0),
        73: ((.12, .41), (.06, .22), 0), 80: ((.29, .38), .13, 0),
        85: ((.73, .1), (.42, 0), (0, .22)), 90: ((.66, .08), (.29, 0), (0, .21)),
        96: (0, 0, .26), 101: (.62, .5, 0), 108: (.41, .28, 0),
        115: (0, 0, (.26, .5)), 120: (0, 0, .4),
        125: (.58, .41, 0), 131: (.37, .25, 0),
        137: ((.09, .73), (0, .47), (.35, 0)), 143: ((0, .69), (0, .35), (.42, 0)),
        151: (.25, .09, 0), 162: (.15, .24, 0), 170: (.57, .41, 0),
        176: (.47, .26, 0), 182: (.04, 0, .32), 190: (.08, 0, .23),
        194: (0, 0, .49), 199: (.46, .36, 0), 204: (.64, .48, 0),
        211: (.32, .17, 0), 217: ((0, .75), (0, .45), (.34, 0)),
        220: ((0, .68), (0, .34), (.29, 0)), 229: ((.23, .39), .1, 0),
        240: ((.23, .39), .1, 0),
    }, paired=True)

    track("eyeWide eyeSquint", {
        1: (0, 0), 6: (0, 0), 10: (.57, 0), 19: (.26, 0),
        29: (0, (.32, .14)), 38: (0, .11), 47: (.14, 0),
        52: (.52, 0), 62: (.18, 0), 73: (0, .1),
        84: ((.22, 0), (0, .26)), 89: ((.21, 0), (0, .22)),
        96: (0, .3), 101: (.58, 0), 109: (.17, 0),
        117: (0, (.23, .4)), 121: (0, .29), 125: (.54, 0),
        131: (.13, 0), 138: ((0, .17), (.31, 0)), 144: (0, (.39, .12)),
        151: (0, .1), 163: (0, .17), 170: (.31, 0), 176: (.13, 0),
        182: (0, .45), 188: (0, .35), 192: (0, .48),
        197: (0, .25), 203: (.54, 0), 211: (0, .18),
        217: ((0, .19), (.2, 0)), 221: ((0, .12), (.14, 0)),
        229: (0, .2), 240: (0, .2),
    }, paired=True)

    # The flash closes both lids. On the final wink keep the other eye
    # fully open and the face tilted just long enough to read at phone size.
    track("eyeBlink", {f: (blink,) for f, blink in (
        (1, 0), (33, 0), (35, 1), (36, .92), (39, 0),
        (76, 0), (78, 1), (79, .94), (82, 0),
        (144, 0), (146, 1), (147, .9), (150, 0),
        (191, 0), (193, 1), (196, 1), (199, .22), (202, 0),
        (213, 0), (217, (1, 0)), (220, (1, 0)), (224, 0), (240, 0),
    )}, paired=True)

    track("jawOpen mouthFunnel mouthPucker jawForward", {
        1: (0, 0, 0, 0), 8: (0, 0, 0, 0), 16: (.16, .23, .1, 0),
        24: (.09, .07, 0, 0), 32: (0, 0, 0, 0), 42: (.04, .08, 0, 0),
        49: (.13, .21, .18, 0), 55: (.28, .53, .38, .07),
        63: (.14, .28, .15, 0), 71: (.05, 0, 0, 0),
        83: (0, 0, 0, 0), 97: (0, 0, 0, 0), 102: (.32, .57, .41, .1),
        109: (.14, .26, .19, 0), 116: (0, 0, 0, 0), 121: (0, 0, 0, 0),
        126: (.39, .12, 0, 0), 132: (.13, 0, 0, 0), 138: (0, 0, 0, 0),
        149: (0, 0, 0, 0), 158: (.05, .08, .07, 0),
        165: (.12, .24, .17, 0), 170: (.36, .48, .19, 0),
        174: (.14, .25, .29, .05), 177: (.01, .08, .47, .12),
        179: (.01, .12, .6, .22), 181: (.14, .65, .86, .34),
        186: (.13, .67, .89, .32), 191: (.12, .53, .79, .24),
        195: (.06, .15, .22, 0), 199: (.12, 0, 0, 0),
        204: (.28, 0, 0, 0), 211: (.16, 0, 0, 0), 217: (.03, 0, 0, 0),
        221: (.05, 0, 0, 0), 225: (.18, 0, 0, 0),
        229: (.09, 0, 0, 0), 240: (.09, 0, 0, 0),
    })
    track("cheekPuff", {f: (amount,) for f, amount in (
        (1, 0), (173, 0), (176, .47), (179, .89), (181, .8),
        (185, .39), (190, .08), (192, 0), (240, 0),
    )}, paired=True)

    def smile(corner=0, cheek=0, dimple=0, press=0, lift=0):
        return corner, cheek, dimple, press, lift

    finish = smile((.86, .79), .39, (.22, .12), lift=.07)
    track("mouthSmile cheekSquint mouthDimple mouthPress mouthUpperUp", {
        1: smile(.23, .09), 7: smile(.22, .08), 13: smile(), 24: smile(),
        32: smile(dimple=(0, .26), press=.25), 43: smile(), 61: smile(),
        72: smile((.17, .51), (.09, .23), (0, .26)),
        85: smile((.29, .73), (.1, .32), (.08, .38)),
        90: smile((.26, .65), (.09, .3), (.08, .34)),
        96: smile(press=.34), 100: smile(), 110: smile(),
        118: smile(cheek=.14, press=.51), 121: smile(press=.37),
        126: smile(.54, .23, lift=.1), 132: smile(.67, .29, lift=.07),
        139: smile((.81, .29), (.42, .11), (.4, .05)),
        144: smile((.84, .26), (.45, .12), (.38, .06)),
        151: smile((.52, .28), (.27, .11)), 159: smile(),
        174: smile(), 177: smile(press=.2), 179: smile(press=.14),
        181: smile(), 191: smile(), 195: smile(cheek=.2), 199: smile(.24, .12),
        207: smile(.87, .38, lift=.12), 212: smile(.81, .38, lift=.07),
        217: smile((.96, .47), (.62, .21), (.35, .05)),
        220: smile((.93, .53), (.54, .26), (.31, .06)),
        225: smile(.91, .46, lift=.12), 229: finish, 240: finish,
    }, paired=True)

    return {
        "prompt": "Follow the blue light, catch it, squeeze it pink and red, blow it toward the lens, wink and smile.",
        "fps": 24, "duration": 10, "bpm": 120,
        "markers": [{"t": i / 2, "label": f"{i+1:02}  {cue}"} for i, cue in enumerate(BEATS)],
        "keys": [{"t": (f-1) / 24, "v": keys[f]} for f in sorted(keys)],
    }
