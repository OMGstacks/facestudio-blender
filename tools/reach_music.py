"""Screen Reach • six bars of original instrumental music and sound design.

Run with Python + NumPy, or blender -b --factory-startup -P tools/reach_music.py.
The clock starts on Blender frame 1. A sixteenth is 3 frames or 6,000 samples.
Set the pinch on frame 169 and let the palm cover the lens on frame 283.
"""
from pathlib import Path
import wave
import numpy as np


RATE = 48_000
N = 12 * RATE
STEP = RATE // 8
OUT = Path(__file__).resolve().parents[1] / "audio" / "ScreenReach-120.wav"


def sine(cycles):
    return np.sin(2 * np.pi * cycles)


def pitch(note):
    return 440 * 2.0 ** ((note - 69) / 12.)


def seconds(length):
    return np.arange(round(length * RATE)) / RATE


def ramp(t, attack=.001, release=.01):
    return sine(.25 * np.minimum(1, np.minimum(t / attack, (t[-1] - t) / release))) ** 2


def render():
    # Never quantize the two contact sounds to swing. Give the pocket to the
    # players in between beats. Keep the stereo effects separate from the band.
    random = np.random.default_rng(460120)
    drum, bass, rhythm, lead, air, contact = np.zeros((6, N, 2))
    clock = seconds(12)
    duck = np.ones(N)

    def put(bus, at, mono, level, pan=0, swing=False):
        shuffle = .096 if swing and at % 2 == 1 else 0
        i = round((at + shuffle) * STEP)
        if np.ndim(pan):
            gain = np.sqrt(np.column_stack((1 - pan, 1 + pan)))
        else:
            gain = np.sqrt([1 - pan, 1 + pan])
        bus[i:i + len(mono)] += gain * mono[:, None] * level

    def hiss(t, low, high):
        bins = np.fft.rfftfreq(len(t), 1 / RATE)
        spectrum = np.fft.rfft(random.normal(size=len(t)))
        spectrum *= np.exp(-(bins / high)**4) * (1 - np.exp(-(bins / low)**4))
        y = np.fft.irfft(spectrum, n=len(t))
        return y / y.std()

    # Rubber kick with a short mallet, plus a separate envelope to dip the bass.
    def kick(at, level=1.):
        t = seconds(.310)
        body = sine(50*t + 3.09*(1-np.exp(-t/.022)) + .18*(1-np.exp(-t/.0012)))
        body = np.tanh(1.32*body) * np.exp(-11.5*t)
        body += .21 * hiss(t, 1300, 5300)*np.exp(-480*t)
        put(drum, at, body*ramp(t, .0003, .035), .81*level)
        start = max(0, at*STEP - 240)
        d = clock[start:at*STEP + 9500] - at/8
        dip = np.exp(-np.maximum(0, d)/.086) * np.clip(1 + d/.005, 0, 1)
        duck[start:start + len(dip)] *= 1 - level*.72*dip

    for bar, accents in enumerate(((0,6,10), (0,4,7,8,10,14), (0,4,8,11,12),
                                    (0,3), (0,4,6,8,11,12,14), (0,4,7,8,10))):
        for at in accents:
            kick(bar*16 + at, 1 if at % 8 == 0 else (.85 if at % 4 == 0 else .59))

    def snap(at, level):
        t = seconds(.17)
        body = (sine(185*t+.55*(1-np.exp(-t/.012))) + .42*sine(327*t))*np.exp(-34*t)
        put(drum, at, body*ramp(t), .34*level)
        for dt, pan, decay in ((.0, -.13, 75),(.075,.39,115),(.14,-.38,20)):
            t = seconds(.24 if decay == 20 else .036)
            crack = hiss(t, 970, 10_500)*np.exp(-t*decay)
            put(drum, at+dt, crack*ramp(t,.0004), level*(.135 if decay==20 else .157), pan)

    for at in (4,12,20,28,36,44,52,68,76,84,92):
        snap(at, .63 if at < 16 else 1.)

    for at in list(range(52)) + list(range(64,91)):
        if at % 4 == 0 or (at < 16 and at % 2):
            continue
        open_hat = at in (14,22,30,38,46,66,74,78,86)
        t = seconds(.17 if open_hat else .072)
        signal = hiss(t, 5500, 14200)*np.exp(-(18 if open_hat else 62)*t)
        put(drum, at, signal*ramp(t,.0006,.018), (0,.023,.065,.038)[at % 4],
            -.43 if at % 2 else .43, True)

    # Palm-muted electric bass. Most notes sit in the spaces around the kick.
    def fret(at, note, ticks, accent=1, slide=0):
        t = seconds(ticks / 8)
        bend = .81*np.exp(-t/.013) + slide*np.clip((t/t[-1]-.53)/.47, 0, 1)**2
        p = np.cumsum(pitch(note + bend))/RATE
        string = sine(p)+.54*sine(2*p)+np.exp(-12*t)*(.43*sine(3*p)+.17*sine(4*p)+.09*sine(8*p))
        body = np.tanh(string * 1.4)*np.exp(-1.6*t)
        finger = .21*hiss(t,850,2800)*np.exp(-130*t)
        put(bass, at, (body+finger)*ramp(t,.0025,.024), .396*accent, swing=True)

    for bar, root in enumerate((38,31,36,33,38,31)):
        for offset, degree, length in ((0,0,2.7), (3,12,.8), (5,10,.82), (6,7,1.83),
                                       (8,0,1.27), (10,0,.82), (11,12,.83), (13,7,.83)):
            if bar == 0 and offset in (3,5,8,11):
                continue
            if (bar == 3 and offset > 3) or (bar == 5 and offset >= 8):
                continue
            if bar == 2 and degree == 10:
                degree = 11
            fret(16*bar + offset, root+degree, length, .76 if offset % 2 else 1.)
    for at, note in ((14,38),(30,31),(46,36),(78,38)):
        fret(at, note, 1.7, slide=-4)
    fret(88,33,1.8)
    fret(90,38,2.1,slide=-9)

    # Dm9, G13, Cmaj9 and A7#9. A pair of slightly detuned, strummed electric
    # keys make the sixteenth-note upstrokes. Leave the ringing top note open.
    d_minor = (53,60,64,69)
    g = (53,59,64,69)
    c = (52,59,62,67)
    dominant = (55,61,64,72)

    def strum(at, chord, dur, level=1):
        t = seconds(dur / 8)
        for k, note in enumerate(chord):
            p = pitch(note)*t
            index = (1.13*np.exp(-12*t) + .15)*sine(2*p)
            tine = sine(p+.15*index)+.38*sine(2*p+.11*index)+.12*sine(3*p)
            tine += .10 * hiss(t, 1200, 5000)*np.exp(-260*t)
            env = ramp(t, .002, .025)*np.exp(-6*t)
            put(rhythm, at+k*.033, tine*env, .094*level, .62*(-1)**k)
            put(rhythm, at+.10+k*.031, sine(p*1.004)*env, .046*level, -.69*(-1)**k)

    for at, chord in enumerate((d_minor,g,c,dominant,d_minor,g)):
        for offset in ((2,10,15), (2,5,9,12,15), (2,7,10,14), (0,4), (2,5,9,12,15), (2,5))[at]:
            strum(16*at + offset, chord, 1.94 if offset in (2,10) else 1.06,
                  .91 if offset % 2 else 1.13)
    strum(88,dominant,1.6)
    strum(90,d_minor,2.2)

    # The face has a compact, rounded synth voice with a little pitch scoop.
    def voice(at, note, dur, pan, level=.29, bend=0, brass=False):
        t = seconds(dur / 8)
        glide = (.12*sine(6.05*t) - 1.7*np.exp(-t/.014)
                 + bend*np.clip((t/t[-1]-.36)/.64,0,1)**2)
        p = np.cumsum(pitch(note+glide))/RATE
        amount = np.exp(-7*t)
        x = sine(p)+(.22+.27*amount)*sine(2*p) + .19*amount*sine(4*p)
        if brass:
            x += .28*sine(3*p) + .19*amount*sine(5*p) + .13*amount*sine(6*p)
        x = np.tanh(1.49*x) * (.43+.57*amount)
        put(lead, at, x*ramp(t,.005,.03), level, 1.5*pan, True)

    # Lean and question. The opening figure returns as a confident point.
    voice(0,74,2.8,-.1)
    voice(3,69,.77,.19,.19)
    voice(6,72,3.5,.16,.266,2)
    voice(11,69,.83,-.24,.21)
    voice(12,65,1.91,-.15,.23)
    voice(15,67,.74,.13,.24)
    voice(16,71,2.2,-.36,.305,0,True)
    voice(19,74,.78,-.18,.22,0,True)
    voice(20,76,2.5,0,.34,-.85,True)
    voice(24,74,1.02,.07,.30,0,True)
    voice(26,71,1.81,0,.27,0,True)
    voice(30,69,1.8,-.31,.26,-2)

    # Five mallet attacks widen the stereo image as the fingers uncurl.
    for j, note in enumerate((60,64,67,71,74)):
        t = seconds(.765)
        p = pitch(note)*t
        strike = sine(p) + .58*sine(2*p)*np.exp(-9*t) + .38*sine(4.02*p)*np.exp(-20*t)
        strike += .22*sine(7.16*p)*np.exp(-23*t)
        put(lead, 32+j*2, strike*ramp(t,.001,.09)*np.exp(-4.1*t), .257, -.84+j*.42)
    for at, note in ((42,79),(44,76),(46,74),(48,73)):
        voice(at,note,1.71 if at<48 else 3.5,.12,.238,0,True)

    # Pressure rises into the pinch. The room goes quiet for the pop.
    def rush(at, end, gain, start_pan):
        t = seconds((end-at)/8)
        u = t/t[-1]
        soft = hiss(t, 195, 1250)
        bright = hiss(t, 1600, 6800)
        whoosh = ((1-u)*soft+u*bright)*u**1.75
        put(air, at, whoosh*ramp(t, .06, .024), gain, start_pan*(1-u))
    rush(36,41,.051,-.43)
    rush(50,56,.114,-.27)
    t = seconds(.47)
    u = t/t[-1]
    phi = np.cumsum(pitch(60+13*(u**1.35)))/RATE
    put(air,52, (sine(phi)+.17*sine(2*phi))*ramp(t,.44,.035),.152,0)

    # Pinch at precisely 7 s. A dry two-part click and a hollow rising pop.
    t = seconds(.14)
    x = sine(785*t-4.07*(1-np.exp(-t/.0082))) + .24*sine(1355*t)
    pop = x*np.exp(-44*t)+.59*hiss(t,2000,8800)*np.exp(-387*t)
    put(contact,56,pop*ramp(t,.00012),.83)
    put(contact,56.08,hiss(t,1150,9500)*np.exp(-154*t)*ramp(t,.00025),.29,.15)
    put(contact,57.5,pop*ramp(t,.0001),.067,.67)
    put(contact,59,pop*ramp(t,.0001),.031,-.65)
    rush(61,64,.078,.52)

    # Release and shoulder bounce. Short pairs trade with the backbeat.
    for j, note in enumerate((74,77,76,72)):
        pan = .31*(-1)**j
        voice(64+j*4, note, 1.3, pan,.3,-1.1,True)
        voice(65.5+j*4, note, 1.43, pan,.235,-2.4,True)
    voice(80,71,1.87,-.28,.28,0,True)
    voice(82,74,1.71,-.23,.29,0,True)
    voice(84,76,2.86,-.14,.31,-1,True)
    voice(87,72,.74,0,.23)
    voice(88,73,1.58,0,.239)
    voice(90,74,2.77,0,.29,-12)
    rush(86,94,.136,-.68)

    # Palm covers the lens at exactly 11.75 s. Keep enough low midrange for
    # the impact to register on a small speaker, leaving silence at the end.
    t = seconds(.234)
    p = 68*t + 2.67*(1-np.exp(-t/.019))
    palm = .8*sine(p)+.3*sine(1.79*p)+.36*hiss(t,150,940)*np.exp(-51*t)
    put(contact,94,palm*ramp(t,.00055,.067)*np.exp(-18*t),.805)
    end_of_palm = 94*STEP + len(t)

    # Stereo reflections on keys and lead. Cut their tail before the two hits.
    wet = np.zeros_like(lead)
    for sec, amt in ((.012,.088),(.024,.052),(.045,.049),(.077,.036),
                     (.102,.024),(.1875,.118),(.375,.065),(.5625,.031)):
        d = round(sec*RATE)
        wet[d:] += amt*(lead[:-d,::-1]+.56*rhythm[:-d,::-1])
    # Short asymmetric reflections add width without moving the bass or impacts.
    for side, age in enumerate((.014, .021)):
        d = round(age*RATE)
        wet[d:,side] += .116*(lead[:-d,1-side]+rhythm[:-d,1-side])
    band = drum + bass*duck[:,None] + (rhythm+lead+wet)*(.746+.254*duck[:,None])
    gate = np.clip((7-clock)/.19,0,1)+np.clip((clock-7.995)/.005,0,1)
    gate *= np.clip((11.75-clock)/.16,0,1)
    mix = band*gate[:,None] + air + contact
    master = np.tanh(1.07*mix)
    master *= .812/np.max(abs(master))
    dither = random.random(master.shape)-random.random(master.shape)
    pcm = np.rint(32767*master+dither).astype('<i2')
    pcm[0] = 0
    pcm[end_of_palm:] = 0
    return pcm


def write(path=OUT):
    pcm = render()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','not compressed'))
        out.writeframes(pcm.tobytes())
    print(path, len(pcm), "stereo frames at", RATE, "Hz")


if __name__ == '__main__':
    write()
