"""Catch the Light, an original five-bar miniature for FaceStudio 06.

Run with Python + NumPy or Blender's bundled Python. Every sound, including
the breath, comes from oscillators, filtered noise or synthesized reflections.
One 120 BPM beat spans 24,000 samples and 12 frames at 24 fps.
"""
from pathlib import Path
import wave

import numpy as np


OUT = Path(__file__).resolve().parents[1] / 'audio' / 'CatchLight-120.wav'
RATE = 48_000
BPM = 120
STEP = RATE * 60 // (BPM * 4)
LENGTH = 80 * STEP
MARKS = {
    16: 'catch', 24: 'bounce', 32: 'pink', 40: 'red', 48: 'release',
    56: 'inhale', 60: 'blow', 64: 'flash', 72: 'wink',
}


def sine(phase):
    return np.sin((2 * np.pi) * phase)


def hz(midi):
    return 440 * np.exp2((midi - 69) / 12)


def timebase(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def fade(t, attack=.002, release=.016):
    sides = np.minimum(t / attack, (t[-1] - t) / release)
    return sine(.25 * np.minimum(sides, 1)) ** 2


def render():
    rng = np.random.default_rng(610120)
    beat, bass, keys, top, orb, breath = np.zeros((6, LENGTH, 2))
    clock = np.arange(LENGTH) / RATE
    duck = np.ones(LENGTH)

    def play(bus, step, x, level, pan=0.):
        start = round(step * STEP)
        assert 0 <= start and start + len(x) <= LENGTH
        lr = np.sqrt(np.array([1-pan, 1+pan]).T)
        bus[start:start+len(x)] += level * x[:, None] * lr

    def noise(t, low, high):
        f = np.fft.rfftfreq(len(t), 1/RATE)
        response = np.exp(-(f/high)**4) * (1-np.exp(-(f/low)**6))
        bins = np.fft.rfft(rng.standard_normal(len(t))) * response
        s = np.fft.irfft(bins, n=len(t))
        return s / np.std(s)

    # A two-step kick, closer to four on the floor for the two squeezes.
    # Dip the chord and bass busses just before contact for a clear attack.
    for step in (0, 6, 10, 13, 16, 19, 22, 26, 30, 32, 36, 38, 40, 44, 47, 48, 54, 64, 70, 72):
        amount = .61 if step in (13, 19, 30, 38, 47, 54, 70) else (.85 if step % 8 else 1.)
        t = timebase(.348)
        p = 50*t + 3.42*(1-np.exp(-t/.019)) + .41*(1-np.exp(-t/.0018))
        punch = np.tanh(1.7*sine(p)+.29*sine(2*p)) * np.exp(-10.7*t)
        click = .19*noise(t, 2450, 8000)*np.exp(-390*t)
        play(beat, step, fade(t, .00024, .052)*(punch+click), .79*amount)
        dt = clock-step*STEP/RATE
        duck *= 1 - amount*.81*np.clip(1+dt/.009, 0, 1)*np.exp(-np.maximum(0, dt)/.109)

    # Soft layered claps, titanium hats and two shaker grace notes.
    for step in (4, 12, 20, 28, 36, 44, 52, 68):
        amount = .74 if step in (4, 52, 68) else 1.
        t = timebase(.18)
        body = sine(201*t + .62 * (1-np.exp(-t/.007))) + .26*sine(351*t)
        play(beat, step, body*fade(t,.0006)*np.exp(-29*t), .34*amount)
        for delay, pan, tau in ((0.,-.2,.008), (.071,.26,.006), (.13,-.12,.043)):
            clap = .77*noise(t, 1010, 5010) + .57*noise(t, 4800, 11200)
            play(beat, step+delay, clap*fade(t,.00058)*np.exp(-t/tau), .153*amount, pan)
    for step in range(72):
        if step % 4 == 0 or 54 <= step < 64 or (step < 16 and step % 2):
            continue
        open_hat = step in (6, 14, 22, 30, 34, 42, 50, 66)
        t = timebase(.17 if open_hat else .063)
        grain = noise(t, 5500, 13900) + .12*(sine(6611*t)+sine(8033*t)+sine(9976*t))
        env = fade(t,.00063)*np.exp(-(17 if open_hat else 73)*t)
        play(beat, step+.094*(step%2), grain*env, (0,.021,.062,.031)[step%4],
             -.41 if step%2 else .35)
    for step in (15, 31, 47):
        t = timebase(.1)
        play(beat, step, noise(t, 3100, 9400)*fade(t,.048,.052), .051, -.54)

    # F#m9, Dmaj9, Bm9, E13, Esus to E7, then Amaj9. A rounded picked bass
    # doubles the root an octave up between kicks for smaller phone speakers.
    chords = (
        (0, 42, (57, 61, 64, 68)), (16, 38, (54, 57, 61, 64)),
        (32, 35, (54, 57, 61, 62)), (40, 40, (56, 59, 62, 66, 73)),
        (48, 40, (54, 57, 59, 62)), (52, 40, (52, 56, 59, 62)),
        (64, 33, (52, 56, 59, 61)), (72, 33, (54, 57, 59, 61, 64)),
    )

    def fret(at, note, steps, level, slide=0):
        t = timebase(steps/8)
        bend = slide*np.clip((t/t[-1]-.54)/.46,0,1)**2
        p = np.cumsum(hz(note+1.2*np.exp(-t/.017)+bend))/RATE
        harmonics = .38*sine(3*p)+.25*sine(4*p)+.15*sine(6*p)+.09*sine(9*p)
        tone = sine(p) + .51*sine(2*p) + np.exp(-13*t)*harmonics
        play(bass, at, np.tanh(1.34*tone)*fade(t,.002,.03)*np.exp(-1.32*t), .426*level)

    def keys_chord(at, notes, steps, level):
        t = timebase(steps/8)
        for j, note in enumerate(notes):
            phase = hz(note)*t
            pan = (-1)**j * .54
            index = .098*np.exp(-24*t)
            signal = sine(phase+index*sine(2*phase)) + .32*sine(2*phase)
            signal += (.31*sine(3*phase)+.17*sine(4*phase))*np.exp(-7*t)
            env = (.44+.56*np.exp(-5*t))*fade(t,.011,.065)
            play(keys, at+j*.021, env*signal, level*.108, pan)
            shimmer = sine(1.004*phase) + .42*sine(2.009*phase)
            play(keys, at+.091+j*.021, env*shimmer, level*.051, -pan*1.33)

    for start, root, notes in chords:
        if start < 32:
            for offset, degree, duration in ((0,0,2.9), (3,12,.86), (6,0,1.84),
                                              (9,7,.9), (10,0,2.5), (13,12,.81), (14,7,1.6)):
                fret(start+offset, root+degree, duration, 1 if offset%2==0 else .76)
            for offset, duration in ((0,5.2), (6,1.8), (9,3.3), (14,1.63)):
                keys_chord(start+offset, notes, duration, .86 if offset else 1.)
        elif start in (32, 40):
            fret(start, root, 2.77, 1.)
            fret(start+3, root+12, .81, .79)
            fret(start+4, root, 3.64, 1., -5)
            keys_chord(start, notes, 3.42, 1.)
            keys_chord(start+5, notes, 2.55, .94)
        elif start < 64:
            fret(start, root, 3.42, .85)
            keys_chord(start, notes, 3.9, 1.)
        else:
            fret(start, root, 5.6, 1.)
            keys_chord(start, notes, 7.44, 1.)
    fret(70, 45, 1.62, .79)

    # A glass voice answers a warm portamento synth. Their four-note phrase
    # is inverted over D, tightened for each squeeze, then resolved over A.
    def pluck(at, note, level, pan, length=.58, bus=top):
        t = timebase(length)
        phase = hz(note)*(t+.00011*(1-np.exp(-t/.004)))
        partials = ((1.,1.,4.9), (2.,.32,13), (3.01,.21,18), (4.98,.15,25), (6.74,.08,34))
        s = sum(amp*sine(ratio*phase)*np.exp(-t*decay) for ratio,amp,decay in partials)
        play(bus, at, s*fade(t,.0011,.074), level, pan)

    def sing(at, note, steps, bend=0, level=.265):
        t = timebase(steps/8)
        u = t/t[-1]
        pitch = note-1.8*np.exp(-t/.021)+.1*sine(5.7*t)+bend*np.clip(2*u-1,0,1)**2
        phase = np.cumsum(hz(pitch))/RATE
        reed = sine(phase) + .36*sine(2*phase) + .16*sine(3*phase) + .12*sine(5*phase)
        tone = np.tanh(1.52*reed)*(.59+.41*np.exp(-9*t))
        play(top, at, tone*fade(t,.009,.036), level, .08)

    for step, note in ((0,73), (3,76), (6,80), (7,76), (14,76), (15,73),
                       (19,76), (22,73), (23,69), (28,73), (30,76),
                       (35,78), (38,73), (43,76), (46,71), (48,69),
                       (64,73), (67,76), (70,80), (71,76)):
        pluck(step, note, .27 if step%2==0 else .21, -.29 if step%2 else .19)
    sing(8, 78, 2.64, -2)
    sing(11, 73, 2.66, 3)
    sing(25, 69, 2.44, 4)
    sing(32, 74, 2.48, -1, .19)
    sing(40, 71, 2.53, -3, .19)
    sing(50, 71, 1.72, 1)
    sing(52, 68, 3.19, 1)
    sing(72, 81, 4.57, 0, .205)

    # A spinning glint approaches and drops into the palm. Pan and pitch
    # travel together. Hold a little stereo space for the catch itself.
    t = timebase(1.98)
    u = t/t[-1]
    pan = np.interp(u, [0,.29,.68,1], [-.84,.04,-.56,-.33])
    trajectory = np.interp(u, [0,.18,.38,.64,.78,1], [76,85,81,73,81,69])
    phase = np.cumsum(hz(trajectory+.17*sine(t*10)))/RATE
    glint = sine(phase) + .35*sine(2*phase)
    shimmer = noise(t, 2200, 7400)
    pulse = .20+.8*(.5+.5*sine(t*2-.2))**1.8
    play(orb, 0, (glint+.46*shimmer)*pulse*fade(t,.063,.13), .067, pan)

    # Catch at 2 s, rebound at 3 s. An upward water drop under the chime
    # helps the hand contact read even with the speaker volume down.
    def pop(step, base, amount):
        t = timebase(.22)
        p = base*(t-.013*(1-np.exp(-t/.018)))
        body = (sine(p)+.27*sine(2*p))*np.exp(-26*t)
        tick = .35*noise(t, 1730, 8100)*np.exp(-261*t)
        play(orb, step, (body+tick)*fade(t,.00027), amount, -.21)

    pop(16, 495, .403)
    pluck(16, 81, .35, -.21, .89, orb)
    pluck(16.42, 85, .159, .18, .72, orb)
    pluck(16.83, 88, .118, -.38, .66, orb)
    pop(24, 724, .399)
    pluck(24, 78, .19, -.29, .51, orb)

    # Two different pressure sounds. The second is darker and drops further.
    for step, start, depth in ((32, 78, 16), (40, 76, 20)):
        t = timebase(.326)
        u = t/t[-1]
        bend = -depth*(1-np.exp(-9*u))+7*np.exp(-((u-.49)/.135)**2)
        p = np.cumsum(hz(start+bend))/RATE
        squish = np.tanh(1.44*(sine(p)+.49*sine(2*p)+.21*sine(3*p)))
        squish += .38*noise(t, 1200, 3900)*np.exp(-41*t)
        play(orb, step, squish*fade(t,.00069,.039)*np.exp(-7.2*t), .368, -.18)
        play(orb, step-1.71, noise(t, 820, 4500)*fade(t,.29,.073), .125, -.18)
    pop(48, 876, .293)
    for i, note in enumerate((73, 76, 78, 81, 83, 88)):
        pluck(48+i*.66, note, .183-.012*i, -.34+.042*i, .43, orb)

    # A half-bar break for the close-miked inhale and exhale. Open from a
    # narrow breath at center to fast air travelling past either ear.
    t = timebase(.427)
    u = t/t[-1]
    draw = noise(t, 1440, 4260) + .66*noise(t, 570, 1330)
    play(breath, 56, draw*fade(t,.253,.166)*(.8+.09*sine(11*t)), .103)
    t = timebase(.55)
    u = t/t[-1]
    puff = noise(t, 190, 966)*(1-u) + .66*noise(t, 850, 3600)
    play(breath, 60, puff*fade(t,.038,.52), .149)
    for side in (-1, 1):
        rushing = noise(t, 330, 2000)+u*noise(t, 3100, 11600)
        play(breath, 60, rushing*fade(t,.49,.102), .081, side*u*.91)
    phase = np.cumsum(hz(57+26*u*u))/RATE
    play(breath, 60, sine(phase)*fade(t,.49,.12), .122)

    # Flash and wink. The last wink is a single short upward chirp followed
    # by a quiet high A that sustains while the room decays.
    t = timebase(1.03)
    for side in (-.73,.73):
        wash = noise(t, 3700, 13600)*fade(t,.001,.27)*np.exp(-5.4*t)
        play(orb, 64, wash, .089, side)
    for i, note in enumerate((81, 85, 88, 92)):
        pluck(64+.24*i, note, .132-.013*i, (-1)**i*.63, .9, orb)
    t = timebase(.117)
    p = np.cumsum(hz(78+15*(t/t[-1])**1.52))/RATE
    play(orb, 72, (sine(p)+.33*sine(2*p))*fade(t,.002,.056), .253, .13)
    pluck(73, 93, .137, -.27, .75, orb)

    # A short diffuse stereo room, followed by a tempo-locked ping-pong
    # echo. Keep the kick, bass and breath dry so the transients stay put.
    source = top + .78*keys + .78*orb
    wet = np.zeros_like(source)
    for delay, gain in ((.019,.123), (.031,.084), (.063,.056), (.1875,.141), (.375,.069)):
        n = round(delay*RATE)
        wet[n:] += gain*source[:-n, ::-1]
    t = timebase(1.2)
    for channel in range(2):
        impulse = noise(t, 390, 7540)*fade(t,.051,.25)*np.exp(-5.7*t)
        taps = impulse / np.linalg.norm(impulse)
        room = np.fft.irfft(np.fft.rfft(source[:,channel], 2**20)*np.fft.rfft(taps, 2**20))
        wet[:,channel] += .111*room[:LENGTH]
    band = beat + duck[:,None]*bass + (.57+.43*duck[:,None])*keys + top + wet
    rest = np.clip((7.-clock)/.12,0,1) + np.clip((clock-7.996)/.004,0,1)
    mix = band*rest[:,None] + orb + breath
    master = np.tanh(1.11*mix)*fade(clock,.00022,.233)[:,None]
    master *= .825/np.max(np.abs(master))
    dither = rng.random(master.shape)-rng.random(master.shape)
    pcm = np.rint(master*32767+dither).astype('<i2')
    pcm[0] = pcm[-1] = 0
    return pcm


def write_score(path=OUT):
    pcm = render()
    assert pcm.shape == (480000, 2)
    assert np.max(np.abs(pcm)) < 28000
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as out:
        out.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        out.writeframes(pcm.tobytes())
    print(path, len(pcm), 'stereo sample frames')
    for step, name in MARKS.items():
        i = step*STEP
        assert np.max(np.abs(pcm[i:i+STEP])) > 1000
        print(f'{name:10s}  {i/RATE:4.2f}s   F{1+step*3:03d}    sample {i}')


if __name__ == '__main__':
    write_score()
