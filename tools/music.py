"""The museum's radio stings: a short live-studio opening and closing tag for each of the nine rooms.

  import music
  sound, lead = music.opening('laurens')     mono floats at music.SR; the voice may enter at `lead` seconds
  tag = music.closing('laurens')

A small 1940s studio orchestra, synthesised here with numpy: muted brass, strings, clarinet, vibraphone,
celesta, organ, plucked bass, a kettledrum and brushes, in one small studio. No recordings are used. The same
call always gives the same sound. The narrow band of a radio set is left to the mixer.

The motif. All nine rooms share six notes, E A G D' B C' in C: up a fourth, down a tone, up a fifth, down
a minor third, up a semitone (+5 -2 +7 -3 +1). It was written for this museum. Two widening leaps, each one
falling back, then a leading note home: it has no repeated notes, no run up a plain triad (chimes and
fanfares) and no opening octave or sixth (many songs). We know of no tune with this row of intervals, but
that is a composer's judgement and not a search of every tune."""
import zlib
import numpy as np

SR = 24000
S = 1 / 2                                             # the off-beat
hz = lambda note: 440 * 2 ** ((note - 69) / 12)
clock = lambda d: np.arange(int(SR * d)) / SR
db = lambda x: 10 ** (x / 20)

# ---- Scores ------------------------------------------------------------------------------------
# Notes are semitones above the room's key note, times are beats.
MOTIF = (4, 9, 7, 14, 11, 12)
DARK = (3, 8, 7, 14, 11, 12)                          # the same shape in the minor
STRIDE = (0, S, 1 + S, 2, 3 + S, 4)
CHORDS = {  # name: (bass root, notes)
    'I': (0, (-5, -3, 0, 4)), 'Imaj': (0, (-5, 0, 4)), 'ii': (2, (-3, 0, 2, 5)), 'IV': (5, (-3, 0, 5)), 'V': (7, (-7, -1, 2)),
    'vi': (9, (-3, 0, 4)), 'i': (0, (-5, 0, 3)), 'VI': (8, (-4, 0, 3)), 'iv': (5, (-4, 0, 5)), 'Vm': (7, (-5, -1, 2)), 'open': (0, (-12, -5))}

# A room: key, beats a minute, full band or not, note length, level in dB, opening, closing.
# Each piece: chords by beat, then parts of (instruments, octave, beats, notes). A note lasts until the next one.
# b muted brass, s strings, c clarinet, v vibraphone, k celesta, o organ. The first named leads.
ROOMS = {
    'entrance': (60, 146, True, .92, 0,
                 ({0: 'I', 2: 'V', 4: 'IV', 6: 'V', 8: 'I'}, ('bsv', 0, STRIDE, MOTIF), ('sbv', 0, (5, 5 + S, 6, 7, 7 + S, 8), (9, 5, 7, 11, 14, 16))),
                 ({0: 'ii', 1: 'V', 2: 'I'}, ('bsv', 0, (0, S, 1, 1 + S, 2), (9, 7, 14, 11, 12)))),
    'laurens': (65, 120, True, 1, 0,
                ({0: 'I', 2: 'V', 4: 'vi', 5: 'V', 6: 'I'}, ('cs', 0, STRIDE + (5, 5 + S, 6), MOTIF + (14, 11, 7))),
                ({0: 'V', 2: 'I'}, ('cs', 0, (0, 1 + S, 2), (14, 11, 12)))),
    'nightschool': (57, 92, False, 1.1, -2,
                    ({0: 'i', 1: 'VI', 2: 'Vm', 4: 'Imaj'}, ('k', 1, (0, 1, 1.5, 2, 3.5, 4, 5), DARK + (16,))),
                    ({0: 'iv', 1: 'Vm', 2: 'Imaj'}, ('k', 1, (0, 1, 1.5, 2), (8, 14, 11, 16)))),
    'tamassee': (62, 124, True, .95, 0,
                 ({0: 'I', 2: 'V', 4: 'I', 5: 'V', 6: 'I'}, ('sc', 0, STRIDE, MOTIF), ('vk', 1, (5, 5 + S, 6), (14, 11, 12))),
                 ({0: 'ii', 1: 'V', 2: 'I'}, ('sc', 0, (0, S, 1, 1 + S, 2), (9, 7, 14, 11, 12)))),
    'denmark': (57, 73, False, 1.02, -2,              # clarinet and low strings only; the second leap falls
                ({0: 'i', 1: 'iv', 2: 'Vm', 4: 'open'}, ('c', 0, (0, 1, 2, 2.5, 3.5, 4), (3, 8, 7, 2, -1, 0))),
                ({0: 'Vm', 1.5: 'open'}, ('c', 0, (0, 1, 1.5), (2, -1, 0)))),
    'airbase': (63, 152, True, .85, 0,
                ({0: 'I', 2: 'V', 4: 'IV', 6: 'V', 8: 'I'}, ('bs', 0, STRIDE, MOTIF), ('sv', 0, (4 + S, 5 + S, 6, 7 + S, 8), (17, 16, 23, 19, 24))),
                ({0: 'IV', 1: 'V', 2: 'I'}, ('sbv', 0, (0, S, 1, 1 + S, 2), (17, 16, 23, 19, 24)))),
    'century': (56, 150, False, 1.05, 0,              # a waltz
                ({0: 'I', 3: 'V', 6: 'I'}, ('sok', 1, (0, 1, 2, 3, 5, 6, 7, 8), MOTIF + (16, 19))),
                ({0: 'V', 3: 'I'}, ('sok', 1, (0, 2, 3), (14, 11, 12)))),
    'campus': (64, 150, True, .6, 0,                  # short and light, like the toy train
               ({0: 'I', 2: 'V', 4: 'IV', 6: 'V', 8: 'I'}, ('vc', 0, STRIDE + (4 + S, 5, 5 + S, 6, 6 + S, 7, 8), MOTIF + (9, 12, 9, 7, 14, 11, 12))),
               ({0: 'IV', 1: 'V', 2: 'I'}, ('vc', 0, (0, S, 1, 1 + S, 2), (12, 9, 14, 11, 12)))),
    'today': (60, 152, True, 1, 0,
              ({0: 'I', 2: 'V', 4: 'vi', 6: 'V', 8: 'I'}, ('sbc', 0, STRIDE, MOTIF), ('bsv', 0, (5, 5 + S, 6, 7 + S, 8), (16, 12, 14, 11, 12))),
              ({0: 'I', 2: 'V', 4: 'vi', 5: 'V', 6: 'I'}, ('sbo', 0, STRIDE + (5, 5 + S, 6), MOTIF + (14, 11, 12)), ('v', 1, (5, 5 + S, 6), (14, 11, 12))))}


# ---- Instruments: f in hertz, d in seconds, v is how hard it is played (about 1), r the random source ----
def ends(t, rise, fall):
    return np.sin(np.pi / 2 * np.minimum(1, t / rise)) ** 2 * np.sin(np.pi / 2 * np.minimum(1, (t[-1] - t) / fall)) ** 2


def wander(t, r, rate):
    """A slow random drift of size about 1, for breath and hands that are never quite steady."""
    n = int(t[-1] * rate) + 3
    return np.interp(t * rate, np.arange(n), r.standard_normal(n))


def noise(n, r, low, high):
    """Soft-edged band of noise at RMS 1."""
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-6
    x = np.fft.irfft(np.fft.rfft(r.standard_normal(n)) / np.sqrt((1 + (low / f) ** 4) * (1 + (f / high) ** 4)), n)
    return x / np.sqrt(np.mean(x ** 2))


def clarinet(f, d, v, r):
    t = clock(d + .09)
    env = ends(t, .045, .09) * (.82 + .18 * np.sin(np.pi * np.minimum(1, t / d) ** .7)) * (1 + .03 * wander(t, r, 9))
    cents = -22 * np.exp(-t / .03) + 2 * wander(t, r, 4) + 7 * np.clip((t - .3) / .4, 0, 1) * np.sin(2 * np.pi * r.uniform(4.6, 5.2) * t)
    ph = 2 * np.pi * np.cumsum(f * 2 ** (cents / 1200)) / SR
    even = min(.5, f / 1100)                          # hollow low down, rounder higher up
    y = sum((1 if k % 2 else even) * k ** -1.15 / (1 + (k * f / 3000) ** 2) * env ** (1 + .22 * (k - 1)) * np.sin(k * ph + k)
            for k in range(1, 14) if k * f < 8000)
    return v * (.42 * y + .010 * noise(len(t), r, 900, 4200) * env * (1 + 1.5 * np.exp(-t / .04)))


def bar(f, d, v, r, modes, ring, knock):
    """A struck metal bar: each mode dies at its own rate, after a small knock from the hammer."""
    t = clock(max(d, .25) + ring)
    y = sum(a * v ** i * np.exp(-t * k * (f / 440) ** .4) * np.sin(2 * np.pi * f * m * t + r.uniform(0, .5)) for i, (m, a, k) in enumerate(modes) if m * f < 10000)
    return v * (y + knock * noise(len(t), r, 500, 2200) * np.exp(-t / .006)) * ends(t, .002, ring * .8)


def vibes(f, d, v, r):
    y = bar(f, d, v, r, ((1, .42, 1.5), (1.002, .12, 1.7), (3.98, .10, 5), (9.7, .015, 14)), .9, .035)
    return y * (.88 + .12 * np.cos(2 * np.pi * 4.7 * np.arange(len(y)) / SR))


def celesta(f, d, v, r):
    return bar(f, d, v, r, ((1, .36, 2.6), (2.003, .07, 4), (4.02, .08, 7), (6.6, .015, 16)), .7, .03)


def string_section(f, d, v, r, rise=.16):
    """Six players, each a little out of tune, a little late, and with a vibrato of their own."""
    t, x = clock(d + .25), np.linspace(0, 1, 2049)
    k = np.arange(1, max(2, int(7000 / f)))
    table = np.sum(k[:, None] ** -1.0 / (1 + (k[:, None] * f / 2800) ** 2) * np.sin(2 * np.pi * k[:, None] * x), 0)
    y = np.zeros(len(t))
    for _ in range(6):
        cents = r.normal(0, 6) + 2 * wander(t, r, 3) + 9 * np.minimum(1, t / .5) * np.sin(2 * np.pi * (r.uniform(4.8, 6) * t + r.random()))
        ph = np.cumsum(f * 2 ** (cents / 1200)) / SR + r.random()
        y += np.interp(ph % 1, x, table) * ends(t, rise * r.uniform(.8, 1.3), .25) * (1 + .08 * wander(t, r, 5))
    return v * (.13 * y + .004 * noise(len(t), r, 1200, 4500) * ends(t, rise, .25))


def brass(f, d, v, r):
    """Three muted trumpets: the tone opens as the note speaks, and the mute leaves a nasal hump near 1500 Hz."""
    t, y = clock(d + .07), 0
    for _ in range(3):
        env = ends(t, .028 * r.uniform(.8, 1.3), .07) * (.72 + .28 * np.exp(-t / .12))
        cents = r.normal(0, 4) - 30 * np.exp(-t / .02) + 2 * wander(t, r, 5) + 6 * np.clip((t - .25) / .3, 0, 1) * np.sin(2 * np.pi * r.uniform(5, 5.8) * t)
        ph = 2 * np.pi * np.cumsum(f * 2 ** (cents / 1200)) / SR + r.uniform(0, .6)
        y = y + sum(k ** -.9 * (.35 + np.exp(-np.log2(k * f / 1500) ** 2)) / (1 + (k * f / 4000) ** 4) * env ** (1 + .15 * k) * np.sin(k * ph)
                    for k in range(1, 18) if k * f < 9000)
    return v * (.13 * y + .006 * noise(len(t), r, 1000, 5000) * ends(t, .02, .07))


def organ(f, d, v, r):
    """Two ranks of a studio organ, a hair apart, under one slow tremulant."""
    t, y = clock(d + .12), 0
    shake = np.sin(2 * np.pi * 5.9 * t + r.uniform(0, 6))
    for cents in (-3, 4):
        ph = 2 * np.pi * f * 2 ** (cents / 1200) * t + .0022 * f / 5.9 * shake + r.uniform(0, 6)
        y = y + sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, .5), (3, .28), (4, .2), (6, .08), (8, .05)) if k * f < 8000)
    return v * .15 * y * (1 + .1 * shake) * ends(t, .03, .12)


def drum(f, v, r):
    t = clock(1.1)
    y = sum(a * np.exp(-t * k) * np.sin(2 * np.pi * f * m * t) for m, a, k in ((1, 1, 4), (1.5, .5, 6), (1.99, .3, 8)))
    return v * (.4 * y + .06 * noise(len(t), r, 100, 900) * np.exp(-t / .015)) * ends(t, .003, .3)


def pluck(f, d, v, r, dull=1.0):
    """Plucked string: upper partials start weaker at the plucking point and die sooner. The bass, and pizzicato."""
    t = clock(d + .08)
    y = sum(np.sin(np.pi * k * .22) / k ** 1.3 * np.exp(-t * (1.3 + .7 * k) * dull) * np.sin(2 * np.pi * k * f * np.sqrt(1 + .0002 * k * k) * t)
            for k in range(1, 12) if k * f < 5000)
    return v * (.9 * y + .03 * noise(len(t), r, 300, 1500) * np.exp(-t / .008)) * ends(t, .004, .08)


def brush(d, v, r, tap):
    t = clock(d)
    if tap: return v * .19 * noise(len(t), r, 700, 5200) * np.exp(-t / .035) * ends(t, .003, .05)
    return v * .042 * noise(len(t), r, 1500, 6000) * np.sin(np.pi * t / t[-1]) ** 2


LEADS = {'c': (clarinet, 1), 'v': (vibes, .8), 'k': (celesta, .85), 's': (string_section, .75), 'b': (brass, 1.3), 'o': (organ, 1)}


# ---- The room and the level --------------------------------------------------------------------
def hall(x):
    """A small wooden room, about .6 s: early echoes, then a tail whose treble dies first. Also removes DC and rumble."""
    r, t, n = np.random.default_rng(11), clock(.8), len(x) + SR
    ir = sum(.055 * noise(len(t), r, lo, hi) * np.exp(-t * k) for lo, hi, k in ((150, 700, 9), (700, 2500, 12), (2500, 6000, 20)))
    ir *= np.minimum(1, t / .025) * ends(t, .001, .2)
    ir /= np.sqrt(np.sum(ir ** 2)) * 3.2
    for ms, a in ((0, 1), (11, .16), (17, -.12), (26, .10), (37, -.07)): ir[int(SR * ms / 1000)] += a
    f = np.fft.rfftfreq(n, 1 / SR)
    keep = (f / 38) ** 4 / (1 + (f / 38) ** 4)
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n) * keep, n)[:len(x)]


def loudness(x):
    """Rough loudness in dB as the ear weighs it (less bass, a little more treble), louder moments only."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    y = np.fft.irfft(np.fft.rfft(x) * f ** 2 / (f ** 2 + 60 ** 2) * (1 + .58 * f ** 2 / (f ** 2 + 1700 ** 2)), len(x)) ** 2
    e = np.array([y[i:i + SR * 2 // 5].mean() for i in range(0, max(1, len(y) - SR * 2 // 5), SR // 10)])
    return 10 * np.log10(e[e > e.max() / 10].mean())


def score(room, closing=False):
    """Every played note as (second, length, instrument, MIDI note, strength), and the second of the last melody note."""
    key, bpm, band, touch, _, *pieces = ROOMS[room]
    chords, *parts = pieces[closing]
    r = np.random.default_rng(zlib.crc32(f'{room}{closing}'.encode()))
    last = max(chords)
    slow = .05 if closing else 0                     # the tags ease up towards the last chord
    at = lambda b: .06 + 60 / bpm * (b + slow * min(b, last) ** 2 * (1 if b < last else b / last))
    hand = lambda: float(np.clip(r.normal(0, .007), -.015, .015))
    notes = []
    cadence = max(at(p[2][-1]) for p in parts)
    end = cadence + (1.85 if closing else 3)
    for names, octave, beats, tune in parts:
        for i, (b, n) in enumerate(zip(beats, tune)):
            final = i == len(beats) - 1
            nxt = max(p[2][0] for p in parts) if final and len(parts) > 1 and beats[0] < 1 else 0
            d = at(nxt) - at(b) if nxt > b else 1.3 if final else at(beats[i + 1]) - at(b)
            strength = (1.08 if b % 1 == 0 else .92) * r.uniform(.94, 1.06)
            late = hand()
            for j, name in enumerate(names):
                notes.append((at(b) + late + .006 * j, d * (touch if d < 1.6 else 1), name, key + 12 * octave + n, strength * (1, .5, .55)[j]))
    for b, nxt in zip(chords, [*list(chords)[1:], None]):
        root, voicing = CHORDS[chords[b]]
        d = (at(nxt) if nxt else end - .3) - at(b)
        for n in voicing: notes.append((max(0, at(b) - .04 + hand()), d + .06, 'pad', key + n, r.uniform(.9, 1.1)))
        if band:                                      # organ under the strings; brass and drum strike the cadence
            for n in voicing: notes.append((at(b) + hand(), .8 * d, 'swell', key + n, r.uniform(.9, 1.1)))
            if b >= sorted(chords)[-2]:
                for n in voicing: notes.append((at(b) + hand(), .3 if b == last else .16, 'stab', key + n, r.uniform(.9, 1.1)))
        if room == 'denmark': continue
        low = 31 + (key + root - 31) % 12             # keep the bass between G1 and F#2
        waltz = room == 'century'
        if band and b == last: notes.append((at(b), 1, 'drum', low + 12, 1))
        for i in range(int((nxt or b + 1) - b)):
            if waltz and i % 3 or not band and i:
                if waltz:
                    for n in voicing: notes.append((at(b + i) + hand(), .16, 'pizz', key + n, .8 * r.uniform(.85, 1.1)))
                continue
            fifth = low + (7 if low < 36 else -5)
            notes.append((at(b + i) + hand(), 1.5 if b == last and not i else 60 / bpm * (.9 if band else 1.9), 'bass', fifth if i % 2 else low, r.uniform(.9, 1.05)))
            if band and (b + i) % 2:
                for n in voicing: notes.append((at(b + i) + hand(), .14, 'pizz', key + n, r.uniform(.8, 1.05)))
    if band:
        for b in range(int(last)):
            notes.append((at(b), 60 / bpm, 'swirl', 0, r.uniform(.8, 1.1)))
            notes.append((at(b + (0 if b % 2 else S)) + hand(), .2, 'tap', 0, (1 if b % 2 else .55) * r.uniform(.85, 1.1)))
    return sorted(notes), cadence, end


def play(room, closing):
    notes, cadence, end = score(room, closing)
    r = np.random.default_rng(zlib.crc32(f'{room}{closing}play'.encode()))
    pad = {'denmark': .3, 'today': .34, 'nightschool': .2, 'century': .16}.get(room, .22)
    out = np.zeros(int(SR * (end + 3)))
    for at, d, name, note, v in notes:
        if name in LEADS: sound = LEADS[name][1] * LEADS[name][0](hz(note), d, v, r)
        elif name == 'pad': sound = pad * string_section(hz(note), d, v, r)
        elif name == 'swell': sound = .16 * organ(hz(note), d, v, r)
        elif name == 'stab': sound = .3 * brass(hz(note), d, v, r)
        elif name == 'drum': sound = .5 * drum(hz(note), v, r)
        elif name == 'bass': sound = .5 * pluck(hz(note), d, v, r)
        elif name == 'pizz': sound = .27 * pluck(hz(note), d, v, r, 6)
        else: sound = brush(d, v, r, name == 'tap')
        i = int(at * SR)
        out[i:i + len(sound)] += sound[:len(out) - i]
    out = hall(out)[:int(SR * end)]
    lead = cadence + .55
    left = np.arange(len(out))[::-1] / SR
    fall = 1.6 if closing else end - lead             # from here the music sinks away to nothing
    out *= np.minimum(1, left / fall) ** 2 * np.minimum(1, np.arange(len(out)) / (SR * .01))
    out *= db(-20 + ROOMS[room][4] - loudness(out if closing else out[:int(lead * SR)]))
    knee = .36                                        # round off the few peaks above this, towards .5
    over = np.maximum(0, np.abs(out) - knee)
    return np.sign(out) * (np.minimum(np.abs(out), knee) + .14 * np.tanh(over / .14)), lead


def opening(room):
    """The entrance: (sound, seconds before the voice may enter). It fades by itself after that."""
    return play(room, False)


def closing(room):
    """The tag that ends the room."""
    return play(room, True)[0]
