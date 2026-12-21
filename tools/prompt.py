"""Convert short English action sequences into editable FaceStudio shot JSON.

Examples
    python3 tools/prompt.py 'Look away, slowly turn back, raise your left eyebrow, smirk, then wink on the fourth beat' -o shots/wink.json
    python3 tools/prompt.py 'Look right, blink, nod, smile, hold for 1.5 seconds, return to neutral'
    python3 tools/prompt.py 'Pull both cheeks outward, squish my face, hold for .5 seconds, release'

Actions play in order. Use commas or "then" between them. Left and right
belong to the character. A beat or time specifies when a pose peaks. Beat 1
starts at time zero. Use the JSON shot format for complex timing.
"""
import argparse
import json
import math
import re
from pathlib import Path


FPS = 24
ORDINALS = "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split()
NUMBER = r"(?:\d+(?:\.\d+)?|\.\d+)"
SECONDS = r"\s*(?:s|secs?|seconds?)"
RESET = ("reset", "relax", "neutral", "return to neutral", "go neutral")


def _timing(clause, bpm):
    match = re.search(r" (?:on|at) (?:the )?(?:(\w+) beat|beat (\d+))$", clause)
    if match:
        token = match[1] or match[2]
        if token in ORDINALS:
            beat = ORDINALS.index(token) + 1
        elif re.fullmatch(r"\d+(?:st|nd|rd|th)?", token):
            beat = int(re.match(r"\d+", token)[0])
        else:
            raise ValueError(f"Unknown beat '{token}'. Try 'on beat 4'.")
        if beat < 1:
            raise ValueError("Beat numbering starts at 1.")
        return clause[:match.start()], (beat - 1) * 60 / bpm
    match = re.search(rf" at ({NUMBER}){SECONDS}$", clause)
    if match:
        return clause[:match.start()], float(match[1])
    return clause, None


def _pair(name, left, right=None):
    return {name + "_L": left, name + "_R": left if right is None else right}


def _hand_gesture(verb, state):
    """Return steps and the index of the requested peak, or None for a facial cue."""
    raised = state.get("handRaise_L", 0)
    pull = re.fullmatch(r"pull (?:both )?cheeks(?: outwards?| out| apart)?|cheek pull", verb)
    squish = re.fullmatch(r"(?:squish|squeeze) (?:face|(?:both )?cheeks)(?: inwards?| together)?|face squish", verb)
    lift = re.fullmatch(r"(?:raise|lift) (?:both )?hands(?: to cheeks)?", verb)
    drop = re.fullmatch(r"(?:release|let go)(?: (?:of )?(?:both )?cheeks)?|lower (?:both )?hands", verb)
    reset = verb in RESET and raised
    if not (pull or squish or lift or drop or reset):
        return None

    steps = []
    # Maintain contact until the tissue returns to rest, then open the grip.
    if state.get("cheekPull_L"):
        steps.append((7, {**_pair("cheekPull", 0), **_pair("eyeWide", 0), "jawOpen": 0}))
    if state.get("faceSquish_L"):
        steps.append((7, {**_pair("faceSquish", 0), **_pair("eyeSquint", 0),
                          "mouthPucker": 0, "jawOpen": 0}))
    if state.get("handPinch_L"):
        steps.append((4, _pair("handPinch", 0)))
    if drop or reset:
        rest = dict.fromkeys(state, 0) if reset else _pair("handRaise", 0)
        steps.append((14, rest))
        return steps, len(steps) - 1
    if not raised or lift:
        steps.append((14, _pair("handRaise", 1)))
    if lift:
        return steps, len(steps) - 1
    if pull:
        steps.append((5, _pair("handPinch", 1)))
        pose = {**_pair("cheekPull", 1), **_pair("eyeWide", .23), "jawOpen": .16}
        steps.append((9, pose))
    else:
        pose = {**_pair("faceSquish", 1), **_pair("eyeSquint", .35),
                "mouthPucker": .72, "jawOpen": .1}
        steps.append((10, pose))
    steps.append((6, pose))
    return steps, len(steps) - 2


def _gesture(verb, state):
    """Return an attack and optional recovery steps in frames and target values."""
    def restore(values):
        return {name: state.get(name, 0) for name in values}

    def sided(name, amount, side, other=0):
        if side == "right":
            return _pair(name, other, amount)
        return _pair(name, amount, other if side else amount)

    if verb in RESET:
        return [(10, dict.fromkeys(state or ("yaw", "pitch", "roll", "lookX", "lookY"), 0))]
    if verb in ("look away", "turn away"):
        return [(8, {"yaw": -18, "lookX": -.58, "lookY": -.11})]
    if re.fullmatch(r"(?:look|turn|face)(?: back)?(?: at| to| toward)? (?:camera|me|forward|ahead|center|straight ahead)|(?:turn|look) back", verb):
        return [(10, dict.fromkeys(("yaw", "pitch", "roll", "lookX", "lookY"), 0))]
    match = re.fullmatch(r"(look|glance|tilt|turn)(?: head)?(?: to)? (left|right|up|down)", verb)
    if match:
        action, direction = match.groups()
        horiz = direction in ("left", "right")
        sign = 1 if direction in ("left", "up") else -1
        if action in ("look", "glance"):
            pose = {"lookX": sign * .74 if horiz else 0, "lookY": 0 if horiz else sign * .62}
            return [(4, pose)] if action == "look" else [(3, pose), (5, pose), (5, restore(pose))]
        channel = ("roll" if action == "tilt" else "yaw") if horiz else "pitch"
        return [(9, {channel: sign * (21 if channel == "yaw" else 11)})]
    if verb in ("fish face", "make a fish face", "suck in cheeks"):
        p = {**_pair("cheekSuck", 1), "mouthPucker": 1, "mouthFunnel": .28, "jawOpen": .045}
        return [(6, p), (7, p), (5, restore(p))]
    if verb in ("tongue out", "stick out tongue", "stick tongue out", "raspberry", "blow a raspberry"):
        p = {"jawOpen": .55, "tongueOut": 1, "tongueCurl": -.28, **_pair("mouthSmile", .36)}
        hold = [(7, p)]
        if "raspberry" in verb:
            hold = [(2, {"tongueCurl": value}) for value in (.28, -.41, .32, -.32, .22, -.36)]
        return [(6, p)] + hold + [(3, {"tongueOut": 0}), (4, restore(p))]
    if verb in ("roll eyes", "eye roll"):
        p = {"lookX": 0, "lookY": 1, "eyeRoll": .94, "roll": 9}
        return [(6, p), (4, {**p, "lookX": .69}), (6, restore(p))]
    if verb in ("kiss", "blow a kiss"):
        p = {"kiss": 1, "mouthPucker": 1, "mouthFunnel": .36, "jawForward": .42, **_pair("eyeBlink", 1)}
        return [(6, p), (5, p), (5, restore(p))]
    if verb in ("scream", "silent scream"):
        p = {"jawOpen": 1, **_pair("eyeWide", .95), **_pair("mouthUpperUp", .48),
             **_pair("mouthStretch", .62), **_pair("browInnerUp", 1), **_pair("shoulder", .89)}
        return [(4, p), (8, p), (5, restore(p))]
    match = re.fullmatch(r"(?:shrug|lift)(?: (left|right))?(?: shoulders?)?", verb)
    if match:
        p = sided("shoulder", .86, match[1])
        return [(5, p), (3, p), (6, restore(p))]
    if verb in ("nod", "nod head"):
        angle = state.get("pitch", 0)
        return [(5, {"pitch": angle - 8}), (7, {"pitch": angle})]

    match = re.fullmatch(r"wink(?: with)?(?: (left|right))?(?: eye)?", verb)
    if match or verb in ("blink", "blink twice"):
        if match:
            side = "R" if match[1] == "right" else "L"
            pose = {"eyeBlink_" + side: 1, "cheekSquint_" + side: .38}
            return [(3, pose), (3, pose), (4, restore(pose))]
        pose = _pair("eyeBlink", 1)
        blink = [(2, pose), (2, pose), (3, restore(pose))]
        return blink + [(3, restore(pose))] + blink if verb == "blink twice" else blink
    if verb in ("close eyes", "open eyes", "widen eyes"):
        return [(5, {**_pair("eyeBlink", int(verb == "close eyes")),
                     **_pair("eyeWide", .6 if verb == "widen eyes" else 0)})]
    if verb in ("look surprised", "surprised", "gasp"):
        return [(6, {**_pair("browOuterUp", .67), **_pair("browInnerUp", .6),
                     **_pair("eyeWide", .62), **_pair("eyeBlink", 0),
                     **_pair("browDown", 0), "jawOpen": .44})]
    match = re.fullmatch(r"(raise|lift|lower|furrow) (?:(left|right|both|one|an|a) )?(?:eye)?brows?", verb)
    if match:
        side = match[2] if match[2] != "both" else None
        up = match[1] in ("raise", "lift")
        return [(6, {**sided("browOuterUp", .85 if up else 0, side),
                     **sided("browInnerUp", .53 if up else 0, side),
                     **sided("browDown", .6 if match[1] == "furrow" else 0, side)})]
    if verb in ("open mouth", "drop jaw", "close mouth", "close jaw"):
        return [(7, {"jawOpen": 0 if verb.startswith("close") else .56})]
    if verb in ("pucker", "pucker lips", "pout", "smile", "grin", "smirk", "smirk left", "smirk right", "frown"):
        side = ("right" if verb.endswith("right") else "left") if verb.startswith("smirk") else None
        intensity = .72 if side else {"smile": .62, "grin": .92}.get(verb, 0)
        return [(8, {**sided("mouthSmile", intensity, side, .09),
                     **sided("cheekSquint", round(.35 * intensity, 3), side, .04),
                     **_pair("mouthFrown", .68 if verb == "frown" else 0),
                     "mouthPucker": .8 if verb.startswith("pucker") or verb == "pout" else 0,
                     "jawOpen": .14 if verb == "grin" else 0})]
    raise ValueError(f"Unsupported action '{verb}'. Try 'look left, raise both brows, smile, wink right, nod'.")


def compile_prompt(text, bpm=100):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter at least one action.")
    if not math.isfinite(bpm) or bpm <= 0:
        raise ValueError("BPM must be positive and finite.")
    clean = " ".join(text.lower().split()).strip(" ,.;!")
    clean = re.sub(r"\b(?:my|your|his|her|their|the|both of) ", "", clean)
    clauses = re.split(r"[,;!]+|\.(?!\d)|\b(?:and|then)\b", clean)
    state, timeline = {}, {}
    now = 0.0
    for part in clauses:
        if not part.strip():
            continue
        clause, peak = _timing(part.strip(), bpm)
        hold = re.fullmatch(rf"(?:hold|pause|wait)(?: for)?(?: ({NUMBER}){SECONDS})?", clause)
        if hold:
            if peak is not None:
                raise ValueError("Use 'hold for 1 second' to specify a pause.")
            now += float(hold[1] or .5)
            if not math.isfinite(now * FPS):
                raise ValueError("Hold duration must be finite.")
            continue
        speed = re.match(r"(slowly|quickly) ", clause)
        scale = 1.6 if clause.startswith("slowly ") else .65 if speed else 1
        verb = clause[speed.end():] if speed else clause
        steps, peak_step = _hand_gesture(verb, state) or (_gesture(verb, state), 0)
        attack_scale = scale
        if peak is not None:
            if not math.isfinite(peak) or round(peak * FPS) < round(now * FPS):
                raise ValueError(f"'{part.strip()}' peaks before the preceding action finishes. Choose a later beat.")
            # Hand gestures peak after raising and gripping, not at first contact.
            attack_frames = sum(n for n, _ in steps[:peak_step + 1])
            now = max(now, peak - attack_frames * scale / FPS)
            attack_scale = (peak - now) * FPS / attack_frames
        for i, (frames, pose) in enumerate(steps):
            end = now + frames * (attack_scale if i < peak_step else scale) / FPS
            if i == peak_step and peak is not None:
                end = peak
            start_frame, end_frame = round(now * FPS), round(end * FPS)
            if start_frame == end_frame and (end_frame != 0 or peak_step > 0):
                raise ValueError(f"Allow more time for '{part.strip()}'.")
            # Anchor each affected channel at its previous value until this action begins.
            timeline.setdefault(start_frame, {}).update({k: state.get(k, 0) for k in pose})
            timeline.setdefault(end_frame, {}).update(pose)
            state.update(pose)
            now = end
    if not state or not math.isfinite(now):
        raise ValueError("Enter one or more actions with finite durations.")
    keys = [{"t": round(frame / FPS, 6), "v": v} for frame, v in sorted(timeline.items()) if v]
    return {"prompt": text, "fps": FPS, "duration": round((round(now * FPS) + 12) / FPS, 6), "keys": keys}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("text", help="Short action sequence")
    parser.add_argument("--bpm", type=float, default=100)
    parser.add_argument("-o", "--output", type=Path, help="Save a new JSON file instead of printing")
    args = parser.parse_args()
    try:
        result = json.dumps(compile_prompt(args.text, args.bpm), indent=2)
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                print(result, file=out)
        else:
            print(result)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
