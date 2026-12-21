"""Render Face Dance, an original four-bar, 120 BPM instrumental loop.

The Face Dance shot runs this automatically inside Blender if the WAV is
missing. Run `python3 tools/beat120.py` in the project folder to regenerate
audio/FaceDance-120.wav. Blender includes NumPy, so no pip install is needed.
"""
from pathlib import Path
import sys
import wave

try:
    import numpy as np
except ModuleNotFoundError as error:
    if error.name != 'numpy' or __name__ != '__main__' or 'bpy' in sys.modules:
        raise
    # An ordinary Python install may lack NumPy. Reuse the launcher and
    # Blender's bundled interpreter instead of installing dependencies.
    import subprocess
    script = Path(__file__).resolve()
    sys.path.insert(0, str(script.parents[1]))
    from run import find_blender
    try:
        binary = find_blender()
    except ValueError as exc:
        raise SystemExit(str(exc))
    raise SystemExit(subprocess.call([
        binary, '--background', '--factory-startup', '--python-exit-code', '1',
        '--python', str(script)
    ]))


RATE = 48000
BEAT = RATE // 2
N = 16 * BEAT
TICK = BEAT // 4                  # One sixteenth, or three frames at 24 fps
TAU = 2 * np.pi
SINE = lambda x: np.sin(TAU * x)
HZ = lambda note: 440 * 2 ** ((note - 69) / 12)


def clock(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def gate(t, attack=.002, release=.015):
    """Short raised-cosine fades without abrupt sample discontinuities."""
    a = np.minimum(1., t / attack)
    r = np.minimum(1., (t[-1] - t) / release)
    return np.sin(np.pi * a / 2)**2 * np.sin(np.pi * r / 2)**2


def integrated(hz):
    return np.cumsum(hz) / RATE


class Track:
    def __init__(self):
        self.rng = np.random.default_rng(12002)
        self.drums, self.bass, self.keys, self.lead, self.room = np.zeros((5, N, 2))

    def noise(self, t, low, high):
        freq = np.fft.rfftfreq(len(t), 1 / RATE)
        y = np.fft.rfft(self.rng.standard_normal(len(t)))
        y *= (1 - np.exp(-(freq / low)**4)) * np.exp(-(freq / high)**6)
        z = np.fft.irfft(y, len(t))
        return z / z.std()

    def play(self, bus, step, sound, level, pan=0, room=0, swing=False):
        # The swing affects only the weak sixteenths. Beat anchors never move.
        delay = .074 if swing and step % 2 == 1 else 0
        start = round((step + delay) * TICK)
        i = (start + np.arange(len(sound))) % N
        stereo = level * sound[:, None] * np.sqrt([1-pan, 1+pan])
        bus[i] += stereo
        if room:
            self.room[i] += stereo * room

    def rhythm(self):
        # Coincident sine body, midrange knock and a short beater tick.
        t = clock(.319)
        p = 46.25*t + 3.4*(1-np.exp(-t/.026)) + .31*(1-np.exp(-t/.0018))
        kick = np.tanh(1.45 * SINE(p) + .16*SINE(2*p+.02)) * np.exp(-t*11.2)
        kick += .12 * self.noise(t, 1500, 7400) * np.exp(-t*390)
        kick *= gate(t, .00032, .06)
        for b in range(16):
            self.play(self.drums, 4*b, kick, .87 if b % 4 == 0 else .77)
            if b % 2:
                # Three staggered stick impacts, clap wash, and a tuned snare.
                t = clock(.21)
                env = .40*np.exp(-26*t)
                for d in [0, .009, .0175]:
                    env += np.where(t >= d, np.exp(-235*(t-d)), 0)
                clap = self.noise(t, 880, 7700)*env
                clap += 1.32 * SINE(183*t + .5*(1-np.exp(-t/.015))) * np.exp(-34*t)
                self.play(self.drums, 4*b, clap*gate(t,.0005), .154, -.035, .48)
            t = clock(.16 if b % 2 else .103)
            hat = self.noise(t, 6200, 13900) * np.exp(-t*(25 if b % 2 else 42))
            self.play(self.drums, 4*b+2, hat*gate(t,.001), .071, .21, .22)
            if b != 15:
                t = clock(.051)
                for x, pan, gain in [(0,-.15,.033), (3,-.48,.044)]:
                    if x == 3 and b % 4 == 0:
                        continue
                    noise = self.noise(t, 4900, 14800)
                    self.play(self.drums, 4*b+x, noise*np.exp(-t*85)*gate(t), gain, pan, swing=True)

        # Resonant offbeat woodblock answers the hats.
        t = clock(.094)
        for i in [3, 9, 15, 19, 21, 30, 35, 39, 46, 54, 55, 61]:
            f = HZ(78 if i % 3 else 73)
            wood = (SINE(f*t) + .55*SINE(2.19*f*t)) * np.exp(-54*t)
            wood += .53*self.noise(t, 1000, 5700) * np.exp(-145*t)
            self.play(self.drums, i, wood*gate(t,.00075), .094, -.35 if i % 3 else .45, .7, True)

    def low_end(self):
        # F# minor, B minor, D major, C# dominant, tonic. Little octave jumps
        # sit in the holes between the four-on-the-floor kick transients.
        notes = [
            (0,30,2.7),(3,42,.78),(6,30,1.58),(9,37,1.22),(11,40,.79),(14,42,1.45),
            (16,35,2.65),(19,47,.76),(22,35,1.7),(25,42,1.1),(27,45,.85),(30,47,1.2),
            (32,38,2.9),(35,50,.8),(38,38,1.63),(40,37,2.3),(43,49,.75),(46,37,1.56),
            (48,37,4.7),(53,49,.79),(55,37,.76),(56,30,2.5),(59,42,.82),(62,30,1.2),
        ]
        for step, midi, length in notes:
            t = clock(length/8)
            p = HZ(midi)*t + .046*(1-np.exp(-t/.012))
            tone = SINE(p) + .5*SINE(2*p-.03) + .22*SINE(3*p)
            tone += np.exp(-t*21) * sum(.70*SINE(n*p+.2)/n for n in range(4,15))
            sound = np.tanh(tone*1.3) * gate(t,.004,.027) * (.84+.16*np.exp(-16*t))
            self.play(self.bass, step, sound, .388 if midi < 42 else .29, swing=True)

    def chords(self):
        # Rootless voicings. Three slightly detuned voices per key.
        fm, bm = [57,61,64,68], [57,62,66,73]
        dm, cs, end = [57,61,66,76], [59,65,68,75], [57,61,66,68]
        harmony = [(0,fm,4.5),(6,fm,1.3),(11,fm,2.8),(16,bm,4.2),(22,bm,1.3),
                   (27,bm,3.1),(32,dm,4.6),(38,dm,1.4),(40,cs,4.6),(46,cs,1.55),
                   (48,[59,65,68,76],7.6),(56,end,4.8),(62,end,1.35)]
        for step, chord, length in harmony:
            t = clock(length/8)
            env = gate(t,.009,.064) * (.31+.69*np.exp(-6*t))
            for k, midi in enumerate(chord):
                for detune, pan in [(-.004,-.68), (0,0), (.004,.68)]:
                    p = HZ(midi)*(1+detune)*t + self.rng.random()
                    key = SINE(p+.095*SINE(p*2)*np.exp(-14*t))
                    key += .28*SINE(p*2) + .19*SINE(p*3) + .12*SINE(p*4)
                    self.play(self.keys, step, env*key, .038, pan, .54, True)

    def melody(self):
        # Brow call, nod and wink reply. Repeat a fourth up for the fish face.
        # The held flutter, eye-roll climb, kiss and final chord follow the poses.
        notes = [
            (0,73,2.25,1),(3,69,.82,.62),(4,76,2.5,1),
            (8,78,1.75,.95),(10,73,1.45,.70),(12,81,2.7,.85),(15,76,.82,.61),
            (16,78,2.3,1),(19,74,.8,.64),(20,81,2.8,.88),
            (24,78,4.8,1),(30,74,1.12,.64),
            (32,69,1.7,.85),(34,73,1.55,.82),(36,76,1.63,.84),(38,78,1.4,.86),
            (40,80,2.55,1),(44,85,1.25,.74),(46,80,1.1,.67),
            (48,88,5.7,.9),(54,80,1.15,.59),(56,78,3.2,.96),
        ]
        for step, midi, length, velocity in notes:
            t = clock(length/8)
            glide = .27*np.exp(-t*66)
            trem = 1.
            if step == 24:
                glide = -.07*t + .022*SINE(t*15)
                trem = .65+.35*SINE(t*15+.25)
            elif step == 48:
                glide = -.22*np.exp(-t*18) + .019*SINE(t*6)
            elif step in (40,44):
                glide = .42*np.exp(-t*34)
            p = integrated(HZ(midi)*(1 + glide))
            # A warm FM tine with a short glassy attack and mellow sustain.
            mod = (.26+1.26*np.exp(-t*27)) * SINE(2.003*p)
            if step == 24:
                mod += .75*SINE(t*15)*SINE(1.003*p)
            lead = np.sin(TAU*p+mod) + .35*SINE(.5*p) + .15*SINE(3*p)
            decay = 2.2 if step in (24,48) else 8.2
            env = gate(t,.0027,.026) * (.73*np.exp(-decay*t)+.27*np.exp(-t*24)) * trem
            self.play(self.lead, step, lead*env, velocity*.205, .10 if step%8 else -.10, .63, True)

        # A soft breath of filtered noise before the final accent, entirely synthetic.
        t = clock(.73)
        rise = self.noise(t,3300,11000)*gate(t,.65,.035)
        self.play(self.keys, 42, rise, .036, .24)

    def mix(self):
        self.rhythm()
        self.low_end()
        self.chords()
        self.melody()
        # Short room reflections and a crossed dotted-eighth echo wrap at bar four.
        echo = np.zeros_like(self.room)
        for k, delay in enumerate([.019, .029, .043, .061, .082, .109, .153, .217, .376, .751]):
            tap = np.roll(self.room, round(delay*RATE), axis=0)
            gain = [.10,.11,.10,.075,.065,.048,.04,.034,.28,.11][k]
            echo += gain * (tap if k%2 else tap[:,::-1])
        phase = np.arange(N)[:,None] % BEAT / RATE
        pump = (1-np.exp(-phase*17)) * np.minimum(1, (.5-phase)*92)
        y = (self.drums + self.bass*(.22+.78*pump) + self.keys*(.46+.54*pump)
             + self.lead + echo*(.56+.44*pump))
        f = np.fft.rfftfreq(N, 1/RATE)
        eq = (1-np.exp(-(f/27)**4)) * np.exp(-(f/17900)**12)
        y = np.fft.irfft(np.fft.rfft(y,axis=0)*eq[:,None],n=N,axis=0)
        y = np.tanh(y*1.24)
        y *= .85/np.abs(y).max()
        # Leave the first attack intact and ramp the preceding tail into zero.
        y[-420:] *= np.linspace(1,0,420)[:,None]
        y[:10] *= np.linspace(0,1,10)[:,None]
        y += (self.rng.random(y.shape) - self.rng.random(y.shape))/65536
        return np.rint(y*32767).astype('<i2')


def main():
    path = Path(__file__).resolve().parents[1] / 'audio' / 'FaceDance-120.wav'
    path.parent.mkdir(parents=True, exist_ok=True)
    audio = Track().mix()
    assert audio.shape == (384000,2)
    assert not audio[0].any() and not audio[-1].any()
    with wave.open(str(path), 'wb') as dst:
        dst.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        dst.writeframes(audio.tobytes())
    print(f'Written {path} • 120 BPM • {N/RATE}s • {N} stereo samples')


if __name__ == '__main__':
    main()
