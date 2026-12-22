"""Glow Cave, an original five-bar instrumental score at 120 BPM.

Run python3 tools/cave_music.py with NumPy, or run
blender -b --factory-startup -P tools/cave_music.py.
Every sound is synthesized, including the wings and cavern reflections.
"""
from pathlib import Path
import wave
import numpy as np


OUT = Path(__file__).resolve().parents[1] / 'audio' / 'GlowCave-120.wav'
RATE = 48000
BPM = 120
STEP = RATE*60 // (4*BPM)       # one sixteenth note, three video frames
N = 80*STEP
CUES = {'appear':16, 'touch':32, 'lift':40, 'smile':48, 'flight':64, 'resolve':76}


def sine(cycles):
    return np.sin(2*np.pi*cycles)


def hz(midi):
    return 440*np.exp2((midi-69)/12)


def timebase(duration):
    return np.arange(round(RATE*duration))/RATE


def fade(t, attack=.002, release=.03):
    v = np.minimum(t/attack, (t[-1]-t)/release)
    return sine(.25*np.minimum(v,1))**2


def render():
    rng = np.random.default_rng(810120)
    kit, bass, pad, melody, air, room = np.zeros((6,N,2))
    duck = np.ones(N)
    markers = {}

    def noise(t, low, high):
        f = np.fft.rfftfreq(len(t), 1/RATE)
        filt = (1-np.exp(-(f/low)**4))*np.exp(-(f/high)**6)
        x = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t)))*filt, len(t))
        return x/x.std()

    def play(bus, step, x, gain, pan=0, space=0, cue=None):
        start = round(step*STEP)
        stop = min(start+len(x), N)
        stereo = gain*x[:,None]*np.sqrt(np.array([1-pan,1+pan]).T)
        bus[start:stop] += stereo[:stop-start]
        if space:
            room[start:stop] += space*stereo[:stop-start]
        if cue:
            assert np.abs(stereo[:480]).max() > .0001
            markers[cue] = start

    # Two layers of diffuse moving air and a dark, gently pulsing foundation.
    t = timebase(10)
    for side in (-.82,.82):
        bed = noise(t,170,1050)+.13*noise(t,3300,7100)
        play(air, 0, bed*(.86+.14*sine(.25*t+side))*fade(t,.3,.16), .008, side)
    for step, level in ((0,.24),(8,.25),(12,.15),(16,.33),(20,.25),(24,.32),(27,.19),
                        (32,.14),(38,.19),(40,.33),(44,.28),(48,.34),(52,.29),(55,.18),
                        (56,.34),(60,.27),(64,.31),(70,.20),(76,.31)):
        t = timebase(.34)
        p = 54*t + 1.92*(1-np.exp(-t/.027)) + .20*(1-np.exp(-t/.002))
        kick = np.tanh(1.44*sine(p))+.062*noise(t,1400,5700)*np.exp(-90*t)
        play(kit,step,kick*np.exp(-10*t)*fade(t,.001),level*1.18)
        k = step*STEP
        u = np.arange(max(0,k-290),k+len(t))-k
        duck[k+u] *= 1-level*1.74*np.exp(-np.abs(u)/np.where(u<0,55,4200))

    # Rounded bass opens out from C-sharp minor to E major.
    for step, root, length in ((0,37,16),(16,33,16),(32,40,8),(40,42,4),(44,44,4),
                               (48,33,8),(56,35,8),(64,39,12),(76,40,6)):
        t = timebase(length/8+.025)
        p = t*hz(root)
        wavelet = sine(p)+.28*sine(2*p)+.11*sine(3*p)
        pulse = .78+.22*sine(2*t-.125)
        play(bass,step,wavelet*pulse*fade(t,.024,.061),.163 if step else .14)

    # Slightly detuned, slowly brightening string harmonics.
    voicings = ((0,16,(52,56,59,63)), (16,16,(52,56,59,61)),
                (32,8,(52,56,59,66)), (40,4,(52,57,61,66)), (44,4,(52,56,59,64)),
                (48,8,(52,56,59,61)), (56,4,(54,59,61,64)), (60,4,(54,59,61,63)),
                (64,12,(54,59,63,66)), (76,8,(52,56,59,66,76)))
    for step, length, notes in voicings:
        t = timebase(length/8+.25)
        for j,n in enumerate(notes):
            p = hz(n)*t+.046*sine(t*.85+j*.29)
            a = sine(p)+.50*sine(1.003*p+.2*j)+.27*sine(2*p)+.11*sine(3*p)
            swell = fade(t,.35 if step == 0 else .115,.31)
            play(pad,step,a*swell,.026 if step<40 else .035,(-1)**j*(.68-.09*j),.43)

    # Flecks of percussion give the upbeats a lift while the first landing stays clear.
    for step in (18,22,26,29,30,38,42,45,46,50,53,54,58,61,62):
        t = timebase(.12)
        sh = noise(t,5800,14500)*fade(t,.003)*np.exp(-39*t)
        play(kit,step,sh,.028 if step%2 == 0 else .016,.45*sine(step/8),.23)
    for step in (20,28,44,52,60):
        t = timebase(.19)
        snap = (.32*noise(t,680,8800)+.49*sine(379*t)+.23*sine(872*t))
        play(kit,step,snap*fade(t,.001)*np.exp(-34*t),.146,-.08,.57)

    def bell(step,n,gain,pan,glass=False,cue=None):
        t = timebase(2.3 if glass else .87)
        p = hz(n)*t + .009*sine(t*5.3)
        # Paired modes shimmer slowly on the long glass note.
        if glass:
            modes = ((1,1,2.6),(1.002,.47,2.8),(2,.61,3.3),(2.004,.30,3.2),
                     (2.68,.35,7.4),(4.07,.24,10.3),(5.27,.26,14.3))
        else:
            modes = ((1,1,6.6),(2,.41,12),(3,.16,20),(4.01,.15,24))
        x = sum(a*sine(p*r)*np.exp(-d*t) for r,a,d in modes)
        play(melody,step,x*fade(t,.0018 if glass else .0035),gain,pan,.78,cue)

    # Flutter left to center. An answering figure rises as the hand lifts.
    t = timebase(1.94)
    wings = noise(t,1300,8100)*(.57+.43*sine(11*t-1.65*t*t))
    play(air,16,wings*fade(t,.07,.32),.014,-.88+.41*t,.58)
    phrase = ((0,80,1),(3,83,.72),(4,88,.92),(7,85,.71),
              (8,83,1),(11,80,.72),(12,78,.84),(14,71,.79))
    for i,n,v in phrase:
        bell(16+i,n,.144*v,-.88+.052*i,cue='appear' if i==0 else None)
    # Landing and the smile that follows.
    bell(32,76,.178,-.08,True,'touch')
    for i,n,v in phrase:
        note = 81 if i==0 else n
        bell(40+i,note,.134*v,.26*sine(i/16),
             cue={0:'lift',8:'smile'}.get(i))
        bell(40+i,note-12,.089*v,-.17*sine(i/16))
    for i,n in ((56,78),(59,76),(60,75),(62,71)):
        bell(i,n,.123,-.31+.10*(i-56))

    # Broad wing sweep, then a rippling E major cascade and a final held chord.
    t = timebase(1.35)
    wing = noise(t,430,2300)+.36*noise(t,2700,11000)
    wing *= (.75+.25*sine(t*8+t*t*4))*np.exp(-2.7*t)*fade(t,.042,.19)
    play(air,64,wing,.067,-.24+.99*np.sin(t*2.4),.70,'flight')
    for i,n in enumerate((71,75,78,83,87,90,95,90,87,83,78,75)):
        bell(64+i,n,.104+.014*sine(i/4),.78*sine(i/12))
    bell(76,76,.128,0,True,'resolve')
    bell(76,68,.107,-.48)
    bell(76,71,.098,.48)

    # Crossed early reflections followed by independent, darkening diffuse tails.
    wet = np.zeros_like(room)
    for delay,gain in ((.038,.13),(.083,.089),(.1875,.137),(.375,.106),(.75,.058)):
        k = round(delay*RATE)
        wet[k:] += gain*room[:-k,::-1]
    t = timebase(2.64)
    size = 1 << (N+len(t)-1).bit_length()
    for side in (0,1):
        ir = noise(t,210,2600)+.67*noise(t,2550,7300)*np.exp(-4.4*t)
        ir *= fade(t,.092,.38)*np.exp(-2.24*t)
        ir /= np.linalg.norm(ir)
        source = .66*room[:,side]+.34*room[:,1-side]
        wet[:,side] += .59*np.fft.irfft(np.fft.rfft(ir,size)*np.fft.rfft(source,size),size)[:N]

    assert markers == {name:step*STEP for name,step in CUES.items()}
    band = kit + bass*duck[:,None] + pad*(.53+.47*duck[:,None]) + air + melody + wet
    master = np.tanh(.98*band)*fade(timebase(10),.001,.105)[:,None]
    master *= .68/np.max(np.abs(master))
    dither = rng.random(master.shape)-rng.random(master.shape)
    pcm = np.rint(32767*master+dither).astype('<i2')
    pcm[0] = pcm[-1] = 0
    return pcm


def write_score(path=OUT):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = render()
    assert pcm.shape == (480000,2)
    with wave.open(str(path), 'wb') as f:
        f.setparams((2,2,RATE,0,'NONE','not compressed'))
        f.writeframes(pcm.tobytes())
    return path


if __name__ == '__main__':
    print(write_score())
    for name,step in CUES.items():
        print(f'{name:8s} {step*STEP/RATE:4.2f}s  F{step*3+1:03d}  sample {step*STEP}')
