"""Three Faces, One Beat. Original stereo synth score in four bars at 120 BPM.

Run python3 tools/three_beat.py with NumPy, or run
blender -b --factory-startup -P tools/three_beat.py.
All instruments are synthesized here, with no sampled audio.
"""
from pathlib import Path
import wave
import numpy as np


RATE = 48_000
TICK = RATE // 8                 # 16th note = 3 frames at 24 fps
N = 64 * TICK
OUT = Path(__file__).resolve().parents[1] / 'audio' / 'ThreeFaces-120.wav'


def tone(cycles):
    return np.sin(2 * np.pi * cycles)


def pitch(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def time(length):
    return np.arange(round(length * RATE)) / RATE


def fade(t, a=.001, r=.012):
    ramp = np.minimum(np.minimum(t / a, (t[-1] - t) / r), 1)
    return tone(.25 * ramp)**2


def render():
    rng = np.random.default_rng(303120)
    drums, low, keys, solo = np.zeros((4, N, 2))

    def hit(bus, at, signal, gain, pan=0, shuffle=False):
        start = round(TICK * (at + (.085 if shuffle and at % 2 else 0)))
        stereo = signal[:, None] * gain * np.sqrt([1-pan, 1+pan])
        bus[(start + np.arange(len(signal))) % N] += stereo

    def air(t, lo, hi):
        f = np.fft.rfftfreq(len(t), 1/RATE)
        spec = np.fft.rfft(rng.standard_normal(len(t)))
        filt = (1 - np.exp(-(f / lo)**4)) * np.exp(-(f / hi)**6)
        y = np.fft.irfft(spec * filt, n=len(t))
        return y / y.std()

    # Round kick, handclaps, hollow rim and a swinging shaker.
    t = time(.365)
    phase = 53*t + 3.1*(1-np.exp(-t/.021)) + .27*(1-np.exp(-t/.0014))
    kick = np.tanh(1.5*tone(phase))*np.exp(-10*t)
    kick += .15*air(t, 1700, 8500)*np.exp(-560*t)
    for i in range(0, 61, 4):
        hit(drums, i, kick * fade(t, .0003), .80 if i % 8 == 0 else .69)
    for i in (11, 27, 46):
        hit(drums, i, kick * fade(t, .0003), .39, shuffle=True)

    for i in range(4, 61, 8):
        t = time(.19)
        rim = (tone(200*t + .61*(1-np.exp(-t/.008))) + .39*tone(370*t))
        hit(drums, i, rim*fade(t)*np.exp(-28*t), .26)
        for j, pan in enumerate((-.34,.27,0)):
            t = time(.24 if j == 2 else .027)
            burst = air(t, 900, 9600) * np.exp(-(16 if j == 2 else 128)*t)
            hit(drums, i + j*.068, burst*fade(t, .0005), .14 if i != 4 else .073, pan)

    for i in range(60):
        if i % 4 == 0 or (i < 8 and i % 2):
            continue
        ring = i in (14, 22, 30, 38, 42, 50)
        t = time(.22 if ring else .09)
        hat = air(t, 5850, 14600) * np.exp(-(20 if ring else 65)*t)
        hit(drums, i, hat*fade(t, .0008), [.0,.026,.065,.036][i % 4],
            .42 if i % 4 == 2 else -.49, True)

    # Short syncopated bass, plus muted chord upstrokes in the gaps.
    def bass(i, midi, duration):
        t = time(duration/8)
        phi = pitch(midi)*(t + .00046*(1-np.exp(-t/.008)))
        x = tone(phi) + np.exp(-7*t)*(.45*tone(2*phi)+.28*tone(3*phi)+.13*tone(5*phi))
        hit(low, i, np.tanh(1.38*x)*np.exp(-1.4*t)*fade(t, .004, .025), .39, shuffle=True)

    for bar, root in enumerate((33, 38, 29, 33)):
        for at, interval, length in ((0,0,2.7),(3,12,.84),(6,0,1.85),(8,7,1.5),
                                     (10,12,.88),(11,7,.94),(14,0,1.8)):
            if bar == 3 and at >= 10:
                continue
            note = root + interval if bar != 2 or at < 8 else 31 + interval
            bass(bar*16+at, note, length)

    for i, chord in ((2,(55,60,64,71)), (7,(55,60,64,69)), (10,(55,60,64,71)),
                     (15,(54,60,64,69)), (18,(54,60,64,69)), (23,(54,60,64,69)),
                     (26,(54,60,64,69)), (29,(54,60,64,69)), (34,(53,60,64,69)),
                     (38,(53,60,64,69)), (42,(55,59,62,64)), (45,(55,59,62,64)),
                     (50,(55,60,64,69)), (54,(55,60,64,71)), (58,(55,60,64,69))):
        for k, note in enumerate(chord):
            t = time(.19)
            phi = pitch(note)*t
            x = tone(phi) + .5*tone(2*phi) + .28*tone(3*phi) + .13*tone(6*phi)
            hit(keys, i+k*.019, x*fade(t, .002)*np.exp(-14*t), .092, (-1)**k*.47, True)

    # Elastic brass hook. Each chirp starts below pitch and pops into tune.
    def pop(i, midi, length, pan, gain=.31, slide=0):
        t = time(length / 8)
        glide = np.clip((t/t[-1] - .42)/.58,0,1)**2
        hz = pitch(midi + slide*glide - 1.6*np.exp(-t/.011) + .11*tone(t*6))
        phi = np.cumsum(hz)/RATE
        cut = np.exp(-8*t)
        x = tone(phi) + (.35+.29*cut)*tone(2*phi) + .32*cut*tone(3*phi)
        x += .18*cut*tone(5*phi) + .10*cut*tone(6*phi)
        x = np.tanh(x*1.35)*(.33+.67*np.exp(-6*t))
        hit(solo, i, x*fade(t, .003, .035), gain, pan, True)

    # Frames 1, 13 and 25. Leave the clap at frame 37 exposed.
    for i, n, pan in ((0,69,-.72),(4,72,0),(8,76,.72)):
        pop(i,n,2.36,pan)
    pop(11,79,.94,.46,.21)
    pop(14,76,.90,0,.23)
    pop(15,72,.78,-.38,.20)

    # Wink, kiss and a tumbling answer.
    pop(16,69,2.04,-.72)
    pop(19,81,.74,-.64,.16)
    pop(20,72,2.76,0,.31,4)
    pop(24,76,2.88,.72,.32,-5)
    for i, n in enumerate((79,76,72,69)):
        pop(28+i,n,.83,.64-i*.40,.22)

    # Three voices swell together, then sweep across the stereo field.
    for at, chord in ((32,(69,72,76)),(40,(67,71,74))):
        t = time(.919)
        u = t/t[-1]
        for j, n in enumerate(chord):
            hz = pitch(n + .20*tone(u) - 1.3*np.exp(-t/.041))
            phi = np.cumsum(hz)/RATE
            ribbon = tone(phi) + .39*tone(2*phi) + .21*tone(3*phi)
            level = .52 + .37*tone(.25+u) + .35*u
            hit(keys, at, ribbon*fade(t,.024,.11)*level,.095,(j-1)*.68)
    for i,n in enumerate((69,72,76,81,79,76,74,71)):
        pop(32+2*i,n,1.69,.64*np.sin(i*np.pi/4),.24)
    t = time(.62)
    hit(keys, 43, air(t, 2200, 9500)*fade(t,.59,.055), .057)

    # Paired laugh accents. The dry final hit at frame 181 cuts the music.
    for i, note, pan in ((48,76,-.64),(52,72,0),(56,69,.64)):
        pop(i,note,1.36,pan,.31,-1)
        pop(i+1.5,note,1.07,pan,.24,-2)
    t = time(.15)
    hit(drums, 60, (tone(t*435)+.5*tone(t*647))*fade(t)*np.exp(-32*t), .24)

    # Reflections, crossed echo, gentle sidechain and a short rest at the loop edge.
    wet = np.zeros_like(solo)
    for delay, level in ((.017,.086),(.031,.065),(.048,.042),(.079,.031),(.1875,.105),(.375,.054)):
        d = round(delay*RATE)
        wet[d:] += level*(solo[:-d,::-1] + keys[:-d,::-1]*.55)
    clock = np.arange(N) / RATE
    beat = clock % .5
    # Ease down over the last 5 ms so a held note can cross a kick smoothly.
    duck = (1 - .61*np.maximum(np.exp(-beat/.074), np.clip((beat-.495)/.005,0,1)))[:,None]
    stop = np.clip((7.50-clock)/.055,0,1)[:,None]
    mix = drums + stop*(low*duck + keys*duck + (solo+wet)*(.68+.32*duck))
    mix *= fade(clock, .0005, .23)[:,None]
    master = np.tanh(mix*1.01)
    master *= .855/np.max(np.abs(master))
    dither = rng.random(master.shape) - rng.random(master.shape)
    pcm = np.rint(master*32767+dither).astype('<i2')
    pcm[[0,-1]] = 0
    return pcm


def write_score(path=OUT):
    pcm = render()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as f:
        f.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        f.writeframes(pcm.tobytes())
    print(f'{path}  {len(pcm)} stereo frames at {RATE} Hz')


if __name__ == '__main__':
    write_score()
