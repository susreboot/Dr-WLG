"""Make the quiet background sound of each room: assets/audio/ambience/NAME.mp3.

  python make_ambience.py WORK_DIR [name ...]     render every loop, or only those named

Nothing here is a recording: every sound is worked out from how the real thing makes noise (struck
wood and iron ring in a few damped modes, embers snap at power-law intervals, crickets rub out trains
of short pulses, birds sweep a whistle, wind lifts its high bands faster than its low ones).

Each loop is built on a circle. Noise is shaped in the frequency domain at whole cycles per loop,
events that run past the end land at the start, and each room's echo is a circular convolution, so
the last sample leads into the first with no join to hide. All loops last exactly LENGTH seconds.
The files are encoded with a little of the loop's end before it and of its start after it, so the
codec meets no hard edge, and the MP3 gapless tag tells players to trim both. A player that ignores
the tag gets a longer buffer: loop that from DELAY / SR to DELAY / SR + LENGTH seconds.
Needs numpy, soundfile and ffmpeg."""
import os, re, subprocess, sys
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, LENGTH, LEAD = 32000, 32, 1152
DELAY = LEAD + 1105  # samples before the loop in a decoder that ignores the gapless tag
N = SR * LENGTH
T = np.arange(N) / SR
F = np.fft.rfftfreq(N, 1 / SR)
db = lambda x: 10 ** (np.asarray(x, float) / 20)
secs = lambda d: np.arange(int(d * SR)) / SR
rms = lambda x, level: x * db(level) / np.sqrt(np.mean(x ** 2) + 1e-20)
peak = lambda x, level: x * db(level) / (np.abs(x).max() + 1e-12)


# ---- Spectra, noise and movement ---------------------------------------------------------------
def curve(*points):
    """Gain over frequency from (Hz, dB) points, joined by straight lines on a log scale."""
    hz, level = zip(*points)
    return lambda f: db(np.interp(np.log2(np.maximum(f, 1)), np.log2(hz), level)) * (f > 0)


def shape(x, gain):
    """Zero-phase circular filter of a full-length signal, mono or stereo."""
    return np.fft.irfft((np.fft.rfft(x, axis=0).T * gain(F)).T, N, axis=0)


def hiss(rng, gain):
    x = np.fft.irfft((rng.normal(size=F.size) + 1j * rng.normal(size=F.size)) * gain(F), N)
    return x / x.std()


def field(rng, gain, apart=.2):
    """Stereo noise as two ears hear it from all around: alike in the bass, unlike in the treble."""
    c = np.sinc(2 * F * apart / 343)
    mid = hiss(rng, lambda f: gain(f) * np.sqrt((1 + c) / 2))
    side = hiss(rng, lambda f: gain(f) * np.sqrt((1 - c) / 2))
    ratio = np.sqrt(np.sum(gain(F) ** 2 * (1 - c)) / np.sum(gain(F) ** 2 * (1 + c)))
    return np.stack([mid + ratio * side, mid - ratio * side], 1)


def drift(rng, hz):
    """Slow wander about zero with a spread near one, its extremes gently held in."""
    return 1.7 * np.tanh(hiss(rng, lambda f: np.exp(-(f / hz) ** 2) * (f > 0)) / 1.5)


def gusts(rng, depth=.5):
    return np.exp(depth * drift(rng, .11) + .35 * depth * drift(rng, .4) + .15 * depth * drift(rng, 1.5))


def wind(rng, gain, g, low=.8, high=1.7):
    """Moving air. Each half octave follows the gust g with its own power, the treble most."""
    out, centres = np.zeros((N, 2)), 45 * 2 ** (np.arange(17) / 2)
    for i, hz in enumerate(centres):
        band = lambda f: np.cos(np.pi / 2 * np.clip(np.abs(np.log2(np.maximum(f, 1) / hz)) * 2, 0, 1)) * gain(f)
        level = np.sqrt(np.sum(band(F) ** 2))
        out += field(rng, band) * level * (np.roll(g, int(rng.uniform(0, 1.1) * SR)) ** (low + (high - low) * i / 16))[:, None]
    return out


# ---- Placing sounds in a room ------------------------------------------------------------------
def put(bus, x, at, pan=0., gain=1.):
    """Add mono x at a time (wrapping round the loop), pan -1..1, with the far ear a little later."""
    i = int(round(at * SR)) + np.arange(len(x))
    late = int(abs(pan) * .0005 * SR)
    angle = (pan + 1) * np.pi / 4
    for ear, g in ((0, np.cos(angle)), (1, np.sin(angle))):
        np.add.at(bus[:, ear], (i + (late if (ear == 0) == (pan > 0) else 0)) % N, x * gain * g * 1.414)


stage = lambda: np.zeros((N, 2))


def echo(rng, x, rt, size, bright=1.):
    """Echo of a room: rt is (bass, middle, treble) seconds to fall 60 dB, size its span in metres."""
    n = int(min(max(rt) * 1.3, LENGTH * .5) * SR)
    t, f, ir = np.arange(n) / SR, np.fft.rfftfreq(n, 1 / SR), np.zeros((n, 2))
    first = size / 343
    for i, hz in enumerate(63 * 2. ** np.arange(8)):
        band = np.cos(np.pi / 2 * np.clip(np.abs(np.log2(np.maximum(f, 1) / hz)), 0, 1))
        fall = np.interp(np.log2(hz), np.log2([125, 1000, 6000]), rt)
        common = rng.normal(size=n)
        for ear in (0, 1):
            alike = np.clip(1.1 - i * .2, 0, 1)
            w = common * np.sqrt(alike) + rng.normal(size=n) * np.sqrt(1 - alike)
            w = np.fft.irfft(np.fft.rfft(w) * band, n)
            ir[:, ear] += w * np.exp(-6.91 * t / fall) * (1 if hz < 2000 else bright)
    ir *= np.clip((t - first * .5) / first, 0, 1)[:, None] ** .7  # density builds after the first bounce
    for _ in range(14):  # the first few separate reflections
        at = int(first * rng.uniform(.4, 2.6) * SR)
        ir[at:at + 12] += (np.hanning(12) * rng.choice([-1, 1]) * 2.2 * np.exp(-3 * at / SR / rt[1]))[:, None] * rng.uniform(.3, 1, 2)
    ir *= np.clip((n - np.arange(n)) / (.05 * SR), 0, 1)[:, None]
    ir /= np.sqrt(np.sum(ir ** 2) / 2)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(ir, N, axis=0), N, axis=0)


# ---- Struck and rubbed things ------------------------------------------------------------------
def ring(modes, dur, rng=None, vary=0.):
    """Sum of damped modes [(Hz, seconds to fall to 1/e, level), ...]."""
    t, x = secs(dur), 0
    for hz, tau, a in modes:
        a = a * (1 + vary * rng.normal()) if rng else a
        x = x + a * np.exp(-t / tau) * np.sin(2 * np.pi * hz * t)
    return x * np.minimum(1, (dur - t) / (dur * .1))


def snap(rng, tau, dur=.03):
    t = secs(dur)
    return rng.normal(size=t.size) * np.exp(-t / tau)


def longcase(rng, tock):
    """One beat of a tall clock: a tooth drops on the pallet, the works ring, the oak case answers."""
    k = .93 if tock else 1.
    steel = [(1830 * k, .009, .30), (2710 * k, .007, .34), (3920 * k, .005, .22), (5230 * k, .0035, .12)]
    case = [(118, .055, .42), (187 * k, .045, .55), (296 * k, .032, .60), (433 * k, .022, .55), (742 * k, .013, .45), (1130 * k, .009, .4)]
    x = ring(steel + case, .3, rng, .07)
    x[:int(.03 * SR)] += .16 * snap(rng, .0012)
    second = ring(steel + case[2:], .2, rng, .1) * (.22 if tock else .3)  # the wheel's small recoil
    at = int((.021 if tock else .026) * SR)
    x[at:at + second.size] += second
    return x * (.86 if tock else 1.) * (1 + .03 * rng.normal())


def creak(rng, dur, slow, fast, body=1.):
    """Wood slipping on wood: a run of tiny slips, their rate rising and sagging, heard through the board."""
    x, t = np.zeros(int((dur + .25) * SR)), 0.
    wander = 1.
    while t < dur:
        u = t / dur
        wander = np.clip(wander * np.exp(.10 * rng.normal()), .7, 1.4)
        if rng.random() > .08:
            x[int(t * SR)] += np.sin(np.pi * u) ** .8 * rng.uniform(.35, 1) * (1 - .4 * u)
        t += 1 / ((slow + (fast - slow) * np.sin(np.pi * min(1, u * 1.15)) ** 1.5) * wander)
    board = ring([(h * body * rng.uniform(.95, 1.05), tau, a) for h, tau, a in
                  ((172, .012, .5), (311, .009, .8), (524, .0065, 1), (873, .0042, .8), (1390, .0027, .5), (2240, .0018, .25))], .09)
    return np.convolve(x, board)[:x.size]


def iron(rng):
    """A tick of stove iron as it warms or cools."""
    f = rng.uniform(850, 1500)
    x = ring([(f * r, .03 / r ** .8, a * rng.uniform(.5, 1)) for r, a in ((1, 1), (1.59, .8), (2.31, .6), (2.92, .5), (3.7, .3), (4.6, .2))], .16)
    x[:int(.01 * SR)] += .3 * snap(rng, .0005, .01)
    return x


def step(rng):
    """A leather heel, then the sole, on stone."""
    x = np.zeros(int(.4 * SR))
    heel = ring([(hz * rng.uniform(.88, 1.14), tau, a) for hz, tau, a in
                 ((96, .020, .9), (210, .010, .7), (520, .0035, .6), (1150, .0016, .5), (2150, .0009, .35))], .2, rng, .2)
    x[:heel.size] += heel
    x[:int(.03 * SR)] += .3 * snap(rng, .0012)
    sole = np.convolve(rng.normal(size=int(.07 * SR)) * np.hanning(int(.07 * SR)), np.hanning(9) / 4.5, 'same') * .08
    at = int(rng.uniform(.09, .13) * SR)
    x[at:at + sole.size] += sole
    x[at:at + heel.size] += .25 * heel
    return x * rng.uniform(.75, 1)


def door(rng):
    """A heavy door closing far off: latch, then the leaf against its frame, then a settling rattle."""
    x = np.zeros(int(1.2 * SR))
    boom = ring([(58, .11, 1), (83, .09, .9), (127, .06, .7), (214, .035, .5), (365, .02, .3)], .7, rng, .1)
    latch = ring([(780, .012, .5), (1430, .009, .5), (2380, .006, .4)], .1, rng, .1)
    for at, s, g in ((0, latch, .35), (.045, boom, 1), (.075, latch, .5), (.19, latch, .16), (.23, boom, .12)):
        i = int(at * SR); x[i:i + s.size] += s * g
    return x


def page(rng):
    """A page lifted, swept over and laid down: many small crinkles over a soft rush."""
    dur = rng.uniform(.75, 1.0)
    t, u = secs(dur), np.linspace(0, 1, int(dur * SR))
    density = .5 * np.exp(-((u - .18) / .1) ** 2) + np.exp(-((u - .6) / .13) ** 2) + .25 * np.exp(-((u - .85) / .06) ** 2)
    n = rng.normal(size=t.size)
    air = np.convolve(n, np.hanning(24) / 12, 'same') * density * .35 + (n - np.convolve(n, np.ones(6) / 6, 'same')) * density ** 2 * .10
    crinkle = (rng.random(t.size) < density * 260 / SR) * rng.normal(size=t.size) * rng.pareto(2.5, t.size).clip(.1, 1.6)
    x = air + np.convolve(crinkle, ring([(1700, .0012, 1), (3100, .0009, .9), (5200, .0006, .5)], .012), 'same') * .8
    lay = ring([(140, .018, 1), (260, .012, .7)], .1) * .25
    at = int(.84 * dur * SR)
    n = min(lay.size, x.size - at); x[at:at + n] += lay[:n]
    return x * np.minimum(1, np.minimum(t, dur - t) / .03)


# ---- Fire and water ----------------------------------------------------------------------------
def spread(rng, mean, tail=1.4, low=.12):
    """Times round the loop with power-law gaps, so events come in flurries and lulls."""
    n = int(LENGTH / mean)
    gaps = low * mean + (rng.pareto(tail, n) * mean * .5).clip(0, mean * 12)
    return (np.cumsum(gaps) / gaps.sum() * LENGTH + rng.uniform(0, LENGTH)) % LENGTH


def fire(rng, murmur, crackle, every=.12, pan=0., width=.25, dull=1.):
    """Flames murmuring (level in dB) and embers snapping (peak in dB)."""
    flutter = np.exp(.35 * drift(rng, 5) + .28 * drift(rng, .5))
    out = field(rng, curve((30, -20), (60, 0), (140, 0), (320, -10), (900, -27), (3000, -42), (9000, -54), (16000, -66))) * flutter[:, None]
    out = rms(out, murmur)
    bus = stage()
    for at in spread(rng, every):
        size = min(rng.pareto(1.5) + .25, 14)
        if size > 4: tau, f = rng.uniform(.0012, .003), rng.uniform(500, 1500)
        else: tau, f = rng.uniform(.0002, .0011), rng.uniform(1200, 5200)
        x = .5 * ring([(f, tau * 2.2, 1), (f * rng.uniform(1.4, 1.9), tau * 1.5, .7), (f * rng.uniform(2.2, 2.9), tau, .4)], .03)
        x = x + .5 * snap(rng, tau)
        if size > 5: x = np.concatenate([x, np.zeros(int(.05 * SR))]) + .6 * ring([(rng.uniform(170, 330), .012, 1)], .08)[:int(.03 * SR) + int(.05 * SR)]
        put(bus, x, at, pan + rng.uniform(-width, width), size ** .8)
        if size > 3:  # sparks that follow a bigger snap
            for _ in range(rng.integers(2, 7)):
                put(bus, snap(rng, rng.uniform(.0002, .0007), .008), at + rng.exponential(.07), pan + rng.uniform(-width, width), rng.uniform(.1, .5))
    bus = shape(bus, curve((80, -12), (300, 0), (2500, 0), (6000, -5 * dull), (12000, -14 * dull)))
    return out + peak(bus, crackle)


def creek(rng, level):
    """Bubbles of many sizes, each a small ringing note that rises as it nears the surface, over a soft rush."""
    bus, flow = stage(), np.exp(.35 * drift(rng, .8))
    for at in np.sort(rng.uniform(0, LENGTH, LENGTH * 260)):
        f = 420 * min(1 + rng.pareto(1.6), 9)
        tau = rng.uniform(5, 11) / f
        t = secs(min(tau * 6, .09))
        x = np.sin(2 * np.pi * f * t * (1 + rng.uniform(0, 2.) * t)) * np.exp(-t / tau) * np.minimum(1, t / (.3 * tau))
        put(bus, x, at, rng.normal() * .3, rng.uniform(.2, 1) * (420 / f) ** .5 * flow[int(at * SR) % N])
    rush = field(rng, curve((100, -14), (400, 0), (1500, -4), (5000, -16), (14000, -34))) * flow[:, None]
    return rms(rms(shape(bus, curve((200, -10), (500, 0), (3000, -3), (8000, -18))), -2) + rms(rush, -4), level)


# ---- Insects -----------------------------------------------------------------------------------
def cricket(rng, hz, pulses=3, period=.038, width=.017, rate=2.2, rests=True):
    """A field cricket: chirps of a few pulses, each slipping slightly in pitch, with pauses between songs."""
    x, n = np.zeros(N + SR), int(LENGTH * rate)
    singing = drift(rng, .09) + .7 if rests else np.ones(N)
    t = secs(width)
    env = np.minimum(1, t / (width * .3)) ** 1.5 * np.clip((width - t) / (width * .5), 0, 1) ** 1.2
    for k in range(n):
        at = (k + .5 + .09 * rng.normal()) / n * LENGTH
        loud = np.clip(singing[int(at * SR) % N] * 1.5, 0, 1) * rng.uniform(.8, 1)
        if loud < .05: continue
        pitch = hz * (1 + .006 * rng.normal())
        for p in range(pulses + (rng.random() < .25)):
            i = int((at + p * period * (1 + .02 * rng.normal())) * SR)
            x[i:i + t.size] += loud * (.55 + .45 * min(1, p / 2)) * env * np.sin(2 * np.pi * pitch * t * (1 - .025 * t / width) + rng.uniform(0, 6))
    x[:SR] += x[N:]
    return x[:N]


def katydid(rng, hz, rate=.95):
    """The true katydid: two, three or four hoarse scrapes, answered now and then by another."""
    x, n = np.zeros(N + SR), int(LENGTH * rate)
    singing = drift(rng, .07) + .5
    for k in range(n):
        at = (k + .5 + .07 * rng.normal()) / n * LENGTH
        loud = np.clip(singing[int(at * SR) % N] * 1.5, 0, 1)
        if loud < .05: continue
        for p in range(rng.choice([2, 3, 3, 3, 4])):
            dur = rng.uniform(.07, .1); t = secs(dur)
            teeth = np.zeros(t.size); teeth[(np.cumsum(rng.gamma(9, dur / 45 / 9, 60)) * SR).astype(int).clip(0, t.size - 1)] = 1
            teeth[-1] = 0
            tooth = ring([(hz, .0011, 1), (hz * 1.32, .0008, .7), (hz * .8, .0011, .5)], .008)
            i = int((at + p * .155 * (1 + .03 * rng.normal())) * SR)
            x[i:i + t.size] += loud * np.convolve(teeth * rng.uniform(.4, 1, t.size), tooth)[:t.size] * np.sin(np.pi * t / dur) ** .7
    x[:SR] += x[N:]
    return x[:N]


def chorus(rng, bands, level):
    """Insects too many and too far to tell apart: narrow bands of noise that breathe."""
    out = 0
    for hz, width, d in bands:
        swell = np.exp(.3 * drift(rng, .3) + .12 * drift(rng, 9))
        out = out + field(rng, lambda f: np.exp(-(np.log2(np.maximum(f, 1) / hz) / width) ** 2 / 2)) * swell[:, None] * db(d)
    return rms(out, level)


# ---- Birds -------------------------------------------------------------------------------------
def whistle(rng, dur, points, flutter=0., rate=28., rough=.004, soft=.25):
    """One note: pitch glides through points (kHz), with a faint octave, unsteady breath and soft ends."""
    t, u = secs(dur), np.linspace(0, 1, int(dur * SR))
    f = np.interp(u, np.linspace(0, 1, len(points)), points) * 1000
    k = max(3, int(dur * SR / len(points) * .6)) | 1
    f = np.convolve(np.pad(f, k // 2, 'edge'), np.hanning(k + 2)[1:-1] / np.hanning(k + 2).sum(), 'valid')
    shaky = np.interp(t, np.arange(0, dur + .02, .008), rng.normal(size=len(np.arange(0, dur + .02, .008))))
    f = f * (1 + rough * shaky + flutter * np.sin(2 * np.pi * rate * t))
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, np.minimum(u / soft, (1 - u) / (soft * 1.4))) ** 1.5 * (1 + .12 * shaky)
    return env * (np.sin(phase) + .05 * np.sin(2 * phase) + .012 * np.convolve(rng.normal(size=t.size), [.5, .5], 'same'))


def song(rng, kind):
    """A phrase as [(start, note), ...]; tuned to birds of the Carolinas."""
    w, j, out, t = (lambda *a, **k: whistle(rng, *a, **k)), (lambda s: s * rng.uniform(.96, 1.04)), [], 0.
    if kind == 'cardinal':
        for _ in range(rng.integers(3, 5)): out.append((t, w(j(.36), [4.1, 3.3, 2.5, 2.05]))); t += j(.47)
        for _ in range(rng.integers(4, 7)): out.append((t, .85 * w(j(.12), [2.0, 2.5, 3.1]))); t += j(.175)
    elif kind == 'wren':
        for _ in range(rng.integers(3, 5)):
            for d, p in ((.09, [2.3, 3.4, 3.0]), (.08, [3.6, 2.7]), (.12, [2.2, 2.5, 1.95])): out.append((t, w(j(d), p))); t += j(d + .035)
            t += .03
    elif kind == 'chickadee':
        for d, p, gap in ((.34, [3.95, 3.85], .09), (.27, [3.2, 3.15], .13), (.32, [3.75, 3.68], .09), (.38, [2.95, 2.9], 0)):
            out.append((t, w(j(d), p, rough=.0015))); t += d + gap
    elif kind == 'thrush':
        base = rng.uniform(.88, 1.12)
        for d, p in ((.11, [1.9, 2.0]), (.20, [2.75, 2.85]), (.30, [2.1, 2.2, 2.12])): out.append((t, w(j(d), [q * base for q in p]))); t += j(d + .05)
        out.append((t, .45 * w(.42, [3.5 * base, 3.6 * base], flutter=.035, rate=34)))
        out.append((t + .01, .3 * w(.40, [4.6 * base, 4.4 * base], flutter=.03, rate=41)))
    elif kind == 'robin':
        for _ in range(rng.integers(3, 6)):
            for _ in range(rng.integers(2, 4)):
                a = rng.uniform(1.9, 2.7); d = rng.uniform(.12, .2)
                out.append((t, w(d, [a, a * rng.uniform(1.1, 1.35), a * rng.uniform(.85, 1.1)], flutter=.012, rate=22))); t += d + .03
            t += rng.uniform(.3, .55)
    elif kind == 'sparrow':
        for _ in range(rng.integers(2, 6)):
            a = rng.uniform(3., 3.9); out.append((t, rng.uniform(.5, 1) * w(rng.uniform(.05, .09), [a, a * 1.25, a * .8], rough=.02))); t += rng.uniform(.2, .75)
    elif kind == 'dove':
        for d, p, a, gap in ((.42, [.44, .50, .60, .52], .7, .12), (.62, [.49, .475], 1, .38), (.55, [.475, .465], .85, .36), (.6, [.47, .455], .75, 0)):
            out.append((t, a * w(d, p, rough=.003, soft=.3))); t += d + gap
    elif kind == 'towhee':
        out += [(0, w(.15, [2.6, 3.1])), (.24, .8 * w(.16, [2.2, 1.95]))]; t = .46
        for k in range(13): out.append((t, (.5 + .5 * np.sin(np.pi * (k + 1) / 14)) * w(.036, [4.1, 3.3], rough=.01))); t += .052
    return out


def birds(rng, when):
    """Songs at given (time, kind, pan, level in dB)."""
    bus = stage()
    for at, kind, pan, level in when:
        for t, note in song(rng, kind): put(bus, note, at + t, pan, db(level))
    return bus


# ---- People and machines -----------------------------------------------------------------------
def voices(rng, talkers):
    """The shape of talk with no words in it: pitch and stress through a fixed throat, for muffling."""
    bus = stage()
    for _ in range(talkers):
        talk = np.clip(drift(rng, .16) + .3, 0, 1.2) * np.clip(drift(rng, 3.4) + .35, 0, 2) ** 1.3
        f0 = rng.uniform(105, 235) * np.exp(.13 * drift(rng, 1.3) + .03 * drift(rng, 5))
        phase, x = 2 * np.pi * (np.cumsum(f0) / SR), 0
        for h in range(1, 7):
            f = f0 * h
            throat = 1 / (1 + ((f - 480 * np.exp(.25 * drift(rng, 3))) / 160) ** 2) + .25
            x = x + throat * np.sin(h * phase + rng.uniform(0, 6)) / h
        put(bus, x * talk, 0, rng.uniform(-.7, .7), rng.uniform(.4, 1))
    return bus


def car(rng, at, speed=11., near=26., rpm=1750):
    """A car of the day passing: tyres on the road and a six at easy revs, falling a shade in pitch."""
    t = (T - at + LENGTH / 2) % LENGTH - LENGTH / 2
    way = rng.choice([-1, 1]); x = speed * t
    r = np.hypot(x, near)
    edge = np.clip((LENGTH / 2 - np.abs(t)) / 6, 0, 1) ** 2
    near_by, pan = (near / r) ** 1.5 * edge, np.sin(np.arctan2(way * x, near)) * .6
    f = rpm / 60 * 3 / (1 + speed * x / r / 343) * (1 + .004 * drift(rng, 1))
    phase = 2 * np.pi * np.cumsum(f - (f.sum() / SR % 1) / LENGTH) / SR
    engine = sum(a * np.sin(h * phase + rng.uniform(0, 6)) for h, a in ((.5, .3), (1, 1), (1.5, .35), (2, .6), (3, .35), (4, .2)))
    if abs(np.round(f.sum() / SR) % 2) == 1: engine *= np.clip(edge * 3, 0, 1)
    tyres = hiss(rng, curve((60, -16), (150, -1), (400, 0), (900, -7), (2500, -24), (9000, -48))) * near_by ** .4
    mono = (engine * .35 * (1 + .12 * drift(rng, 9)) + tyres * 1.1) * near_by
    return np.stack([mono * np.cos((pan + 1) * np.pi / 4), mono * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414


def bomber(rng, at):
    """A twin-engined propeller aircraft passing overhead a long way up, once in the loop."""
    t, c, v, high = T - at, 343., 72., 340.
    r = np.hypot(v * t, high)
    lift = np.clip(1.06 - np.abs(t) / 15., 0, 1)
    env = (high / r) ** 1.2 * np.sin(np.pi / 2 * np.minimum(lift, 1)) ** 2 * np.exp(.13 * drift(rng, .7) + .07 * drift(rng, 4))
    fall = 1 / (1 + v * v * t / r / c)
    lag = 2 * 3.5 * high / r / c  # sound off the ground arrives this much later: the hollow sweep under an aircraft
    out = np.zeros((N, 2))
    for engine, (blade, side) in enumerate(((50.4, -.12), (51.1, .12))):
        turn = np.cumsum(fall * (1 + .001 * drift(rng, .5))) / SR
        for h in range(1, 15):
            f = blade * h
            a = h ** -.75 * (1.5 if h % 4 == 0 else 1) * np.exp(-(f / 900) * (r / high))
            comb = np.sqrt(1 + .3 + 2 * .55 * np.cos(2 * np.pi * f * fall * lag))
            mono = a * comb * np.sin(2 * np.pi * f * turn + rng.uniform(0, 6)) * (1 + .15 * drift(rng, 4))
            pan = np.clip(.55 * v * t / r + side, -1, 1)
            out += np.stack([mono * np.cos((pan + 1) * np.pi / 4), mono * np.sin((pan + 1) * np.pi / 4)], 1)
    rush = field(rng, curve((40, -10), (110, 0), (350, -5), (1000, -16), (4000, -40)))
    return (out + rush * .8) * env[:, None]


# ---- The rooms ---------------------------------------------------------------------------------
WALL = curve((60, 0), (200, -1), (600, -6), (1500, -13), (4000, -24), (12000, -40))      # heard through a timber wall
GLASS = curve((60, -2), (250, 0), (1000, -4), (2500, -8), (4500, -14), (8000, -24), (16000, -40))  # through a closed sash
AIR = curve((30, -8), (60, 0), (130, -3), (300, -11), (700, -23), (2000, -38), (6000, -54), (16000, -70))  # still indoor air


def still(rng, level, gain=AIR):
    return rms(field(rng, gain) * np.exp(.13 * drift(rng, .2))[:, None], level)


def vestibule(rng):
    hall, far = still(rng, -43), stage()
    for start, n, pan, way in ((3.2, 11, -.55, .07), (19.4, 9, .6, -.06)):
        pace = rng.uniform(.56, .61)
        for k in range(n):
            put(far, step(rng), start + k * pace + .012 * rng.normal(), pan + way * k, np.sin(np.pi * (k + .8) / (n + .6)) * (1 if k % 2 else .88))
    far = shape(far, curve((60, 0), (500, 0), (1500, -5), (4000, -15), (12000, -32)))
    shut = stage(); put(shut, door(rng), 14.1, .3); put(shut, door(rng), 29.6, -.5, .35)
    shut = shape(shut, WALL)
    breath = rms(echo(rng, hiss(rng, curve((60, -10), (200, 0), (500, -3), (1200, -14), (5000, -34)))[:, None] * gusts(rng, .35)[:, None] * [1, 1], (3.6, 3., 1.5), 18), -50)
    wet = lambda x: .22 * x + echo(np.random.default_rng(5), x, (3.6, 3.0, 1.5), 18)
    return hall + breath + peak(wet(far), -23) + peak(wet(shut), -22)


def parlor(rng):
    clock = stage()
    for beat in range(LENGTH): put(clock, longcase(rng, beat % 2), beat, -.28)
    out = birds(rng, ((3.4, 'sparrow', .7, 0), (9.6, 'robin', .5, -3), (17.3, 'sparrow', .8, -4), (22.2, 'cardinal', .6, -5), (29.2, 'sparrow', .4, -3)))
    out = echo(rng, out, (.5, .4, .3), 14) + out
    room = lambda x, w: x + w * echo(np.random.default_rng(6), x, (.55, .42, .30), 5)
    return still(rng, -51) + room(peak(clock, -16), .16) + room(fire(rng, -45, -19, every=.24, pan=.35), .2) + peak(shape(out, GLASS), -36)


def schoolnight(rng):
    night = stage()
    for hz, pulses, period, rate, pan, g in ((4650, 3, .038, 2.15, -.75, 0), (4880, 3, .036, 2.4, .5, -4), (4420, 4, .041, 1.9, .9, -8), (4760, 3, .039, 2.3, -.2, -11), (5050, 3, .035, 2.6, .15, -14)):
        put(night, cricket(rng, hz, pulses, period, rate=rate), 0, pan, db(g))
    for hz, rate, pan, g in ((3700, .95, .65, -9), (4050, 1.05, -.45, -13), (3500, .88, .1, -17)):
        put(night, katydid(rng, hz, rate), 0, pan, db(g))
    night = peak(shape(night + .7 * echo(rng, night, (.8, .9, .5), 30), curve((1000, -2), (3000, 0), (5000, -3), (8000, -12), (14000, -26))), -25)
    many = chorus(rng, ((4500, .07, 0), (3050, .06, -5), (5600, .12, -9), (4000, .5, -13)), -52)
    breeze = rms(shape(wind(rng, curve((40, -8), (120, 0), (400, -6), (1200, -12), (4000, -24), (14000, -44)), gusts(rng, .4)), WALL), -47)
    stove, boards = stage(), stage()
    for at in spread(rng, 1.25): put(stove, iron(rng), at, -.4 + rng.uniform(-.06, .06), min(.25 + rng.pareto(2.2), 1.6))
    put(boards, creak(rng, .62, 22, 58), 7.8, .35); put(boards, creak(rng, .4, 28, 70, 1.15), 21.3, -.15, .55); put(boards, creak(rng, .25, 30, 50, 1.1), 22.0, -.12, .3)
    room = lambda x, w: x + w * echo(np.random.default_rng(7), x, (.8, .65, .45), 8)
    return (still(rng, -51) + night + many + breeze + room(peak(shape(stove, curve((500, 0), (3000, -3), (9000, -14))), -25), .3)
            + room(peak(boards, -24), .3) + room(fire(rng, -48, -21, every=.3, pan=-.4, width=.08, dull=1.7), .25))


def lodge(rng):
    song_ = birds(rng, ((1.2, 'thrush', -.6, 0), (5.1, 'chickadee', .55, -5), (8.6, 'thrush', -.6, -1), (11.2, 'towhee', .85, -7), (14.0, 'wren', .2, -5), (17.4, 'thrush', -.6, -2),
                       (19.2, 'chickadee', .5, -8), (22.4, 'cardinal', -.95, -10), (24.6, 'thrush', -.6, 0), (27.9, 'wren', .25, -9), (30.2, 'towhee', .85, -9)))
    song_ = shape(.55 * song_ + .85 * echo(rng, song_, (1.1, 1.5, .8), 38), curve((500, -6), (1500, 0), (4000, -3), (8000, -12), (14000, -24)))
    g = gusts(rng, .42)
    trees = rms(wind(rng, curve((40, -14), (120, -5), (400, -1), (900, 0), (2000, -6), (4000, -14), (8000, -27), (14000, -42)), g), -46)
    room = lambda x: x + .2 * echo(np.random.default_rng(8), x, (.5, .42, .32), 6)
    insects = chorus(rng, ((5200, .15, 0), (7000, .12, -5)), -63)
    return still(rng, -52) + peak(song_, -21) + trees + insects + creek(rng, -49) + room(fire(rng, -47, -18, every=.2, pan=.45, width=.12, dull=1.3))


def hall(rng):
    far = birds(rng, ((2.3, 'dove', -.6, 3), (7.2, 'cardinal', .7, -4), (12.0, 'robin', .4, -5), (16.8, 'dove', -.6, 1), (22.0, 'sparrow', .8, -6), (26.1, 'wren', .6, -8)))
    far = shape(.35 * far + echo(rng, far, (1., 1.2, .6), 45), curve((300, 0), (1500, -3), (3500, -9), (7000, -20), (14000, -36)))
    field_ = chorus(rng, ((4900, .10, 0), (6300, .14, -3), (3600, .06, -9), (4500, .5, -10)), -60)
    locust = field(rng, lambda f: np.exp(-(np.log2(np.maximum(f, 1) / 5600) / .2) ** 2 / 2))
    rise = np.exp(-((T - 13) / 3.2) ** 2) + .6 * np.exp(-((T - 26) / 2.) ** 2)
    locust = rms(locust * (rise * (1 + .3 * drift(rng, 14)))[:, None], -62)
    breeze = rms(shape(wind(rng, curve((50, -4), (150, 0), (700, -6), (2500, -14), (9000, -34)), gusts(rng, .3)), GLASS), -51)
    room = lambda x, w: x + w * echo(np.random.default_rng(9), x, (1.5, 1.2, .8), 11)
    leaves, boards = stage(), stage()
    for at, g in ((5.4, 1), (19.8, .8), (30.4, .55)): put(leaves, page(rng), at, .3, g)
    put(boards, creak(rng, .3, 25, 55), 14.6, -.5)
    return still(rng, -45) + peak(far, -27) + field_ + locust + breeze + room(peak(leaves, -24), .35) + room(peak(boards, -30), .5)


def barracks(rng):
    g = gusts(rng, .42)
    outside = wind(rng, curve((40, -3), (90, 0), (250, -3), (700, -10), (1800, -21), (5000, -38), (14000, -60)), g, .8, 1.6)
    # Air drawn through the laps of the boards: broad, breathy resonances that swell with the gust.
    laps = sum(field(rng, lambda f, h=h, q=q: np.exp(-(np.log2(np.maximum(f, 1) / h) / q) ** 2 / 2))
               * (np.roll(g, int(s * SR)) ** 1.8)[:, None] * db(d) for h, q, d, s in ((410, .22, 0, 0), (690, .2, -5, .3), (1150, .25, -11, .5)))
    timbers, taps = stage(), stage()
    for at, d, a, b, pan, lv in ((4.7, .45, 18, 44, -.6, 1), (12.9, .3, 24, 60, .5, .6), (23.6, .55, 16, 38, .15, .8), (28.8, .25, 26, 52, -.3, .5)):
        put(timbers, creak(rng, d, a, b, .85), at, pan, lv)
    for at in spread(rng, 2.6): put(taps, ring([(230, .012, 1), (410, .009, .8), (890, .005, .5)], .1, rng, .2), at, rng.uniform(-.8, .8), g[int(at * SR)] * rng.uniform(.2, .7))
    room = lambda x, w: x + w * echo(np.random.default_rng(10), x, (.9, .7, .5), 12)
    return (still(rng, -50) + rms(outside, -40) + rms(laps, -47) + rms(shape(bomber(rng, 17.), curve((40, -4), (120, 0), (400, -4), (1000, -12), (4000, -30))), -36)
            + room(peak(timbers, -18), .35) + room(peak(taps, -26), .4))


def lounge(rng):
    road = sum(car(rng, at, speed, near, rpm) * lv for at, speed, near, rpm, lv in ((6.5, 11, 28, 1700, 1), (18.9, 9, 30, 1500, .45), (26.3, 14, 34, 2000, .75)))
    murmur = field(rng, curve((40, -6), (90, 0), (250, -5), (600, -12), (1500, -24), (6000, -46))) * np.exp(.25 * drift(rng, .25))[:, None]
    out = birds(rng, ((2.6, 'sparrow', -.6, -3), (10.8, 'robin', -.4, 0), (14.7, 'cardinal', .7, -6), (21.6, 'sparrow', -.7, -4), (23.4, 'chickadee', .3, -4), (30.6, 'robin', -.4, -5)))
    out = shape(out + .8 * echo(rng, out, (.7, .7, .4), 25), GLASS)
    # A synchronous motor turning in time with the mains, and the light tread of its gears.
    motor = sum(a * np.sin(2 * np.pi * f * T + rng.uniform(0, 6)) for f, a in ((60, 1), (120, .8), (180, .16), (240, .22), (360, .06))) * np.exp(.12 * drift(rng, .4))
    clock = stage(); put(clock, rms(motor, -53), 0, .5)
    ticks = stage()
    for k in range(LENGTH): put(ticks, ring([(1450, .004, .7), (2300, .003, .6), (640, .007, .6), (3500, .002, .3)], .05, rng, .15), k + .37, .5, rng.uniform(.75, 1))
    room = lambda x, w: x + w * echo(np.random.default_rng(11), x, (.45, .35, .28), 6)
    return still(rng, -48) + rms(shape(road, GLASS), -44) + rms(shape(murmur, GLASS), -49) + peak(out, -31) + clock + room(peak(ticks, -33), .3)


def corridor(rng):
    fan = field(rng, curve((30, -10), (70, 0), (160, -2), (240, -4), (420, -8), (800, -16), (1600, -26), (4000, -40), (9000, -56), (16000, -70)))
    fan = rms(fan * np.exp(.07 * drift(rng, 1.2) + .08 * drift(rng, .2))[:, None], -43)
    tubes = stage()
    for pan, detune in ((-.6, 0), (.05, 0), (.65, 0)):
        hum = sum(a * rng.uniform(.6, 1.3) * np.sin(2 * np.pi * f * T + rng.uniform(0, 6)) for f, a in ((120, 1), (240, .5), (360, .28), (480, .16), (600, .08), (720, .05)))
        put(tubes, hum * np.exp(.15 * drift(rng, .5)), 0, pan)
    life, talk = stage(), voices(rng, 14)
    for start, n, pan, way in ((2.0, 13, -.7, .05), (16.4, 10, .6, -.05)):
        pace = rng.uniform(.5, .56)
        for k in range(n): put(life, step(rng), start + k * pace + .012 * rng.normal(), pan + way * k, .4 * np.sin(np.pi * (k + 1) / (n + 1)))
    put(life, door(rng), 11.7, -.4, .9); put(life, door(rng), 25.2, .5, .5)
    far = curve((60, -2), (200, 0), (450, -3), (900, -14), (2000, -28), (6000, -50))
    wet = lambda x: .15 * x + echo(np.random.default_rng(12), x, (2., 1.7, .9), 20)
    return fan + rms(tubes, -53) + rms(shape(.7 * talk + echo(rng, talk, (1.2, 1., .6), 16), far), -45) + peak(shape(wet(life), far), -24)


def classroom(rng):
    vent = field(rng, curve((30, -9), (60, 0), (125, -2), (250, -6), (500, -11), (1000, -19), (2000, -29), (4000, -41), (8000, -54), (16000, -68)))
    vent = rms(vent * np.exp(.06 * drift(rng, .8) + .09 * drift(rng, .12))[:, None], -43)
    out = birds(rng, ((1.8, 'chickadee', .6, -2), (6.9, 'sparrow', .8, -5), (11.4, 'cardinal', .5, -1), (18.6, 'robin', .7, -2), (24.3, 'wren', .3, -4), (28.4, 'sparrow', .8, -6)))
    out = shape(out + .9 * echo(rng, out, (.8, .8, .5), 28), GLASS)
    chair = stage()
    put(chair, creak(rng, .28, 45, 95, 1.35), 9.3, -.35); put(chair, creak(rng, .2, 50, 85, 1.45), 21.9, -.3, .55)
    put(chair, ring([(150, .02, 1), (310, .012, .6), (820, .005, .3)], .12), 9.75, -.35, .8)
    room = lambda x, w: x + w * echo(np.random.default_rng(13), x, (.6, .5, .42), 8)
    outdoors = rms(shape(wind(rng, curve((50, -2), (150, 0), (600, -7), (2500, -16), (9000, -38)), gusts(rng, .3)), GLASS), -53)
    return vent + peak(out, -34) + outdoors + room(peak(chair, -27), .35)


# name: (maker, LUFS, kbit/s, seed)
LOOPS = {'vestibule': (vestibule, -34, 64, 1901), 'parlor': (parlor, -34, 80, 1883), 'schoolnight': (schoolnight, -32, 80, 1915), 'lodge': (lodge, -31, 80, 1921),
         'hall': (hall, -33, 80, 1936), 'barracks': (barracks, -31, 64, 1947), 'lounge': (lounge, -33, 64, 1957), 'corridor': (corridor, -33, 64, 1965), 'classroom': (classroom, -34, 64, 2025)}


def loudness(path):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)[-1])


def settle(x, reach=1.5):
    """Turn the loop by up to reach seconds so that it starts where both ears cross zero together.
    Browsers resample a decoded file as if silence lay beyond its ends; from here that makes no click."""
    near = np.concatenate([x[-int(reach * SR) - 32:], x[:int(reach * SR) + 32]])
    power = np.convolve((near ** 2).sum(1), np.hanning(66)[1:-1], 'valid')
    return np.roll(x, int(reach * SR) - int(np.argmin(power)), axis=0)


def crc16(data):
    """The checksum used in the gapless tag."""
    table = []
    for n in range(256):
        for _ in range(8): n = n >> 1 ^ (0xA001 if n & 1 else 0)
        table.append(n)
    crc = 0
    for byte in data: crc = crc >> 8 ^ table[(crc ^ byte) & 255]
    return crc


def encode(wav, mp3, rate, steps=10):
    """Encode 1.5 dB x steps too loud, then turn each frame's gain field back down. The encoder drops
    whatever it thinks is under the threshold of hearing, which at this level would be half the room."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', f'volume={1.5 * steps}dB', '-map_metadata', '-1', '-id3v2_version', '0', '-write_id3v1', '0',
                    '-c:a', 'libmp3lame', '-b:a', f'{rate}k', '-compression_level', '0', mp3], check=True)
    data = bytearray(open(mp3, 'rb').read())
    trim = int.from_bytes(data[177:180], 'big') + (LEAD << 12) + LEAD  # 12 bits to drop in front, 12 behind
    data[177:180] = trim.to_bytes(3, 'big')
    size = 144 * rate * 1000 // SR
    for at in range(size, len(data) - size + 1, size):  # the first frame is only the gapless tag
        assert data[at] == 255 and data[at + 1] == 0xFB, 'expected plain MPEG-1 layer III frames'
        side = int.from_bytes(data[at + 4:at + 36], 'big')
        for part in range(4):  # two granules of two channels: 20 bits of flags, then 59 bits each, gain at bit 21
            shift = 256 - (20 + 59 * part + 21 + 8)
            gain = side >> shift & 255
            side += (max(gain - steps, 0) - gain) << shift
        data[at + 4:at + 36] = side.to_bytes(32, 'big')
    data[188:190] = crc16(data[size:]).to_bytes(2, 'big')
    data[190:192] = crc16(data[:190]).to_bytes(2, 'big')
    open(mp3, 'wb').write(data)


def main(work, names):
    out = f'{ROOT}/assets/audio/ambience'
    os.makedirs(out, exist_ok=True); os.makedirs(work, exist_ok=True)
    for name in names or LOOPS:
        make, target, rate, seed = LOOPS[name]
        x = shape(make(np.random.default_rng(seed)), curve((20, -40), (35, -12), (55, 0), (13000, 0), (15500, -40)))
        if name != 'parlor': x = settle(x)  # there the first tick of the clock marks the start, and covers it
        wav, mp3 = f'{work}/{name}.wav', f'{out}/{name}.mp3'
        for _ in range(2):  # the second pass makes up what the encoder takes off the level
            sf.write(wav, np.concatenate([x[-LEAD:], x, x[:LEAD]]), SR, subtype='FLOAT')
            encode(wav, mp3, rate)
            x = x * db(target - loudness(mp3)[0])
        print(name, '%.1f LUFS, peak %.1f dBFS' % loudness(mp3), f'{os.path.getsize(mp3) / 1000:.0f} kB', flush=True)


if __name__ == '__main__':
    if len(sys.argv) < 2 or set(sys.argv[2:]) - set(LOOPS): sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
