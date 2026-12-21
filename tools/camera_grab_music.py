"""Camera Grab • five bars of original stereo synthesis, 120 BPM at 24 fps.

Run with Python + NumPy or Blender's Python. Clock 0 is animation frame 1.
A sixteenth note lasts 3 frames. Only the groove is swung. All Foley stays
locked to the picture, including a single glass tap at 8.50 s (frame 205).
"""
from pathlib import Path
import wave

import numpy as np

RATE = 48000
LENGTH = 10 * RATE
TICK = RATE // 8
OUT = Path(__file__).resolve().parents[1] / 'audio' / 'CameraGrab-120.wav'


def hz(note):
    return 440. * np.exp2((note-69.)/12.)


def wave_at(p):
    return np.sin(p * 2*np.pi)


def times(duration):
    return np.arange(round(duration * RATE)) / RATE


def edge(t, attack=.002, decay=.012):
    rise = np.minimum(t/attack, (t[-1]-t)/decay)
    return wave_at(.25 * np.minimum(1., rise))**2


def render():
    rng = np.random.default_rng(5205120)
    drums, low, piano, melody, air, foley = np.zeros((6, LENGTH, 2))
    clock = times(10.)
    sidechain = np.ones(LENGTH)

    def place(target, step, sound, gain, pan=0., swing=False):
        offset = .119 if swing and step % 2 == 1 else 0.
        start = round(TICK*(step+offset))
        assert 0 <= start and start+len(sound) <= LENGTH
        lr = np.asarray([1-pan, 1+pan]).T
        target[start:start+len(sound)] += gain * sound[:, None]*np.sqrt(lr)

    def noise(t, lo, hi):
        bins = np.fft.rfftfreq(len(t), 1/RATE)
        shape = (1-np.exp(-(bins/lo)**6))*np.exp(-(bins/hi)**4)
        w = np.fft.irfft(shape*np.fft.rfft(rng.standard_normal(len(t))), n=len(t))
        return w/np.std(w)

    # Broken kick pattern and a high, loose wood snare. The brushed cymbals
    # alternate around center so the two foreground clicks stay easy to hear.
    def kick(step, gain=1.):
        t = times(.32)
        p = 48*t + 3.75*(1-np.exp(-t/.018)) + .19*(1-np.exp(-t/.0014))
        skin = .19*noise(t, 1100, 6000)*np.exp(-390*t)
        core = np.tanh(1.44*wave_at(p) + .22*wave_at(2*p))*np.exp(-11.4*t)
        place(drums, step, (core+skin)*edge(t, .0003, .032), .81*gain)
        dt = clock-step/8.
        sidechain[:] *= 1-.68*gain*np.clip(1+dt/.009,0.,1.)*np.exp(-np.maximum(0,dt)/.078)

    def stick(step, level):
        t = times(.128)
        wood = (wave_at(389*t)+.64*wave_at(556*t)+.27*wave_at(920*t))*np.exp(-49*t)
        snap = .78*noise(t, 1450, 9700)*np.exp(-112*t)
        place(drums, step, (wood+snap)*edge(t, .0005), level, -.17, True)

    def snare(step, level):
        t = times(.19)
        head = wave_at(231*t+.72*(1-np.exp(-t/.006)))+.23*wave_at(357*t)
        drum = np.tanh(head*1.3)*np.exp(-25*t)
        place(drums, step, drum*edge(t,.0007), .43*level)
        for dt, pan, length in ((.012,-.44,.014),(.087,.38,.041)):
            shell = noise(t, 1780,11700)*np.exp(-t/length)
            place(drums, step+dt, shell*edge(t,.0006), .173*level, pan)

    for step in (0,6,11,16,22,25,32,38,40,46,48,53,56,59,62,64,72):
        kick(step, .65 if step in (11,25,46,53,59,62) else 1.)
    for step in (4,12,20,36,44,52,60):
        snare(step, .76 if step==4 else 1.)
    for step in (3,9,15,19,23,27,35,39,43,47,51,55,63,66):
        stick(step, .077 if step%4==3 else .12)
    for step in range(67):
        if 28 <= step < 32 or step%4==0 or (step < 8 and step%2):
            continue
        open_hat = step in (6,14,22,34,42,46,58,62)
        t = times(.19 if open_hat else .077)
        stick_noise = noise(t, 6200, 14200)
        bell = sum(wave_at(t*f) for f in (6590,8320,10430))*.115
        hat = (stick_noise+bell)*np.exp(-(16 if open_hat else 79)*t)
        place(drums, step, hat*edge(t,.0008), (0,.025,.064,.032)[step%4],
              .44 if step%2 else -.37, True)

    # Electric bass with a second harmonic to keep the melody legible on phones.
    def bass(step, note, beats, fall=0.):
        t = times(beats/8)
        tail = fall*np.clip((t/t[-1]-.42)/.58,0.,1.)**2
        phase = np.cumsum(hz(note+tail+1.4*np.exp(-t/.009)))/RATE
        pluck = .38*wave_at(3*phase)+.24*wave_at(5*phase)+.17*wave_at(7*phase)
        string = wave_at(phase)+.53*wave_at(2*phase)+pluck*np.exp(-15*t)
        body = np.tanh(1.24*string)*edge(t,.002,.029)*np.exp(-1.27*t)
        place(low, step, body, .409, swing=True)

    # E minor nine, A thirteen, D major nine, G six, B seven, E minor nine.
    for at, root, end in ((0,40,16),(16,33,28),(32,38,48),(48,31,56),(56,35,64)):
        for off, note, length in ((0,0,2.55),(3,7,.73),(5,12,.73),(6,0,1.73),
                                  (9,7,1.74),(11,12,.78),(13,7,.77),(14,0,1.6)):
            if at+off+length > end or (not at and off in (3,5,11)):
                continue
            bass(at+off, root+note, length, -3 if off==14 else 0.)
    bass(64,40,2.93,-4)
    bass(72,40,4.25,-5)

    def rhodes(step, notes, length, level=1.):
        t = times(length/8)
        for j, key in enumerate(notes):
            phase = hz(key)*t
            fm = .22*wave_at(2*phase)*np.exp(-21*t)
            ring = wave_at(phase+fm)+.31*wave_at(2*phase)+.17*wave_at(3.98*phase)*np.exp(-15*t)
            env = (.34+.66*np.exp(-5*t))*edge(t,.003,.041)
            pos = (-1)**j
            place(piano, step+j*.027, ring*env, level*.098, pos*.54)
            place(piano, step+.12+j*.028, wave_at(phase*1.005)*env, level*.037, -pos*.71)

    em, a, d, g, b = (55,59,62,66), (55,59,61,66), (54,57,61,64), (55,59,62,64), (51,57,62,66)
    for bar, chord, hits in ((0,em,(0,6,10,14)),(16,a,(2,5,8,10)),(32,d,(0,3,6,10,14)),
                             (48,g,(2,6)),(56,b,(2,4,6)),(64,em,(0,))):
        for off in hits:
            rhodes(bar+off, chord, 3.9 if not off else 1.48)
    rhodes(72, (55,59,64,66,71), 6.16, .79)

    # Thumb piano and a rounded slide whistle answer each other. The first
    # phrase returns in inversion as the picture straightens out.
    def bell(step, note, pan=0., gain=.29, sustain=.46, swing=True):
        t = times(sustain)
        p = hz(note)*(t+.00014*(1-np.exp(-t/.004)))
        plink = (wave_at(p)+.47*wave_at(2*p)*np.exp(-13*t)
                 + .46*wave_at(3.02*p)*np.exp(-22*t)+.21*wave_at(5.7*p)*np.exp(-36*t))
        place(melody, step, plink*edge(t,.0017,.042)*np.exp(-6*t), gain,pan,swing)

    def slide(step, note, length, end, pan, gain=.236):
        t = times(length/8)
        u = t/t[-1]
        bend = end*(.5-.5*np.cos(np.pi*np.clip(1.85*u-.43,0,1)))
        p = np.cumsum(hz(note+bend-1.95*np.exp(-t/.013)+.12*wave_at(t*5.7)))/RATE
        mouth = np.tanh(1.39*(wave_at(p)+.27*wave_at(2*p)+.11*wave_at(3*p)))
        envelope = edge(t,.011,.036)*(.58+.42*np.exp(-6*t))
        place(melody, step, mouth*envelope, gain,pan)

    for step,note,pan in ((0,76,-.28),(3,71,.12),(6,79,.32),(7,76,-.15),
                          (11,71,.22),(15,74,-.36),(19,69,.16),(22,73,.36),
                          (24,76,.0),(26,81,-.31)):
        bell(step,note,pan)
    slide(8,74,2.6,2,.07)
    slide(12,78,2.52,1,.19,.2)
    slide(16,76,2.7,-3,-.24)
    slide(20,71,1.64,2,.05,.205)

    # The two hands close on opposite edges 250 ms apart. Combine a woody
    # knock with short mechanical rattles and a little low-end contact.
    def clasp(step, pan, tune):
        t = times(.178)
        p = tune*(t+.004*(1-np.exp(-t/.006)))
        palm = (wave_at(p)+.43*wave_at(1.62*p))*np.exp(-33*t)
        rattle = noise(t, 790, 5300)*np.exp(-114*t)
        place(foley,step,(palm+.57*rattle)*edge(t,.00025),.554,pan)
        catch = (wave_at(5.38*p)+.68*noise(t,2130,10400))*np.exp(-166*t)
        place(foley,step+.141,catch*edge(t,.00042),.24,pan*.75)
    clasp(28,-.58,226)
    clasp(30,.58,283)

    # Stereo glissando up to the widest camera lean and back to center.
    for j, note in enumerate((66,69,73,76,81,76,73,69)):
        bell(32+2*j,note,-.63*np.cos(np.pi*j/4),.256)
    for step,note,end,pan in ((32,62,4,-.42),(36,69,4,-.03),(40,76,-3,.42),(44,69,-3,.09)):
        slide(step,note,3.61,end,pan,.182)

    def sweep(start, finish, level, pan=0., peak=.7):
        t = times((finish-start)/8)
        u = t/t[-1]
        shape = np.minimum(u/peak, (1-u)/(1-peak))
        body = noise(t, 260, 1820)
        top = noise(t, 1800, 8950)
        puff = shape**1.8*(.84*body+.81*top*shape)
        place(air, start, puff,level,pan*(1-2*u))

    sweep(22,27.8,.049,-.35,.77)
    sweep(34,44,.045,-.65,.60)

    # Two body shakes. The click and the first transient land on the exact
    # pictures, with pitched voices answering a short burst of shaker grains.
    for index, step in enumerate((50,54)):
        sign = 2*index-1
        t = times(.17)
        grains = noise(t,1620,9700)*np.exp(-18*t)*edge(t,.0005)
        pulse = wave_at(133*t+1.84*(1-np.exp(-t/.011)))*np.exp(-21*t)*edge(t)
        place(foley,step,.32*pulse+.16*grains,.95,.56*sign)
        place(foley,step+.66,grains,.11,-.51*sign)
        sweep(step-1.1,step+1.35,.126,-.8*sign,.45)
    for step,note in ((48,79),(50,76),(52,79),(54,76),(56,75),(58,71)):
        slide(step,note,1.42,-1.56, .22 if step%4 else -.22,.287)
    for step,note,pan in ((60,78,.42),(61,75,.11),(62,71,-.17),(64,76,0)):
        bell(step,note,pan)

    # Tap on the lens, frame 205. A short fingertip sound excites a single
    # resonant pane. The surrounding band drops out to keep the tap clear.
    t = times(.436)
    glass = sum(strength * wave_at(freq*t) * np.exp(-t/tau)
                for freq,strength,tau in ((1318.51,.53,.073),(2134,.29,.042),
                                          (3526,.16,.017),(5107,.093,.013)))
    pad = .76*wave_at(375*t+1.86*(1-np.exp(-t/.006)))*np.exp(-62*t)
    tick = .47*noise(t,1480,9650)*np.exp(-454*t)
    place(foley,68,(glass+pad+tick)*edge(t,.00019),.822)

    # Wink, push the camera away and let a last plucked high note trail off.
    slide(72,79,1.66,4,.1,.234)
    bell(74,83,.17,.18,sustain=.5,swing=False)
    sweep(74,79.2,.162,-.32,.4)
    sweep(74,79.2,.066,.74,.55)

    room = np.zeros_like(piano)
    src = melody + piano*.76
    for delay, gain in ((.021,.094),(.041,.053),(.074,.032),(.1875,.107),(.375,.051)):
        n = round(delay*RATE)
        room[n:] += gain*src[:-n,::-1]
    for side, delay in enumerate((.015,.029)):
        n = round(delay*RATE)
        room[n:,side] += .13*src[:-n,1-side]
    music = drums + low*sidechain[:,None] + (melody+piano+room)*(.72+.28*sidechain[:,None])
    gate = np.clip((3.48-clock)/.12,0,1)+np.clip((clock-3.994)/.006,0,1)
    gate *= np.clip((8.46-clock)/.16,0,1)+np.clip((clock-8.994)/.006,0,1)
    stereo = gate[:,None]*music + air + foley
    master = np.tanh(1.10*stereo)*edge(clock,.0003,.14)[:,None]
    master *= .812 / np.max(np.abs(master))
    dither = rng.random(master.shape)-rng.random(master.shape)
    pcm = np.rint(32767*master+dither).astype('<i2')
    pcm[0] = pcm[-1] = 0
    return pcm


def write_score(path=OUT):
    pcm = render()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as output:
        output.setparams((2,2,RATE,0,'NONE','not compressed'))
        output.writeframes(pcm.tobytes())
    print(path, len(pcm), 'stereo sample frames')


if __name__ == '__main__':
    write_score()
