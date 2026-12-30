"""Make the museum's audio guide: an original designed voice in the manner of a 1940s studio narrator.

  python make_audio.py takes MODEL_DIR WORK_DIR [room ...]   speak every line several times (hours on a CPU)
  python make_audio.py pick  MODEL_DIR WORK_DIR [room ...]   measure the takes and choose the best of each line
  python make_audio.py mix   WORK_DIR [room ...]             pauses, radio sound and stings; writes assets/audio/ROOM.mp3
  python make_audio.py cues  WORK_DIR                        join the timings into js/cues.js

Words come from tools/narration.json, one entry per caption:
  text    what is spoken and shown        how    note for whoever directs a new reading
  beats   {"words": seconds}: the pause after these words (others keep the voice's own, within limits)
  splice  {"words": name}: end the line with tools/voice/NAME.flac
  after   the pause after the line        pace   1 is as spoken, .93 is slower
js/cues.js holds {room: {length, lines: [[start second, text], ...]}}; the opening sting is counted.

The voice was designed from a written description with Qwen3-TTS VoiceDesign (Apache 2.0). tools/voice/guide.flac is that
made-up voice reading tools/voice/guide.txt; Qwen3-TTS Base reads the script in the same voice. No real person was copied.
takes: pip install qwen-tts soundfile         pick: pip install "torch==2.7.1" speechbrain faster-whisper librosa soundfile
mix: pip install numpy soundfile; ffmpeg.     Models are fetched from huggingface.co into MODEL_DIR the first time."""
import difflib, glob, json, os, re, subprocess, sys, urllib.request, zipfile
import numpy as np

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
LINES = json.load(open(f'{TOOLS}/narration.json'))
SR = 24000
db = lambda x: 10 ** (x / 20)

# Spelling for the ear only; captions keep the real text.
SAY = [('Wil Lou', 'Will Lou'), ('3300', 'thirty-three hundred'), ('March 10,', 'March tenth,'), ('B-25', 'B twenty-five'),
       ('Oconee', 'Oh-cone-ee'), ('Tamassee', 'Tuh-massy'), ('Erskine', 'Erskin')]
MODELS = {
    'base': ('Qwen/Qwen3-TTS-12Hz-1.7B-Base', 'config.json generation_config.json merges.txt vocab.json tokenizer_config.json preprocessor_config.json '
             'speech_tokenizer/config.json speech_tokenizer/configuration.json speech_tokenizer/preprocessor_config.json speech_tokenizer/model.safetensors model.safetensors'),
    'whisper': ('Systran/faster-whisper-small.en', 'config.json model.bin tokenizer.json vocabulary.txt'),
    'ecapa': ('speechbrain/spkrec-ecapa-voxceleb', 'hyperparams.yaml embedding_model.ckpt mean_var_norm_emb.ckpt classifier.ckpt label_encoder.txt'),
    'utmos': ('balacoon/utmos', 'utmos.jit')}


def fetch(folder, name):
    repo, files = MODELS[name]
    for f in files.split():
        path = f'{folder}/{name}/{f}'
        if os.path.exists(path): continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(f'https://huggingface.co/{repo}/resolve/main/{f}', path + '.part')
        os.rename(path + '.part', path)
    return f'{folder}/{name}'


def spoken(line):
    text = line.get('say', line['text'])
    for a, b in SAY: text = text.replace(a, b)
    return text


# ---- Takes -------------------------------------------------------------------------------------
def takes(models, work, rooms, count=2, batch=2):
    import soundfile as sf, torch
    from qwen_tts import Qwen3TTSModel
    tts = Qwen3TTSModel.from_pretrained(fetch(models, 'base'), device_map='cpu', dtype=torch.float32, attn_implementation='sdpa')
    voice = tts.create_voice_clone_prompt(ref_audio=f'{TOOLS}/voice/guide.flac', ref_text=open(f'{TOOLS}/voice/guide.txt').read().strip())
    jobs = [(f'{work}/{room}/{i}-{t}.wav', spoken(line), t) for t in range(count) for room in rooms for i, line in enumerate(LINES[room])]
    jobs = [j for j in jobs if not os.path.exists(j[0])]
    for n in range(0, len(jobs), batch):
        part = jobs[n:n + batch]
        torch.manual_seed(1000 * part[0][2] + n)
        sound, rate = tts.generate_voice_clone(text=[j[1] for j in part], language=['English'] * len(part), voice_clone_prompt=voice * len(part), max_new_tokens=450)
        for (path, _, _), x in zip(part, sound):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            sf.write(path, x, rate)
        print(f'{n + len(part)}/{len(jobs)}', flush=True)


# ---- Choosing ----------------------------------------------------------------------------------
NUM = {'29th': 'twenty ninth', '10th': 'tenth', '1st': 'first'}
SAME = [('lawrence', 'laurens'), ('will lou', 'wil lou'), ('erskin ', 'erskine '), ('oh cone ee', 'oconee'), ('tuh massy', 'tamassee')]
plain = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ').replace('%', ' percent'))


def number_free(s):
    """Recognisers write 1921 or 'nineteen twenty-one' as they like, so numbers are left out of the word check."""
    words = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand twentyninth ninth tenth oh dollars'.split()
    s = plain(s)
    for a, b in SAME: s = s.replace(a, b)
    return [w for w in s.split() if w not in words and not re.search(r'\d', w)]


def pick(models, work, rooms):
    import librosa, torch
    from faster_whisper import WhisperModel
    from speechbrain.inference.speaker import EncoderClassifier
    hear = WhisperModel(fetch(models, 'whisper'), device='cpu', compute_type='int8')
    ecapa = fetch(models, 'ecapa')
    who = EncoderClassifier.from_hparams(ecapa, savedir=ecapa, overrides={'pretrained_path': ecapa})
    jit = fetch(models, 'utmos') + '/utmos.jit'
    if not os.path.exists(jit + '.cpu'):               # the published file asks for a graphics card
        with zipfile.ZipFile(jit) as a, zipfile.ZipFile(jit + '.cpu', 'w', zipfile.ZIP_STORED) as b:
            for n in a.namelist(): b.writestr(n, a.read(n).replace(b'"cuda:0"', b'"cpu"') if n.endswith('.py') else a.read(n))
    judge = torch.jit.load(jit + '.cpu', map_location='cpu')

    def face(x):
        e = who.encode_batch(torch.from_numpy(x)[None])[0, 0].numpy()
        return e / np.linalg.norm(e)
    anchor = face(librosa.load(f'{TOOLS}/voice/guide.flac', sr=16000)[0])
    for room in rooms:
        chosen = []
        for i, line in enumerate(LINES[room]):
            best = None
            for path in sorted(glob.glob(f'{work}/{room}/{i}-*.wav')):
                x = librosa.load(path, sr=16000)[0]
                words = [[w.word.strip(), w.start, w.end] for s in hear.transcribe(x, language='en', word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
                want, got = number_free(spoken(line)), number_free(' '.join(w[0] for w in words))
                wrong = sum(max(b - a, d - c) for op, a, b, c, d in difflib.SequenceMatcher(None, want, got, False).get_opcodes() if op != 'equal')
                pitch = librosa.pyin(x, fmin=55, fmax=400, sr=16000, frame_length=1024, hop_length=256)[0]
                pitch = pitch[~np.isnan(pitch)]
                move = float((12 * np.log2(pitch / np.median(pitch))).std())
                with torch.no_grad(): quality = float(judge(torch.from_numpy((x * 32767).astype('int16'))[None]))
                like = float(face(x) @ anchor)
                glued = run_on(librosa.load(path, sr=SR)[0], line, words)
                pace = len(spoken(line).split()) / len(x) * 16000 * 60
                aim, spread = (135, 3.5) if line.get('calm') else (160, 5.5)
                score = quality + 2 * like - .6 * wrong - .014 * abs(pace - aim) - .28 * abs(move - spread) - .7 * glued
                take = dict(take=path, score=round(score, 2), wrong=wrong, glued=glued, quality=round(quality, 2), like=round(like, 2), move=round(move, 1), pitch=round(float(np.median(pitch))), pace=round(pace), words=words)
                if wrong: take['heard'] = ' '.join(w[0] for w in words)
                if not best or score > best['score']: best = take
            chosen.append(best)
            print(room, i, {k: v for k, v in best.items() if k != 'words'}, flush=True)
        json.dump(chosen, open(f'{work}/{room}.pick.json', 'w'))


# ---- Pauses ------------------------------------------------------------------------------------
def quiet_runs(x):
    hop = SR // 200
    e = np.sqrt([np.mean(x[i:i + 2 * hop] ** 2) for i in range(0, len(x), hop)])
    still, runs, start = e < e.max() * .025, [], None
    for i, s in enumerate(list(still) + [False]):
        if s and start is None: start = i
        if not s and start is not None:
            if i - start > 16: runs.append((start * hop, min(len(x), i * hop)))
            start = None
    return runs


def when(words, line, upto):
    """The second at which the first `upto` letters of the line have been spoken: same word, about the same place."""
    text, heard = line['text'], [plain(w[0]).replace(' ', '') for w in words]
    share, last = len(text[:upto].split()) / len(text.split()), plain(text[:upto]).split()[-1]
    near = [k for k, w in enumerate(heard) if w == last] or range(len(heard))
    return words[min(near, key=lambda k: abs((k + 1) / len(heard) - share))][2]


def run_on(x, line, words):
    """How many sentence ends the voice ran over without a break."""
    ends = [m.end() for m in re.finditer(r'\w[.?!](?= )', line['text'])]
    breaks = [sum(b) / 2 / SR for b in quiet_runs(x)]
    return sum(not any(abs(b - when(words, line, e)) < .45 for b in breaks) for e in ends)


def paced(x, line, words):
    """Trim the ends and set the pauses between sentences."""
    loud = np.flatnonzero(np.abs(x) > db(-42) * np.abs(x).max())
    x[max(0, loud[-1] + SR // 8):] = 0
    x = x[:loud[-1] + SR // 7].copy()
    ask, text = {}, line['text']
    for phrase, secs in line.get('beats', {}).items():
        if phrase not in text: raise SystemExit(f'Not in the line: {phrase}')
        ask[when(words, line, text.index(phrase) + len(phrase))] = secs
    for k, (word, _, end) in enumerate(words[:-1]):     # a breath after every sentence, not all alike
        if word[-1] in '.?!' and end not in ask and plain(word) not in ('dr', 'ms', 'mr'): ask[end] = (.42, .5, .45, .54)[k % 4]
    runs, out, at = quiet_runs(x), [], 0
    put = {}
    for t, s in ask.items():
        r = min(range(len(runs)), key=lambda r: abs(sum(runs[r]) / 2 / SR - t), default=None)
        if r is not None and abs(sum(runs[r]) / 2 / SR - t) < .45: put[r] = max(s, put.get(r, 0))
    for r, (a, b) in enumerate(runs):
        if a < SR * .05 or b >= len(x) - 1: continue
        length = put.get(r, min((b - a) / SR, .42))
        gap, mid = int(length * SR), (a + b) // 2
        keep = min(gap, b - a) // 2
        out += [x[at:a + keep], np.zeros(max(0, gap - 2 * keep))]
        at = b - keep
    x = np.concatenate(out + [x[at:]])
    start = max(0, np.flatnonzero(np.abs(x) > db(-42) * np.abs(x).max())[0] - SR // 40)
    x = x[start:]
    return x * np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (SR * .006))


def spliced(x, line, words):
    """End the line with approved recordings from tools/voice: the motto must sound the same, and right, every time."""
    import soundfile as sf
    names = line.get('splice', {})
    if not names: return paced(x, line, words)
    first = min(line['text'].index(phrase) for phrase in names)
    t = when(words, line, first)
    after = min([w[1] for w in words if w[1] >= t] or [t])
    spots = range(int((t - .05) * SR), int((after + .1) * SR), SR // 400)
    cut = min(spots, key=lambda i: np.mean(x[max(0, i - 120):i + 120] ** 2))
    kept = {k: v for k, v in line.get('beats', {}).items() if line['text'].index(k) + len(k) < first}
    out = [paced(x[:cut], dict(line, text=line['text'][:first].strip(), beats=kept), [w for w in words if w[2] <= t + .01])]
    out[0] = out[0] / level(out[0]) * db(-20)
    for phrase, name in names.items():
        before = line['text'][:line['text'].index(phrase)].strip()
        gap = next((v for k, v in line['beats'].items() if before.endswith(k)), .48)
        clip = sf.read(f'{TOOLS}/voice/{name}.flac')[0]
        out += [np.zeros(int(SR * gap)), clip / level(clip) * db(-20)]
    return np.concatenate(out)


def stretch(x, pace, tmp):
    if pace == 1: return x
    import soundfile as sf
    sf.write(tmp, x, SR, subtype='FLOAT')
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', tmp, '-af', f'atempo={pace}', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


# ---- The sound of a 1940s studio broadcast -----------------------------------------------------
# Level by band, in dB under the strongest: between a network broadcast and a later stage recording.
BANDS = dict(zip((60, 100, 150, 250, 400, 630, 1000, 1600, 2500, 3500, 4500, 5500, 7000, 9000),
                 (-10, -3, -2, 0, 0, -5, -3, -8, -11, -15, -24, -37, -52, -66)))
STUDIO = {60: -12, 120: 0, 3500: 0, 5000: -10, 7000: -35, 9000: -60}
NOISE = {60: -20, 150: -6, 400: 0, 1500: 0, 4000: -6, 5500: -22, 9000: -60}


def eq(x, points):
    n = len(x) + SR
    f = np.log2(np.maximum(np.fft.rfftfreq(n, 1 / SR), 1))
    return np.fft.irfft(np.fft.rfft(x, n) * db(np.interp(f, np.log2(list(points)), list(points.values()))), n)[:len(x)]


def balance(x):
    power, f = np.abs(np.fft.rfft(x)) ** 2, np.fft.rfftfreq(len(x), 1 / SR)
    level = {c: 10 * np.log10(power[(f > c / 1.19) & (f < c * 1.19)].mean() + 1e-12) for c in BANDS}
    return {c: v - max(level.values()) for c, v in level.items()}


def broadcast(x):
    """Turn the voice towards BANDS: forward middle, soft top."""
    for _ in range(3):
        now = balance(x)
        x = eq(x, {c: float(np.clip(BANDS[c] - now[c], -30, 12)) for c in BANDS})
    return x


def compress(x, ratio=2.4, below=9):
    hop = SR // 200
    env = np.sqrt([np.mean(x[i:i + 2 * hop] ** 2) for i in range(0, len(x), hop)]) + 1e-6
    over = np.maximum(0, 20 * np.log10(env / (np.percentile(env, 90) * db(-below)))) * (1 - 1 / ratio)
    g, gain = 0.0, []
    for o in over:
        g += (o - g) * (.4 if o > g else .03)
        gain.append(-g)
    return x * db(np.interp(np.arange(len(x)), np.arange(len(gain)) * hop, gain))


def level(x):
    return np.sqrt(np.mean(x[np.abs(x) > .02 * np.abs(x).max()] ** 2))


def studio(x, wet=.05):
    """The short, dead sound of a small studio."""
    rng, t = np.random.default_rng(7), np.arange(int(SR * .28)) / SR
    ir = np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, 'same') * np.exp(-t * 22) * np.minimum(1, t / .008)
    ir /= np.sqrt((ir ** 2).sum())
    n = len(x) + len(ir)
    return x + wet * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]


def surface(n):
    """Soft hiss and a few ticks, faded at both ends."""
    rng, ticks = np.random.default_rng(3), np.zeros(n)
    at = rng.integers(0, n, max(1, int(n / SR * .8)))
    ticks[at] = rng.uniform(-1, 1, len(at)) ** 3
    k = np.arange(n)
    return (eq(rng.standard_normal(n), NOISE) * db(-47) + eq(ticks, NOISE) * db(-27)) * np.minimum(1, np.minimum(k, k[::-1]) / (SR * .4))


def measure(path):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', log)[-1])


def save(x, mp3, wav, target=-18):
    import soundfile as sf
    sf.write(wav, x, SR, subtype='FLOAT')
    gain = target - measure(wav)[0]
    for _ in range(2):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', f'volume={gain}dB,aresample=192000,alimiter=limit=0.76:level=false:attack=3:release=80,aresample=44100',
                        '-ac', '1', '-b:a', '96k', '-map_metadata', '-1', mp3], check=True)
        got = measure(mp3)
        gain += target - got[0]
    return got


def mix(work, rooms):
    import music, soundfile as sf
    for room in rooms:
        parts, starts, t = [], [], 0
        for line, best in zip(LINES[room], json.load(open(f'{work}/{room}.pick.json'))):
            x = spliced(sf.read(best['take'])[0], line, best['words'])
            x = stretch(x / level(x) * db(-21 if line.get('calm') else -20), line.get('pace', 1), f'{work}/tmp.wav')
            rest = np.zeros(int(SR * line.get('after', .5)))
            starts.append(t / SR)
            parts += [x, rest]
            t += len(x) + len(rest)
        voice = compress(broadcast(np.concatenate(parts[:-1])))
        voice = np.tanh(voice / level(voice) * db(-19) * 2) / 2
        sting, lead = music.opening(room)
        lead -= .3                                     # come in on the last chord
        tag = eq(music.closing(room), STUDIO) * db(-1)
        sting = eq(sting * db(np.interp(np.arange(len(sting)) / SR, [lead - .35, lead + .1], [0, -13])), STUDIO) * db(-1)
        i = int(lead * SR)
        j = i + len(voice) + int(SR * LINES[room][-1].get('after', .5))
        out = np.zeros(max(j + len(tag) + SR // 4, len(sting)))
        out[:len(sting)] += sting
        out[i:i + len(voice)] += voice
        out[j:j + len(tag)] += tag
        out = studio(out) + surface(len(out))
        got = save(out, f'{ROOT}/assets/audio/{room}.mp3', f'{work}/tmp.wav')
        json.dump({'length': round(len(out) / SR, 2), 'lines': [[round(lead + s, 2), l['text']] for s, l in zip(starts, LINES[room])]}, open(f'{work}/{room}.cue.json', 'w'))
        spoken_words = sum(len(l['text'].split()) for l in LINES[room])
        print(f'{room}: {len(out) / SR:.1f} s, voice {len(voice) / SR:.1f} s, {spoken_words / len(voice) * SR * 60:.0f} words a minute, {got[0]} LUFS, peak {got[1]} dBTP', flush=True)


def cues(work):
    data = {room: json.load(open(f'{work}/{room}.cue.json')) for room in LINES}
    with open(f'{ROOT}/js/cues.js', 'w') as f:
        f.write('// Written by tools/make_audio.py: [start second, sentence]\nexport default ' + json.dumps(data, indent=1, ensure_ascii=False) + ';\n')


if __name__ == '__main__':
    step, args = (sys.argv[1:2] or [''])[0], sys.argv[2:]
    if step in ('takes', 'pick') and len(args) > 1: {'takes': takes, 'pick': pick}[step](args[0], args[1], args[2:] or list(LINES))
    elif step == 'mix' and args: mix(args[0], args[1:] or list(LINES))
    elif step == 'cues' and args: cues(args[0])
    else: sys.exit(__doc__)
