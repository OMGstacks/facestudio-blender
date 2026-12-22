"""Don't Turn Around. Original 120 BPM score, fully procedural, with no samples.

Run python3 tools/dread_music.py with NumPy, or
blender -b --factory-startup -P tools/dread_music.py.
Call write_score(path) to write the same score to another destination.
"""
from pathlib import Path
import wave
import numpy as np


RATE = 48000
BEAT = RATE // 2
STOP = 16 * BEAT
TOTAL = 20 * BEAT
OUT = Path(__file__).resolve().parents[1] / 'audio' / 'DontTurnAround-120.wav'


def clock(s):
    return np.arange(round(s*RATE)) / RATE


def sin(phase):
    return np.sin(2*np.pi*phase)


def envelope(t, attack, release):
    u = np.minimum(np.minimum(t/attack, (t[-1]-t)/release), 1)
    return sin(.25*u)**2


def render():
    rng = np.random.default_rng(7120)
    dry = np.zeros((STOP, 2))
    send = np.zeros(STOP)

    def noise(t, lo, hi):
        f = np.fft.rfftfreq(len(t), 1/RATE)
        band = (1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**6)
        y = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t)))*band, len(t))
        return y/y.std()

    def add(beat, x, level, pan=0, space=.25, delay=0):
        start = round(beat*BEAT + delay*RATE)
        end = min(start+len(x), STOP)
        y = level*x[:end-start]
        dry[start:end] += y[:, None]*np.sqrt([1-pan, 1+pan])
        send[start:end] += y*space

    # Uneasy low D. Slow pitch drift and two adjacent partials beat against it.
    t = clock(8.1)
    swell = .51 + .27*(t/8)**2 + .12*sin(.5*t-.15)
    for freq, pan in ((73.416,-.37), (73.81,.37), (109.77,.54), (155.54,-.54)):
        phase = freq*t + .089*sin(t*.44+pan) + .024*sin(t*4.1)
        bow = sin(phase) + .36*sin(phase*2)+.24*sin(phase*3)+.13*sin(phase*5)
        bow *= 1 + .055*noise(t, 5, 67)
        gain = .068 if freq < 100 else .033
        add(0, bow*swell*envelope(t,.29,.17), gain, pan, .47)
    for pan in (-.82,.82):
        wind = noise(t, 320, 1730) + .19*noise(t, 3900, 8100)
        add(0, wind*(.34+.66*(t/8)**2)*envelope(t,.63,.25), .011, pan, .37)

    # Slow glass tones. Their answer moves down a semitone.
    for beat, hz, pan in ((.5,587.33,-.43),(2,622.25,.15),(6.5,440,.31),
                          (8,415.3,-.53),(11.5,587.33,-.43),(12,622.25,.3)):
        t = clock(2.5)
        glass = sum(a*sin(t*hz*r)*np.exp(-t*r) for r,a in
                    ((1,1),(1.003,.45),(2.73,.37),(4.15,.21)))
        add(beat, glass*envelope(t,.009,.26), .022, pan, .95)

    # The double thump closes in from half-time to a full 120 BPM.
    for beat in (0,2,5,7,8,9,11,12,13):
        power = .135 + .011*beat
        for offset, hz, amp in ((0,52,1),(.30,66,.62)):
            t = clock(.36)
            p = hz*t + 1.27*(1-np.exp(-t/.028))
            thud = sin(p) + .39*sin(2*p) + .085*noise(t,85,336)
            add(beat+offset, thud*np.exp(-13*t)*envelope(t,.006,.025), power*amp, 0, .095)

    # Hard wooden door. The far ear hears a darker, delayed impact.
    for beat, strength in ((4,.56),(10,.82)):
        t = clock(.4)
        wood = np.zeros_like(t)
        for hz, amp, decay in ((154,.31,23),(298,.54,31),(465,.39,42),(749,.29,48),
                               (1218,.20,68),(1753,.17,73),(2854,.091,110)):
            wood += amp*sin(hz*t)*np.exp(-decay*t)
        wood *= envelope(t,.00064,.025)
        tap = noise(t,690,5800)*np.exp(-212*t)*envelope(t,.00036,.01)
        add(beat, wood+.24*tap, strength*.65, 1, .31)
        add(beat, wood+.096*tap, strength*.225, -1, .08, .00052)
        for delay, pan, level in ((.013,.52,.17),(.031,-.7,.124),(.056,.4,.08),(.095,-.2,.05)):
            add(beat, wood, strength*level, pan, .28, delay)

    # Dissonant bowed crescendos draw the eye toward the unseen source.
    for beat, duration, level in ((1,1.48,.018),(5,2.46,.03),(11,1.49,.058)):
        t = clock(duration)
        u = t/duration
        for hz, pan in ((220,-.63),(231,.55),(328,-.3),(349,.48)):
            phi = np.cumsum(hz*(1+.14*u**3+.004*sin(5.2*t+pan)))/RATE
            scrape = sin(phi)+.54*sin(2*phi)+.24*sin(5*phi)+.12*noise(t,1180,5200)
            add(beat, scrape*(.15+.85*u**2)*envelope(t,.33,.064), level, pan, .55)

    # Beat 15. A bass slam and a cluster of sliding high string harmonics.
    t = clock(1.1)
    slam = sin(42*t+3.6*(1-np.exp(-t/.026))) + .35*sin(83*t)
    add(14, slam*np.exp(-3.3*t)*envelope(t,.002,.1), .48, 0, .21)
    add(14, noise(t,150,5500)*np.exp(-18*t)*envelope(t,.0015,.1), .129, 0, .45)
    for j,(hz,pan) in enumerate(((466,-.64),(493,.53),(659,.27),(698,-.3),(932,.78),(988,-.83))):
        climb = 1-.31*np.exp(-t/.045)+.11*t + .014*sin(t*(6+j*.24)+pan)
        phi = np.cumsum(hz*climb)/RATE
        strings = sin(phi)+.43*sin(phi*2.01)+.19*sin(phi*3.03)+.09*noise(t,970,5900)
        add(14, strings*(.62+.38*np.exp(-5*t))*envelope(t,.014,.075), .072, pan, .47)

    # Stereo room response with independent decaying, filtered reflection tails.
    t = clock(1.6)
    for ch in (0,1):
        ir = noise(t, 130, 5150)*np.exp(-4.4*t)*envelope(t,.037,.1)
        ir *= .59 / np.linalg.norm(ir)
        size = 1 << (len(ir)+STOP-1).bit_length()
        dry[:,ch] += np.fft.irfft(np.fft.rfft(send,size)*np.fft.rfft(ir,size),size)[:STOP]

    # The last two seconds remain digital zero, including effects and dither.
    mix = np.tanh(1.53*dry)
    mix *= .67/np.abs(mix).max()
    mix *= envelope(clock(8),.001,.003)[:,None]
    pcm = np.zeros((TOTAL,2), dtype='<i2')
    dither = rng.random(mix.shape) - rng.random(mix.shape)
    pcm[:STOP] = np.rint(32767*mix + dither)
    pcm[STOP-1] = 0
    return pcm


def write_score(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as f:
        f.setparams((2,2,RATE,0,'NONE','not compressed'))
        f.writeframes(render().tobytes())
    return path


if __name__ == '__main__':
    print(write_score(OUT))
