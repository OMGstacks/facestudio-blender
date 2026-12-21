"""Run with python3 -B tools/test_prompt.py from FaceStudio."""
import json
import unittest

if __package__:
    from .prompt import compile_prompt
else:
    from prompt import compile_prompt


def frames(shot, channel):
    return [(round(key["t"] * shot["fps"]), key["v"][channel])
            for key in shot["keys"] if channel in key["v"]]


class PromptTest(unittest.TestCase):
    def test_demo_and_timing(self):
        text = "Look away, slowly turn back, raise your left eyebrow, smirk, then wink on the fourth beat"
        shot = compile_prompt(text)
        self.assertEqual(shot, compile_prompt(text, bpm=100))
        self.assertEqual(json.loads(json.dumps(shot)), shot)
        self.assertEqual(shot["prompt"], text)
        self.assertEqual(frames(shot, "yaw"), [(0, 0), (8, -18), (24, 0)])
        self.assertGreater(frames(shot, "browOuterUp_L")[-1][1], 0)
        self.assertEqual(frames(shot, "browOuterUp_R")[-1][1], 0)
        self.assertEqual(frames(shot, "eyeBlink_L")[1], (round(24 * 1.8), 1))
        self.assertEqual(frames(shot, "eyeBlink_L")[-1][1], 0)
        self.assertEqual(frames(shot, "eyeBlink_R"), [])
        cheek = frames(shot, "cheekSquint_L")
        self.assertEqual(cheek[-1][1], cheek[1][1])
        self.assertGreater(shot["duration"], shot["keys"][-1]["t"])

    def test_first_beat_and_custom_tempo(self):
        shot = compile_prompt("Smile on beat 1, wink right on beat 3", bpm=120)
        self.assertGreater(frames(shot, "mouthSmile_L")[0][1], 0)
        self.assertEqual(frames(shot, "eyeBlink_R")[1], (24, 1))

    def test_two_hand_pull_squish_and_release(self):
        shot = compile_prompt("Pull both cheeks outward, squish my face, hold for .5 seconds, then release")
        for side in ("_L", "_R"):
            self.assertEqual(frames(shot, "handRaise" + side), [(0, 0), (14, 1), (80, 1), (94, 0)])
            self.assertEqual(frames(shot, "handPinch" + side), [(14, 0), (19, 1), (41, 1), (45, 0)])
            self.assertEqual(frames(shot, "cheekPull" + side), [(19, 0), (28, 1), (34, 1), (41, 0)])
            self.assertEqual(frames(shot, "faceSquish" + side), [(45, 0), (55, 1), (61, 1), (73, 1), (80, 0)])
            self.assertEqual(dict(frames(shot, "eyeSquint" + side))[55], .35)
        self.assertEqual(dict(frames(shot, "mouthPucker"))[55], .72)
        self.assertEqual(dict(frames(shot, "jawOpen"))[55], .1)
        for channel in {ch for key in shot["keys"] for ch in key["v"]}:
            self.assertEqual(frames(shot, channel)[-1][1], 0, channel)

    def test_hand_aliases_and_peak_times(self):
        for verb in ("release", "let go", "lower hands", "reset"):
            shot = compile_prompt(f"Raise hands, squeeze cheeks, pull my cheeks, {verb}")
            self.assertEqual(frames(shot, "handRaise_L")[1], (14, 1))
            grip_start = frames(shot, "handPinch_R")[0][0]
            descent_start = frames(shot, "handRaise_L")[-2][0]
            self.assertEqual(dict(frames(shot, "faceSquish_R"))[grip_start], 0)
            self.assertEqual(dict(frames(shot, "handPinch_L"))[descent_start], 0)
            self.assertEqual(frames(shot, "handRaise_L")[-1][1], 0)
        shot = compile_prompt("Pull cheeks on beat 5, face squish at 4s, lower hands", bpm=120)
        self.assertEqual(frames(shot, "cheekPull_L")[1], (48, 1))
        self.assertEqual(frames(shot, "faceSquish_R")[1], (96, 1))
        with self.assertRaises(ValueError):
            compile_prompt("Pull cheeks at 0.04s")

    def test_face_only_prompts_do_not_require_hands(self):
        shot = compile_prompt("Look right, blink, smirk, relax")
        self.assertEqual(frames(shot, "lookX"), [(0, 0), (4, -.74), (19, -.74), (29, 0)])
        self.assertEqual(frames(shot, "mouthSmile_L")[1], (19, .72))
        self.assertFalse(any(channel.startswith(("hand", "cheekPull", "faceSquish"))
                             for key in shot["keys"] for channel in key["v"]))

    def test_hold_and_reset(self):
        shot = compile_prompt("Tilt your head left, hold for 1.5 seconds, return to neutral.")
        self.assertEqual(frames(shot, "roll"), [(0, 0), (9, 11), (45, 11), (55, 0)])
        shot = compile_prompt("Look up, glance right, blink twice, nod, then look back at the camera")
        self.assertLess(frames(shot, "lookX")[2][1], 0)
        self.assertEqual(frames(shot, "lookY")[-1][1], 0)
        self.assertEqual(sum(v for _, v in frames(shot, "eyeBlink_L")), 4)

    def test_keys_are_ordered_and_in_range(self):
        shot = compile_prompt("Raise both brows; open mouth. Grin, frown and pout, quickly look surprised, "
                              "turn right, nod, close eyes, open eyes, smile at 5s, reset!")
        offsets = [round(k["t"] * shot["fps"]) for k in shot["keys"]]
        self.assertEqual(offsets, sorted(set(offsets)))
        self.assertGreater(dict(frames(shot, "mouthSmile_R"))[120], 0)
        for key in shot["keys"]:
            for channel, value in key["v"].items():
                lo, hi = (-30, 30) if channel in ("pitch", "yaw", "roll") else (0, 1)
                self.assertTrue(lo <= value <= hi)
        self.assertFalse(any(shot["keys"][-1]["v"].values()))

    def test_clear_errors(self):
        for text in ["", "do some magic", "smile, spin", "smile on beat 0",
                     "hold for 5 seconds, nod on beat 2", "wink on beat 2, blink on beat 2"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                compile_prompt(text)
        for bpm in [0, -10, float("nan")]:
            with self.assertRaises(ValueError):
                compile_prompt("blink", bpm=bpm)


if __name__ == "__main__":
    unittest.main()
