"""FaceStudio 04 • Screen Reach. A silent acting performance at 24 fps.

Frame 1 is time zero. Each pair of values uses the actor's left, then right.
Head, gaze, lids, brows and lower face have separate timing so the eyes can
lead a head turn and the mouth can keep moving through a blink.
"""

from math import atan2, cos, hypot, radians, sin


BEATS = (
    "Notice", "Question", "Lean closer", "Decide",
    "Hand rises", "You?", "Point", "Hold the look",
    "Check fingers", "Unfold", "Reach", "Look back",
    "Frame the pinch", "Take aim", "Pinch", "Got you",
    "Release", "Laugh", "Second bounce", "Shrug",
    "One more", "Wink", "Palm forward", "Cover the lens",
)


def _sample(track, frame):
    """Interpolate sparse direction cues only for the standalone gaze option."""
    if frame in track:
        return track[frame]
    a = max(k for k in track if k < frame)
    b = min(k for k in track if k > frame)
    t = (frame - a) / (b - a)
    return tuple(x + t * (y - x) for x, y in zip(track[a], track[b]))


def _relative_gaze(angles, offset):
    """Compensate head rotation for a fixed, distant camera on the -Y axis."""
    yaw, pitch, roll = map(radians, angles)
    h, v = .417 * offset[0] - yaw, .325 * offset[1]
    x, y, z = sin(h) * cos(v), -cos(h) * cos(v), sin(v)
    x, z = cos(roll) * x - sin(roll) * z, sin(roll) * x + cos(roll) * z
    y, z = cos(pitch) * y - sin(pitch) * z, sin(pitch) * y + cos(pitch) * z
    return round(atan2(x, -y) / .417, 4), round(atan2(z, hypot(x, y)) / .325, 4)


def shot(lens_offsets=True):
    """Return a fresh take.bake score. Default gaze values offset a live lens lock.

    For the original dance rig without a lens tracker, call shot(lens_offsets=False).
    Apply either the live lens correction or the fixed correction, never both.
    """
    # Yaw, pitch and roll in degrees. A nose dip anticipates each reaction.
    head = {
        1: (0, 0, 0), 6: (-1, -1, 0), 13: (4, 3, 6), 17: (4, 2, 5),
        26: (7, -5, 9), 34: (6, -6, 8), 40: (5, -4, 6),
        45: (-2, -6, 1), 51: (-6, 2, -5), 56: (-5, 1, -4),
        61: (-3, 5, -7), 66: (-2, 3, -6), 71: (-2, 2, -6),
        75: (2, -4, -2), 80: (4, 1, 2), 87: (3, 0, 3), 94: (2, 0, 2),
        102: (-8, -5, -4), 107: (-9, -5, -7), 113: (-8, -4, -6),
        121: (-2, 3, 1), 126: (2, 2, 5), 133: (5, 0, 7),
        140: (6, -1, 6), 147: (-1, -4, 2), 154: (-7, -5, -3),
        160: (-6, -3, -4), 165: (-3, 1, -5), 169: (2, -6, 4),
        172: (4, -4, 7), 177: (5, -2, 8), 181: (5, -2, 8),
        187: (4, 2, 5), 192: (1, -4, 1), 197: (-3, 7, -5),
        201: (-5, 9, -7), 206: (-6, -3, -5), 211: (-4, 5, -2),
        215: (0, 7, 1), 220: (3, -4, 4), 225: (6, 3, 7),
        230: (7, 1, 8), 236: (5, -2, 5), 242: (1, -3, 1),
        248: (-2, 1, 2), 253: (2, -4, 10), 257: (3, -3, 9),
        262: (2, 2, 4), 267: (1, 2, 2), 274: (-2, -1, -2),
        280: (-3, 0, -3), 283: (-3, 0, -3), 288: (-3, 0, -3),
    }
    # Shared eye direction. The reaching hand enters low on screen left.
    # Drop attention to the fingers, then reacquire the viewer *before* contact.
    gaze = {
        1: (0, 0), 5: (0, 0), 7: (.06, .02), 12: (.04, .015),
        15: (0, 0), 30: (0, 0), 32: (-.05, -.015), 38: (0, 0),
        49: (0, 0), 57: (0, 0), 60: (.035, .01), 66: (0, 0),
        91: (0, 0), 94: (-.68, -.56), 99: (-.65, -.52),
        107: (-.57, -.43), 111: (-.54, -.41), 114: (0, 0),
        137: (0, 0), 140: (-.46, -.38), 147: (-.42, -.33),
        155: (-.36, -.26), 158: (-.34, -.24), 161: (0, 0),
        176: (0, 0), 178: (-.21, -.17), 181: (-.21, -.17),
        184: (0, 0), 217: (0, 0), 221: (.05, .02), 225: (0, 0),
        241: (0, 0), 265: (0, 0), 270: (-.11, -.07), 276: (0, 0),
        288: (0, 0),
    }
    keys = {}

    def add(frame, values):
        row = keys.setdefault(frame, {})
        if not 1 <= frame <= 288 or values.keys() & row.keys():
            raise ValueError(f"Invalid or repeated cue at frame {frame}")
        row.update(values)

    for f, angles in head.items():
        add(f, dict(zip(("yaw", "pitch", "roll"), angles)))
    if lens_offsets:
        for f, (x, y) in gaze.items():
            add(f, dict(lookX=x, lookY=y))
    else:
        for f in sorted(head.keys() | gaze.keys()):
            x, y = _relative_gaze(_sample(head, f), _sample(gaze, f))
            add(f, dict(lookX=x, lookY=y))

    # Missing values mean neutral within one group. Drop only redundant interior
    # keys in flat holds, retaining both ends of a hold for Bezier interpolation.
    def group(rows):
        frames = sorted(rows)
        names = sorted(set().union(*rows.values()))
        for index, f in enumerate(frames):
            cue = {}
            for name in names:
                value = rows[f].get(name, 0)
                if 0 < index < len(frames) - 1:
                    before = rows[frames[index-1]].get(name, 0)
                    after = rows[frames[index+1]].get(name, 0)
                    if before == value == after:
                        continue
                cue[name] = value
            if cue:
                add(f, cue)

    def paired(**values):
        result = {}
        for channel, value in values.items():
            left, right = value if isinstance(value, tuple) else (value, value)
            result[channel + "_L"] = left
            result[channel + "_R"] = right
        return result

    def brow(outer=0, inner=0, down=0):
        return paired(browOuterUp=outer, browInnerUp=inner, browDown=down)

    def eyes(narrow=0, wide=0):
        return paired(eyeSquint=narrow, eyeWide=wide)

    def mouth(jaw=0, smile=0, cheek=0, press=0, dimple=0, upper=0, sneer=0, **mid):
        return dict(jawOpen=jaw, **mid, **paired(
            mouthSmile=smile, cheekSquint=cheek, mouthPress=press,
            mouthDimple=dimple, mouthUpperUp=upper, noseSneer=sneer))

    group({
        1: brow(), 6: brow(inner=.15), 12: brow((.93, 0), (.62, 0), (0, .42)),
        19: brow((.8, 0), (.46, 0), (0, .49)), 26: brow((.33, 0), down=(.1, .71)),
        35: brow((.26, 0), down=(.18, .67)), 43: brow(down=.14),
        50: brow((.31, .72), (.11, .3)), 56: brow((.2, .47), (.05, .22)),
        61: brow((.77, .93), .65), 66: brow((.55, .77), .34),
        72: brow((.18, .65), (.04, .31)), 77: brow((0, .36), down=(.39, 0)),
        84: brow((0, .6), down=(.27, 0)), 94: brow((0, .51), down=(.19, 0)),
        100: brow(inner=.52, down=.18), 108: brow((.51, .24), (.44, .12)),
        115: brow(.88, .54), 122: brow((.78, .52), .36), 131: brow((.81, .15), (.37, 0)),
        140: brow((.62, 0), (.36, 0), (0, .33)), 151: brow(down=(.42, .66)),
        158: brow(down=(.39, .51)), 165: brow((.78, .41), .31),
        169: brow((.46, 0), (.09, 0), (0, .78)), 174: brow((.94, 0), (.5, 0), (0, .56)),
        182: brow((.84, 0), (.4, 0), (0, .44)), 188: brow(.9, .57),
        195: brow(.77, .42), 201: brow(.34), 206: brow(.16), 211: brow(.54, .17),
        220: brow(.25), 227: brow((.85, .7), .56), 232: brow((.66, .49), .32),
        242: brow((.1, .37)), 247: brow((.16, .58), (0, .2)),
        253: brow((0, .96), (0, .64), (.4, 0)), 257: brow((0, .88), (0, .48), (.27, 0)),
        264: brow((.62, .76), .37), 276: brow(.48, .16), 288: brow(.48, .16),
    })

    group({
        1: eyes(), 6: eyes(wide=.19), 13: eyes((0, .38)), 24: eyes((.32, .73)),
        32: eyes((.45, .77)), 40: eyes((.25, .38)), 44: eyes(), 51: eyes(wide=.18),
        59: eyes(wide=.32), 62: eyes(wide=.67), 68: eyes(wide=.23), 72: eyes(),
        76: eyes((.51, .26)), 87: eyes((.33, .1)), 93: eyes(), 100: eyes(.23),
        110: eyes(), 116: eyes(wide=.61), 124: eyes(wide=.28), 131: eyes(),
        138: eyes((.08, .28)), 151: eyes((.38, .55)), 158: eyes((.34, .46)),
        165: eyes(wide=.32), 167: eyes(), 169: eyes((.39, .92)),
        174: eyes((.23, .73)), 181: eyes((.18, .62)), 185: eyes(),
        189: eyes(wide=.58), 194: eyes(wide=.32), 198: eyes(.5), 201: eyes(.68),
        207: eyes(.37), 213: eyes(.68), 220: eyes(.34), 226: eyes(wide=.25),
        235: eyes(.22), 243: eyes(.13), 249: eyes(), 253: eyes(wide=(0, .34)),
        257: eyes(wide=(0, .28)), 262: eyes(), 268: eyes(.28), 280: eyes(.19),
        288: eyes(.19),
    })
    # Full blinks cover shifts of thought. The wink is on screen right, away
    # from the hand. Keep the fellow eye clear through the entire wink.
    group({f: paired(eyeBlink=v) for f, v in (
        (1, 0), (40, 0), (42, 1), (43, 1), (46, 0),
        (109, 0), (111, 1), (112, .94), (115, 0),
        (195, 0), (200, .21), (206, .11), (214, .23), (222, 0),
        (248, 0), (251, (1, 0)), (256, (1, 0)), (260, 0), (288, 0),
    )})

    laugh = dict(smile=1, cheek=.71, upper=.28, sneer=.18)
    group({
        1: mouth(), 7: mouth(.06), 15: mouth(press=.17, dimple=(.36, 0)),
        25: mouth(press=.53, dimple=(.51, .05), mouthRight=.22),
        35: mouth(press=.63, dimple=(.39, .07), mouthRight=.19),
        43: mouth(press=.21), 49: mouth(.1, dimple=(0, .17)),
        57: mouth(.17, mouthPucker=.41, mouthFunnel=.39),
        62: mouth(.23, mouthPucker=.6, mouthFunnel=.55, jawForward=.17),
        68: mouth(.08, mouthPucker=.33, mouthFunnel=.34),
        73: mouth(smile=(.12, .47), dimple=(.08, .49)),
        81: mouth(smile=(.19, .74), cheek=(.07, .37), dimple=(0, .44)),
        90: mouth(smile=(.18, .61), cheek=(.06, .31), dimple=(0, .3)),
        97: mouth(smile=(.07, .35), dimple=(0, .24)), 103: mouth(.12),
        110: mouth(.16, mouthFunnel=.28), 117: mouth(.25, mouthFunnel=.51),
        123: mouth(.14, smile=(.34, .14)), 131: mouth(smile=(.67, .21), cheek=(.32, .07)),
        139: mouth(smile=(.58, .14), dimple=(.32, 0)), 148: mouth(press=.45),
        155: mouth(press=.55, mouthLeft=.18), 161: mouth(.03, mouthPucker=.32),
        165: mouth(.16, mouthFunnel=.33), 167: mouth(.08, smile=(.14, .38)),
        169: mouth(smile=(.32, .87), cheek=(.4, .72), sneer=(.08, .53), press=.14),
        173: mouth(smile=(.41, .94), cheek=(.34, .68), sneer=(.07, .29), dimple=(.11, .37)),
        181: mouth(smile=(.35, .86), cheek=(.25, .57), dimple=(.07, .29)),
        186: mouth(.06, smile=(.45, .76), cheek=.31),
        191: mouth(.16, smile=.8, cheek=.45), 195: mouth(.56, smile=.95, cheek=.57, upper=.21),
        199: mouth(.9, **laugh), 202: mouth(.82, **laugh),
        206: mouth(.25, smile=.91, cheek=.51, upper=.16),
        212: mouth(.77, **laugh), 215: mouth(.69, **laugh),
        220: mouth(.16, smile=.88, cheek=.42), 225: mouth(.3, smile=.89, cheek=.48),
        231: mouth(.06, smile=(.71, .86), cheek=.3), 240: mouth(smile=(.34, .58), dimple=(.09, .3)),
        247: mouth(smile=(.57, .37), cheek=(.18, .11)),
        253: mouth(smile=(.94, .43), cheek=(.61, .13), dimple=(.37, 0)),
        257: mouth(smile=(.91, .49), cheek=(.56, .16), dimple=(.32, 0)),
        264: mouth(.22, smile=.92, cheek=.47, upper=.14),
        272: mouth(.11, smile=.86, cheek=.43), 279: mouth(smile=.78, cheek=.36),
        288: mouth(smile=.78, cheek=.36),
    })
    return {
        "prompt": "Spot the viewer, point, pinch the air at the lens, laugh, wink and cover the camera.",
        "fps": 24, "duration": 12, "bpm": 120,
        "markers": [{"t": i / 2, "label": f"{i+1:02}  {cue}"} for i, cue in enumerate(BEATS)],
        "keys": [{"t": (f-1)/24, "v": keys[f]} for f in sorted(keys)],
    }
