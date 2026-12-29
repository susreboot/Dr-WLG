"""Make the museum's audio guide: an original computer voice in the manner of a genial
1940s radio host, with a small synthesised light-orchestra motif for each room.

  python make_audio.py MODEL_DIR WORK_DIR [room ...]   render rooms to assets/audio/ROOM.mp3
  python make_audio.py --cues WORK_DIR                 join the timings into js/cues.js
  python make_audio.py --samples MODEL_DIR OUT_DIR     short guide-a/b/c.mp3 to compare voices

Words come from tools/narration.json. js/cues.js holds {room: {length, lines: [[start, text], ...]}},
where start is the second at which that line is spoken (the musical opening is counted).
Needs: pip install kokoro-onnx soundfile numpy; ffmpeg; and, in MODEL_DIR, kokoro-v1.0.onnx and
voices-v1.0.bin from the kokoro-onnx releases. No recordings are used: every sound is made here."""
import json, os, re, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINES = json.load(open(f'{ROOT}/tools/narration.json'))
SR = 24000
db = lambda x: 10 ** (x / 20)

# ---- Voice -------------------------------------------------------------------------------------
# Kokoro voices are (510, 1, 256) arrays: the first 128 numbers set the timbre, the rest the delivery.
# Each guide is (timbre weights, delivery weights, pace). Guide "a" is the one the museum uses.
GUIDES = {'a': (dict(michael=.6, onyx=.4), dict(puck=.7, michael=.3), .94),
          'b': (dict(onyx=.85, michael=.15), dict(onyx=.6, michael=.4), .93),
          'c': (dict(fenrir=.6, puck=.4), dict(fenrir=.8, puck=.2), 1.0)}

ONES = ('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen '
        'sixteen seventeen eighteen nineteen').split()
TENS = '- - twenty thirty forty fifty sixty seventy eighty ninety'.split()
two = lambda n: ONES[n] if n < 20 else TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')


def year(m):
    lo = int(m[2])
    said = f"{two(int(m[1]))} {'oh ' if lo < 10 else ''}{two(lo)}"
    return said[:-1] + 'ies' if m[3] else said


# Spelling changes for the ear only (captions keep the real text), then the model's own phoneme
# alphabet, then single words the dictionary gets wrong.
RESPELL = [(r'\b(1[89]|20)(\d\d)(s?)\b', year), (r'\b29,', 'twenty-ninth,'), (r'\b10,', 'tenth,'), (r'\bDr\.', 'Doctor'),
           ('B-25', 'B twenty-five'), ('3300', 'thirty-three hundred'), ('GED', 'G E D'), ('ROTC', 'R O T C')]
ALPHABET = [('aɪ', 'I'), ('aʊ', 'W'), ('dʒ', 'ʤ'), ('eɪ', 'A'), ('tʃ', 'ʧ'), ('ɔɪ', 'Y'), ('oʊ', 'O'), ('ɚɹ', 'əɹ'), ('ɚ', 'əɹ'),
            ('ɐ', 'ə'), ('ɜːɹ', 'ɜɹ'), ('ɜː', 'ɜɹ'), ('ː', ''), ('ɾ', 'T')]
WORDS = [('tˈæməsˌi', 'təmˈæsi'), ('ˈɑkOnˌi', 'OkˈOni'), ('ˈɜɹskIn', 'ˈɜɹskɪn'), (r'\bˈɛm\b', 'əm'), ('pˈidmɔnt', 'pˈidmɑnt'),
         ('ænd mˈI,', 'ænd mˈˈI,'), ('sˈɔ ə skˈul', 'sˈɔ… ə skˈul'), ('klˈɛmsən, wˌɛɹ', 'klˈɛmsən, wˈɛɹ'),
         ('kˈʌm ænd lˈIv', 'kˈʌm ænd lˈɪv'), (r'əl(?![ˈˌ]*[ɑæəɛɪiɔuʊʌAIWOY])', 'ᵊl'), (r'(?<=\S)ð([əɪ])(?=\s)', r' ð\1')]


def phonemes(tts, text):
    for a, b in RESPELL: text = re.sub(a, b, text)
    p = tts.tokenizer.phonemize(text, 'en-us')
    for a, b in ALPHABET: p = p.replace(a, b)
    for a, b in WORDS: p = re.sub(a, b, p)
    return p


def load_guide(tts, name):
    timbre, delivery, pace = GUIDES[name]
    mix = lambda d: sum(w * tts.voices['am_' + v] for v, w in d.items())
    voice = mix(timbre)
    voice[..., 128:] = mix(delivery)[..., 128:]
    return voice.astype(np.float32), pace


def trim(x):
    """Cut silence at both ends, keeping a little air so no consonant is clipped."""
    loud = np.flatnonzero(np.abs(x) > db(-46) * np.abs(x).max())
    return x[max(0, loud[0] - SR // 40):loud[-1] + SR // 12]


def speak(tts, guide, lines, calm=False):
    """Read the lines; return the sound and the second at which each line starts."""
    voice, pace = load_guide(tts, guide)
    out, starts, t, n = [], [], 0, 0
    for line in lines:
        starts.append(t / SR)
        parts = re.findall(r'.+?[.!?](?=\s|$)', re.sub(r'\bDr\.', 'Doctor', line))
        for i in range(len(parts) - 2, -1, -1):       # very short sentences read better with a neighbour
            if len(parts[i]) < 28 or len(parts[i + 1]) < 28: parts[i:i + 2] = [parts[i] + parts[i + 1]]
        for i, part in enumerate(parts):
            speed = pace * (.95 if calm else 1) * (1, .975, 1.02, .985)[n % 4]
            x = trim(tts.create(phonemes(tts, part), voice=voice, speed=speed, is_phonemes=True, trim=False)[0])
            fade = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (SR * .008))
            rest = (.66 if i == len(parts) - 1 else .46) + (.22 if calm else 0) + (0, .05, .02)[n % 3]
            out += [x * fade, np.zeros(int(SR * rest))]
            t += len(x) + len(out[-1]); n += 1
    out[-1] = out[-1][:0]
    return np.concatenate(out), starts


# ---- The sound of an old broadcast -------------------------------------------------------------
def eq(x, lift=3.0):
    """Band-limit to about 110 Hz - 6.5 kHz with a gentle lift around 2.6 kHz, where words are clearest."""
    f = np.fft.rfftfreq(len(x) + SR, 1 / SR) + 1e-6
    curve = 1 / np.sqrt(1 + (110 / f) ** 6) / np.sqrt(1 + (f / 6500) ** 10) * db(lift * np.exp(-(np.log2(f / 2600) / .8) ** 2))
    return np.fft.irfft(np.fft.rfft(x, len(x) + SR) * curve, len(x) + SR)[:len(x)]


def compress(x, ratio=2.2, below=8):
    """Light levelling: anything above (speech level - below) dB is turned down."""
    hop = SR // 200
    env = np.sqrt([np.mean(x[i:i + 2 * hop] ** 2) for i in range(0, len(x), hop)]) + 1e-6
    over = np.maximum(0, 20 * np.log10(env / (np.percentile(env, 90) * db(-below)))) * (1 - 1 / ratio)
    g, gain = 0.0, []
    for o in over:
        g += (o - g) * (.45 if o > g else .035)
        gain.append(-g)
    return x * db(np.interp(np.arange(len(x)), np.arange(len(gain)) * hop, gain))


def room(x, wet, seconds=.5):
    """A small hall: a few early reflections and a short dark tail."""
    rng = np.random.default_rng(7)
    t = np.arange(int(SR * seconds)) / SR
    ir = np.convolve(rng.standard_normal(len(t)), np.ones(5) / 5, 'same') * np.exp(-t * 11) * np.minimum(1, t / .02)
    for ms, a in ((13, 5), (21, 4), (34, 3)): ir[int(SR * ms / 1000)] += a
    ir /= np.sqrt(np.sum(ir ** 2))
    n = len(x) + len(ir)
    return x + wet * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]


def surface(n):
    """Faint record surface: soft hiss and a few tiny ticks."""
    rng = np.random.default_rng(3)
    ticks = np.zeros(n)
    at = rng.integers(0, n, max(1, int(n / SR * 2.5)))
    ticks[at] = rng.uniform(-1, 1, len(at)) ** 3
    return eq(rng.standard_normal(n), 0) * db(-61) + eq(ticks, 0) * db(-24)


def level(x):
    """Speech level: RMS of the louder half-overlapped 50 ms windows."""
    e = np.array([np.mean(x[i:i + 1200] ** 2) for i in range(0, max(1, len(x) - 1200), 600)])
    return np.sqrt(e[e > e.max() * .01].mean())


# ---- Music: original motif, additive synthesis -------------------------------------------------
hz = lambda note: 440 * 2 ** ((note - 69) / 12)
clock = lambda d: np.arange(int(SR * d)) / SR


def vibes(f, d, decay=1.6):
    t = clock(d + 1.2)
    y = sum(a * np.exp(-t * k * decay) * np.sin(2 * np.pi * f * r * t) for r, a, k in ((1, 1, 1), (4, .22, 2.6), (10, .04, 9)) if f * r < 9000)
    return y * (1 - .28 * (1 + np.sin(2 * np.pi * 5.4 * t)) / 2) * np.minimum(1, t / .003) * np.minimum(1, (t[-1] - t) / .3)


def celesta(f, d):
    t = clock(d + .8)
    return .8 * sum(a * np.exp(-t * k) * np.sin(2 * np.pi * f * r * t) for r, a, k in ((1, 1, 3), (2, .3, 4), (4.1, .16, 9))) * np.minimum(1, t / .002) * np.minimum(1, (t[-1] - t) / .2)


def reed(f, d):
    t = clock(d + .1)
    ph = 2 * np.pi * f * t + .06 * np.minimum(1, t / .4) * np.sin(2 * np.pi * 5 * t)
    y = sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, .05), (3, .3), (5, .1), (7, .04)))
    return .55 * y * np.minimum(1, t / .05) * np.minimum(1, (t[-1] - t) / .12)


def bass(f, d):
    t = clock(d + .1)
    ph = 2 * np.pi * f * (t + .0012 * (1 - np.exp(-t * 40)))
    return 1.1 * sum(np.sin(k * ph) * np.exp(-t * (1.6 + k)) / k ** 1.1 for k in range(1, 7)) * np.minimum(1, t / .006) * np.minimum(1, (t[-1] - t) / .06)


def brush(d, tap):
    t = clock(d)
    noise = eq(np.random.default_rng(int(d * 1000)).standard_normal(len(t)), 6)
    return noise * (.22 * np.exp(-t * 22) if tap else .07 * np.sin(np.pi * t / t[-1]) ** 2)


# Chords and melody are in semitones above the key note, times in beats. S is the late swung quaver.
S = 2 / 3
SWING = dict(chords=[(0, 0, (4, 7, 9)), (2, 9, (1, 7, 11)), (4, 2, (5, 9, 16 - 12)), (6, 7, (5, 11, 16 - 12)), (8, 0, (4, 7, 9)), (12, 0, (4, 7, 9))], walk=(0, 4, 9, 4, 2, 5, 7, 11, 12, 9, 7, 4, 0))
TUNES = {   # melody: (beat, length, note)
    'stroll': dict(SWING, lead=8, tune=[(0, S, 16), (S, 1, 19), (1 + S, .4, 21), (2, S, 23), (2 + S, 1, 19), (3 + S, .4, 16), (4, S, 17), (4 + S, .4, 21), (5, S, 24), (5 + S, 1, 28), (6 + S, .4, 23), (7, S, 21), (7 + S, 2.5, 19)]),
    'skip': dict(SWING, lead=8, tune=[(S, .4, 21), (1, S, 19), (1 + S, .4, 16), (2, 1, 13), (3, S, 16), (3 + S, 1.2, 21), (5, S, 21), (5 + S, .4, 17), (6, S, 16), (6 + S, .4, 17), (7, S, 23), (7 + S, 2.5, 26)]),
    'night': dict(lead=5, chords=[(0, 0, (3, 7, 14)), (2, 5, (3, 9, 12)), (4, 0, (3, 7, 10)), (6, 5, (3, 9, 12)), (8, 0, (4, 7, 9))], walk=(0, None, 5, None, 0, None, 5, None, 0),
                  tune=[(0, 1.5, 22), (1 + S, .4, 19), (2, 1.5, 21), (3 + S, .4, 14), (4, 3, 15)]),
    'plain': dict(lead=4, chords=[(0, 0, (4, 7)), (2, 9, (4, 12)), (3, 5, (9, 12)), (4, 0, (4, 7))], walk=(0, None, 9, 5, 0, None, None),
                  tune=[(0, 1.5, 16), (1.5, .5, 14), (2, 1, 12), (3, 1, 9), (4, 3, 7)])}
SCORES = {  # room: key (MIDI note), beats a minute, tune, lead instruments, brushes
    'entrance': (60, 118, 'stroll', (vibes,), True), 'laurens': (65, 112, 'skip', (reed,), True),
    'nightschool': (57, 84, 'night', (celesta,), False), 'tamassee': (62, 122, 'stroll', (reed, celesta), True),
    'denmark': (58, 64, 'plain', (reed,), False), 'airbase': (63, 126, 'skip', (vibes,), True),
    'century': (55, 108, 'stroll', (celesta,), True), 'campus': (67 - 12, 120, 'skip', (vibes, celesta), True),
    'today': (60, 118, 'stroll', (vibes, reed, celesta), True)}


def play(score, closing=False):
    """Return (music, seconds before the voice may enter)."""
    key, bpm, name, leads, brushes = score
    beat, tune = 60 / bpm, TUNES[name]
    full = len(leads) > 2
    out = np.zeros(int(SR * 12))

    def add(sound, at, gain):
        i = int(at * beat * SR)
        out[i:i + len(sound)] += gain * sound[:max(0, len(out) - i)]

    if closing:
        if name == 'plain': chords, melody = [(0, 5, (9, 12)), (1, 0, (4, 7))], [(0, 1, 9), (1, 1.6, 7)]
        elif name == 'night': chords, melody = [(0, 5, (3, 9)), (1, 0, (4, 7, 9))], [(0, S, 21), (S, .4, 17), (1, 1.8, 16)]
        elif full: chords, melody = [(0, 2, (5, 9, 4)), (2, 7, (5, 11, 4)), (4, 0, (4, 7, 14, 9))], [(0, S, 17), (S, .4, 21), (1, S, 24), (1 + S, .4, 28), (2, S, 26), (2 + S, .4, 23), (3, 1, 21), (4, 2.4, 24)]
        else: chords, melody = [(0, 2, (5, 9)), (1, 7, (5, 11, 4)), (2, 0, (4, 7, 9))], [(0, S, 21), (S, .4, 17), (1, S, 16), (1 + S, .4, 23), (2, 2, 19)]
        roots = {at: r for at, r, _ in chords}
    else:
        chords, melody = tune['chords'], tune['tune']
        roots = {i: r for i, r in enumerate(tune['walk']) if r is not None}
    for at, d, note in melody:
        for i, inst in enumerate(leads): add(inst(hz(key + note + (12 if inst is celesta and note < 24 else 0)), d * beat), at, .5 / (1 + .5 * i))
    ends = [c[0] for c in chords[1:]] + [chords[-1][0] + (3 if closing else 1)]
    for (at, _, notes), end in zip(chords, ends):
        for n in notes: add(reed(hz(key + n), (end - at) * beat * .94), at, .1)
        if brushes and not closing:                    # light off-beat chords
            for n in notes: add(vibes(hz(key + n), .05, 7), at + 1, .16)
    for at, r in roots.items():
        add(bass(hz(key - 24 + (r + 12 if key - 24 + r < 34 else r)), beat * (2.4 if at == max(roots) else .95 if brushes else 1.8)), at, .55)
    if brushes:
        for b in range(int(max(roots)) + (0 if closing else 1)):
            add(brush(beat, False), b, 1); add(brush(.18, True), b + (0 if b % 2 else S), 1)
    if closing and full: add(brush(.3, True), 4, 1.6)
    end = int(((chords[-1][0] * beat) + (2.2 if name == 'plain' else 1.9 if full else 1.4)) * SR) if closing else len(out)
    out = out[:end] * np.minimum(1, np.arange(end)[::-1] / (SR * (1.1 if closing else .1)))
    return room(eq(out, 1), .35, .7), tune['lead'] * beat


# ---- Put a room together -----------------------------------------------------------------------
def loudness(path):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1])


def produce(tts, lines, score, guide, mp3, wav):
    calm = score[2] == 'plain'
    said, starts = speak(tts, guide, lines, calm)
    voice = compress(eq(said))
    voice *= db(-19) / level(voice)
    voice = np.tanh(voice * 1.6) / 1.6                  # soft valve-like saturation
    voice = room(np.concatenate([voice, np.zeros(SR // 2)]), .11)

    music, lead = play(score)
    tag, _ = play(score, closing=True)
    lead += .12
    tag_at = lead + len(said) / SR + (.7 if calm else .4)
    mix = np.zeros(int(SR * tag_at) + len(tag) + SR // 5)
    at = np.arange(len(music)) / SR
    volume = np.interp(at, [0, lead - .8, lead - .05, lead + 3, lead + 5], [0, 0, -26, -32, -90])   # duck, then gone
    bar = music[:int(lead * SR)]
    gain = db(-23 - (3 if score[2] in ('night', 'plain') else 0)) / level(bar)
    n = min(len(mix), len(music))
    mix[:n] += (music * gain * db(volume))[:n]
    mix[int(SR * tag_at):][:len(tag)] += tag * gain
    i = int(SR * lead)
    mix[i:i + len(voice)] += voice[:len(mix) - i]
    mix += surface(len(mix)) * np.minimum(1, np.minimum(np.arange(len(mix)), np.arange(len(mix))[::-1]) / (SR * .4))

    sf.write(wav, mix, SR, subtype='FLOAT')
    change = -18 - loudness(wav)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', f'volume={change}dB,aresample=44100,alimiter=limit=0.8:level=false:attack=3:release=60',
                    '-ac', '1', '-b:a', '80k', '-map_metadata', '-1', mp3], check=True)
    return {'length': round(len(mix) / SR, 2), 'lines': [[round(lead + s, 2), l] for s, l in zip(starts, lines)]}


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == '--cues':
        cues = {k: json.load(open(f'{sys.argv[2]}/{k}.json')) for k in LINES}
        with open(f'{ROOT}/js/cues.js', 'w') as f:
            f.write('// Written by tools/make_audio.py: [start second, sentence]\nexport default ' + json.dumps(cues, indent=1) + ';\n')
        sys.exit()
    import soundfile as sf
    from kokoro_onnx import Kokoro
    samples = sys.argv[1] == '--samples'
    model, work = sys.argv[2:4] if samples else sys.argv[1:3]
    os.makedirs(work, exist_ok=True)
    tts = Kokoro(f'{model}/kokoro-v1.0.onnx', f'{model}/voices-v1.0.bin')
    if samples:
        for g in GUIDES:
            produce(tts, LINES['entrance'][:2], SCORES['entrance'], g, f'{work}/guide-{g}.mp3', f'{work}/guide-{g}.wav')
            os.remove(f'{work}/guide-{g}.wav')
        sys.exit()
    for name in sys.argv[3:] or LINES:
        cue = produce(tts, LINES[name], SCORES[name], 'a', f'{ROOT}/assets/audio/{name}.mp3', f'{work}/{name}.wav')
        json.dump(cue, open(f'{work}/{name}.json', 'w'))
        print(name, cue['length'], flush=True)
