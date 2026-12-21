"""Three independent FaceStudio takes sharing a four-bar, 120 BPM score."""

LANES = ("Left", "Center", "Right")
BEATS = (
    "Left brow", "Center brow", "Right brow", "Poker faces",
    "Left wink", "Center kiss", "Right raspberry", "Double take",
    "Left rolls", "Center rolls", "Right rolls", "Catch the wave",
    "First laugh", "Pass it on", "Everyone cracks", "Poker faces",
)


def shot(lane, together=False):
    """Build a fresh shot for a screen position. Positive X faces screen right."""
    i = LANES.index(lane)
    poses = {}

    def pose(f, yaw=0, pitch=0, roll=0, gaze=0, *, up=None, **face):
        # Pitch and roll would otherwise carry a sideways glance off the eye line.
        if up is None:
            up = round(max(-.42, min(.42, .021 * roll * gaze - .041 * pitch)), 3)
        values = dict(yaw=yaw, pitch=pitch, roll=roll, lookX=gaze, lookY=up)
        for name, value in face.items():
            # A pair is in character L/R order. Single numbers work for both sides.
            if name.startswith(("brow", "eye", "shoulder", "cheek")) or name in (
                    "mouthSmile", "mouthPress", "mouthDimple", "mouthStretch",
                    "mouthUpperUp", "mouthLowerDown", "noseSneer"):
                left, right = value if isinstance(value, tuple) else (value, value)
                values[name + "_L"] = left
                values[name + "_R"] = right
            else:
                values[name] = value
        if f in poses or not 1 <= f <= 192:
            raise ValueError(f"Conflicting or invalid frame {f} on {lane}")
        poses[f] = values

    # One eyebrow passes the question along. Eyes move first, heads catch up.
    pose(1)
    if lane == "Left":
        pose(3, -2, -3, -2, .98, eyeSquint=.32, mouthPress=.4)
        brow = dict(browOuterUp=(1, 0), browInnerUp=(.68, 0), browDown=(0, .48),
                    mouthSmile=(.42, 0), shoulder=(.42, 0))
        pose(5, 15, 3, -8, .91, **brow)
        pose(9, 13, 1, -6, .86, **brow)
        pose(13, 16, -3, -3, .81, eyeSquint=.32, mouthDimple=(.48, 0))
        pose(20, 16, -3, -3, .81, eyeSquint=.32, mouthDimple=(.48, 0))
        pose(24, 22, 2, 3, .94, eyeWide=.32, jawOpen=.11)
        pose(31, 21, 1, 3, .91, eyeWide=.29, jawOpen=.11)
    elif lane == "Center":
        pose(4)
        pose(6, -2, 0, 0, -.95)
        pose(9, -11, -2, 4, -.79, eyeSquint=.42, mouthPress=.51)
        pose(11, -7, -3, 5, .89, eyeSquint=.25, mouthPress=.32)
        brow = dict(browOuterUp=(0, 1), browInnerUp=(0, .75), browDown=(.42, 0),
                    mouthDimple=(.12, .61), shoulder=(0, .55))
        pose(13, 11, 4, 8, .96, **brow)
        pose(17, 14, 2, 6, .88, **brow)
        pose(21, 14, 2, 6, .88, **brow)
        pose(25, 16, -1, -3, .81, eyeWide=.32, jawOpen=.16)
        pose(31, 15, -1, -3, .81, eyeWide=.32, jawOpen=.16)
    else:
        pose(11)
        pose(14, -2, 0, 0, -.95)
        pose(19, -12, -2, 4, -.81, eyeSquint=.36, mouthPress=.41)
        pose(22, -10, -4, 5, -.88, eyeSquint=.53, mouthPress=.58)
        brow = dict(browOuterUp=(0, 1), browInnerUp=(0, .86), browDown=(.55, 0),
                    mouthSmile=(0, .46), shoulder=(0, .62))
        pose(25, -17, 5, 10, -.98, **brow)
        pose(28, -14, 3, 8, -.91, **brow)
        pose(31, -14, 3, 8, -.91, **brow)
    pose(34, pitch=-3, eyeBlink=1, mouthPress=.34)
    pose(37)
    pose(43)

    # Three solos. The audience tracks the active face before each reveal.
    if lane == "Left":
        pose(46, -3, 3, -4, .61, eyeWide=.34, browOuterUp=.42)
        wink = dict(eyeBlink=(1, 0), cheekSquint=(.66, .08), mouthSmile=(.96, .32),
                    browOuterUp=(0, .88), shoulder=(.68, -.09))
        pose(49, 8, -5, 10, .74, **wink)
        pose(52, 9, -4, 9, .74, **wink)
        pose(56, 12, 0, 4, .86, mouthSmile=(.75, .35), browOuterUp=(0, .4))
        pose(59, 15, -2, 1, .83, mouthSmile=.31, eyeSquint=.22)
        pose(61, 15, 3, -7, .93, eyeWide=.77, browOuterUp=.83, jawOpen=.31)
        pose(65, 13, 5, -8, .89, eyeWide=.76, browOuterUp=.82, jawOpen=.39)
        pose(69, 16, 2, -4, .96, mouthPress=.45, eyeSquint=.41)
        pose(73, 23, -3, 3, .97, browDown=.42, eyeSquint=.46, mouthPress=.57)
        pose(80, 23, -3, 3, .97, browDown=.42, eyeSquint=.46, mouthPress=.57)
    elif lane == "Center":
        pose(46, -4, 0, 0, -.95, mouthPress=.23)
        pose(49, -17, 1, 6, -.87, browOuterUp=.54, eyeWide=.52, jawOpen=.17)
        pose(53, -15, 1, 5, -.87, browOuterUp=.5, eyeWide=.52, jawOpen=.17)
        pose(56, -8, -4, 4, .84, mouthSmile=.42, eyeSquint=.43)
        kiss = dict(kiss=1, mouthPucker=1, mouthFunnel=.38, jawForward=.44,
                    eyeBlink=1, browOuterUp=.45, shoulder=(.19, .68))
        pose(61, 11, 6, -8, .41, **kiss)
        pose(65, 10, 5, -7, .41, **kiss)
        pose(68, 12, 2, -4, .88, mouthFunnel=.61, jawOpen=.21, browOuterUp=.45)
        pose(71, 13, 0, -2, .91, mouthSmile=.26)
        pose(73, 15, 4, -7, .91, eyeWide=.81, browInnerUp=.78, jawOpen=.47)
        pose(80, 14, 5, -8, .88, eyeWide=.81, browInnerUp=.78, jawOpen=.47)
    else:
        pose(46, -5, 0, 0, -.99)
        pose(49, -21, -2, 4, -.97, eyeSquint=.38, browOuterUp=(.69, 0))
        pose(54, -21, -2, 4, -.97, eyeSquint=.38, browOuterUp=(.69, 0))
        pose(58, -13, 0, 2, -.78, mouthDimple=(0, .38))
        pose(61, -14, 4, 7, -.89, eyeWide=.73, browOuterUp=.77, jawOpen=.25)
        pose(65, -14, 4, 7, -.89, eyeWide=.73, browOuterUp=.77, jawOpen=.25)
        pose(68, -11, -3, 2, -.83, cheekPuff=.62, mouthPress=.56, eyeSquint=.46)
        pose(71, -8, -1, -4, -.76, jawOpen=.55, mouthSmile=.42)
        tongue = dict(tongueOut=1, jawOpen=.61, mouthSmile=.51,
                      browOuterUp=(.29, .89), shoulder=(.48, .3))
        pose(73, -7, 2, -8, -.74, tongueCurl=-.35, tongueSide=-.33, **tongue)
        pose(76, -8, 1, -7, -.7, tongueCurl=.29, tongueSide=.4, **tongue)
        pose(79, -8, 0, -6, -.69, tongueCurl=-.32, tongueSide=-.32, **tongue)
        pose(81, -7, -1, -5, -.62, jawOpen=.56, mouthSmile=.44)
    pose(83, pitch=-4, eyeBlink=.92, mouthPress=.48, shoulder=-.12)
    shock = dict(eyeWide=.93, browOuterUp=1, browInnerUp=.79, mouthFunnel=.5,
                 jawOpen=(.53, .69, .46)[i], shoulder=(.76, .82))
    pose(85, 0, 6, (-5, 0, 5)[i], 0, **shock)
    pose(89, 0, 4, (-4, 0, 4)[i], 0, **shock)

    # Sweep the chin in an arc, lead with the eyes and delay the shoulder peak.
    # The second and third faces watch their neighbour before joining the wave.
    start = 97 + 12 * i
    if i:
        pose(94, -8, 1, 3, -.94, eyeWide=.44, browOuterUp=.58, jawOpen=.17)
        pose(start-9, -13, 0, 4, -.82, browOuterUp=(0, .74), mouthDimple=(0, .44))
    pose(start-5, 3, 4, 7, -.7, mouthPress=.38, shoulder=(.22, -.12))
    pose(start-3, -6, 3, -4, -.87, eyeSquint=.32, shoulder=(.07, -.08))
    pose(start, -17, 1, -22, -.48, mouthSmile=(.14, .75), shoulder=(-.13, .43))
    pose(start+2, -15, -5, -21, .13, mouthSmile=(.14, .75), shoulder=(-.19, .69))
    pose(start+5, -3, -15, -5, .56, eyeBlink=.9, mouthSmile=.39, shoulder=(.04, .34))
    pose(start+8, 13, -9, 15, .7, eyeSquint=.32, mouthSmile=(.73, .18), shoulder=(.28, -.07))
    pose(start+10, 17, 0, 22, .52, browOuterUp=(.84, 0), mouthSmile=(.76, .11),
         shoulder=(.48, -.13))
    pose(start+12, 14, 7, 19, .25, browOuterUp=(.68, 0), mouthSmile=(.65, .13),
         shoulder=(.73, -.14))
    pose(start+15, 3, 11, 5, -.25, eyeSquint=.36, mouthSmile=.48, shoulder=(.28, .11))
    pose(start+18, -4, 0, -5, .67 if i < 2 else -.76, mouthDimple=.45, shoulder=.08)
    if i < 2:
        pose(start+23, 14, -2, 3, .87, eyeSquint=.31, mouthSmile=(.51, .23))
        pose(136, 17, -1, 2, .86, eyeSquint=.35, mouthSmile=(.52, .26))

    # Catch a laugh every half beat. Let the shoulders and chin bounce together.
    order = 0 if together else i
    pop = 145 + 6 * order
    sign = (1, -1, -1)[i]
    if order:
        pose(145, -12, 0, 3, -.88, browOuterUp=(0, .58), mouthDimple=.33)
    pose(pop-3, 8*sign, -4, 2*sign, .76*sign, mouthPress=.64, eyeSquint=.43,
         shoulder=-.12)
    pose(pop, 5*sign, 6, -6*sign, .6*sign, eyeWide=.86, browInnerUp=.86,
         browOuterUp=.95, jawOpen=.67, mouthSmile=.42, shoulder=.59)
    laugh = dict(jawOpen=.91, mouthSmile=1, mouthUpperUp=.32, cheekSquint=.72,
                 eyeSquint=.68, eyeBlink=.19, noseSneer=.23, browOuterUp=.36)
    chuckle = dict(jawOpen=.32, mouthSmile=.91, cheekSquint=.56, eyeSquint=.49,
                   eyeBlink=.29, shoulder=.13)
    pose(pop+3, 3*sign, 10, -8*sign, .14*sign, shoulder=.88, **laugh)
    pose(pop+7, 6*sign, -5, 3*sign, .39*sign, **chuckle)
    if order < 2:
        pose(pop+11, 8*sign, 7, 6*sign, .45*sign, shoulder=.76, **laugh)
        pose(pop+15, 6*sign, -5, 3*sign, .36*sign, **chuckle)
    if not order:
        pose(164, 8*sign, 4, -5*sign, .5*sign, shoulder=.62, **laugh)
    pose(169, 3*sign, 10, (-9, 4, 9)[i], .12*sign, shoulder=.92, **laugh)
    pose(173, 2*sign, 3, (-6, 3, 6)[i], 0, **chuckle)
    pose(176, 0, 7, (-4, 2, 4)[i], 0, shoulder=.67, **laugh)
    pose(179, pitch=-3, eyeBlink=1, mouthPress=.37)
    pose(181)
    pose(192)

    # Keep both ends of every hold, dropping only redundant interior keys.
    frames = sorted(poses)
    channels = sorted(set().union(*poses.values()))
    keys = []
    for j, f in enumerate(frames):
        row = {}
        for name in channels:
            value = poses[f].get(name, 0)
            if 0 < j < len(frames)-1 and f != 181:
                if poses[frames[j-1]].get(name, 0) == value == poses[frames[j+1]].get(name, 0):
                    continue
            row[name] = value
        if row:
            keys.append({"t": (f-1)/24, "v": row})
    cues = BEATS
    if together:
        cues = BEATS[:12] + ("Laugh together", "Bounce", "Everyone cracks", "Poker faces")
    return {
        "prompt": f"{lane} performer. Pass the raised brow, trade faces, roll and catch a laugh.",
        "bpm": 120, "fps": 24, "duration": 8,
        "markers": [{"t": j/2, "label": f"{j+1:02}  {cue}"} for j, cue in enumerate(cues)],
        "keys": keys,
    }
