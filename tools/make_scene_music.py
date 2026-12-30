"""Scene music for the walk-through museum: a short passage from an old record, played as a visitor enters a room.

  python3 -I tools/make_scene_music.py WORKDIR      downloads into WORKDIR, writes assets/audio/music/ROOM.mp3 + credits.json

Every record is American and was issued before 1926. The files come from the Hugging Face dataset
SoundSafari/Public-Domain-Music, a copy of Free Music Archive files whose tags name the FMA page.
Passages were chosen by measurement (level, melody trace, repeats), not by ear.
Needs ffmpeg. Each download is checked against the SHA-256 (first 16 digits) of the file the cuts were measured on."""
import hashlib, json, re, subprocess, sys, unicodedata, urllib.parse, urllib.request
from pathlib import Path

BASE = 'https://huggingface.co/datasets/SoundSafari/Public-Domain-Music/resolve/main/'
FMA = 'https://freemusicarchive.org/music/'
OUT = Path(__file__).resolve().parent.parent / 'assets/audio/music'
LUFS, PEAK = -20.0, -2.5                               # peak leaves room for what MP3 coding adds
CLEAN = 'aformat=channel_layouts=mono,adeclick=w=55:o=75:t=3,afftdn=nr=8:nf=-38:tn=1,highpass=f=80'
PD = 'US recording issued before 1926, so public domain in the US (17 U.S.C. 1401). '
MARK = 'The file is marked "Public Domain Mark 1.0".'
PDC = 'The file is marked "Public Domain".'

# room: (file, sha256[:16], start, end, fade in, fade out, title, performer, year, FMA page, rights)
ROOMS = {
    'entrance': ("Victor Herbert Orchestra - 1910 - Farandole from L'Arlésienne (Bizet).mp3", 'f13220678a651bb1', 0.90, 10.92, .02, .10,
        "Farandole from L'Arlésienne (Georges Bizet)", "Victor Herbert's Orchestra", 1910,
        'Victor_Herbert_Orchestra/Edison_Cylinders/victor_herbert_orchestra_-_edison_cylinders_-_1910_-_farandole_from_larlsienne_bizet',
        PD + 'Edison cylinder; the year is the one in the file title. ' + MARK),
    'laurens': ("Valentine Abt - Angel's Serenade.mp3", 'd5614719cd1c955f', 3.28, 19.20, .10, .60,
        "Angel's Serenade (Gaetano Braga)", 'Valentine Abt, mandolin, with orchestra', 1905,
        'Valentine_Abt/Antique_Phonograph_Music_Program_11032009/Valentine_Abt_-_Angels_Serenade',
        PD + 'Victor 4495, recorded 29 May 1905. ' + PDC),
    'nightschool': ('Venetian Trio - Evening Chimes.mp3', 'f0c3bf7a669cee1b', 41.47, 53.10, .03, .30,
        'Evening Chimes', 'Venetian Trio, with William H. Reitz, bells', 1915,
        'Venetian_Trio/Antique_Phonograph_Music_Program_071409/Evening_Chimes',
        PD + 'Victor 18018, recorded 21 May 1915, released June 1916. ' + PDC),
    'tamassee': ('George Stehl - Original Jigs and Reels.mp3', '50b2f9261aa72d9c', 0.12, 15.17, .12, .25,
        'Original Jigs and Reels', 'George Stehl, violin, with orchestra', 1910,
        'George_Stehl/Antique_Phonograph_Music_Program_01132009/Original_Jigs_and_Reels',
        PD + 'Columbia matrix 4828, recorded about 1910. ' + PDC),
    'denmark': ('Victor Herbert Orchestra - 1913 - Chanson Triste.mp3', 'b1c9302b7fa96851', 0.80, 15.78, .02, .70,
        'Chanson Triste, op. 40 no. 2 (P. I. Tchaikovsky)', "Victor Herbert's Orchestra", 1913,
        'Victor_Herbert_Orchestra/Edison_Cylinders/victor_herbert_orchestra_-_edison_cylinders_-_1913_-_chanson_triste',
        PD + 'Edison Blue Amberol 1785, about April 1913. ' + MARK),
    'airbase': ('Paul Whiteman And His Ambassador Orchestra - Whispering Fox Trot.mp3', 'df1b0b0294584fb6', 20.08, 38.98, .02, .90,
        'Whispering (John Schonberger)', 'Paul Whiteman and his Ambassador Orchestra', 1920,
        'Paul_Whiteman_And_His_Ambassador_Orchestra/Antique_Phonograph_Music_Program_082509/Whispering_Fox_Trot',
        PD + 'Victor 18690, recorded 23 August 1920. ' + PDC),
    'century': ('Victor Herbert Orchestra - 1910 - Fleurette.mp3', 'f347b6c20653fc7c', 25.80, 43.05, .02, .25,
        'Fleurette (Victor Herbert)', "Victor Herbert's Orchestra", 1910,
        'Victor_Herbert_Orchestra/Edison_Cylinders/victor_herbert_orchestra_-_edison_cylinders_-_1910_-_fleurette',
        PD + 'Edison Standard cylinder 10380. ' + MARK),
    'campus': ('All Star Trio - Fluffy Ruffles.mp3', '570c86c2adc856a0', 16.02, 29.50, .02, .12,
        'Fluffy Ruffles (George Hamilton Green)', 'All Star Trio, with George Hamilton Green, xylophone', 1919,
        'All_Star_Trio/Antique_Phonograph_Music_Program_05192009/Fluffy_Ruffles',
        PD + 'Victor matrix B-23326, recorded 5 November 1919. ' + PDC),
    'today': ('Princes Band - Auld Lang Syne.mp3', 'f637c22f7b8ab964', 16.79, 29.68, .02, .25,
        'Auld Lang Syne (traditional)', "Prince's Band", 1914,
        'Princes_Band/Antique_Phonograph_Music_Program_12292009/Princes_Band_-_Auld_Lang_Syne',
        PD + 'Columbia A1544, recorded 21 May 1914. ' + PDC),
}

def ffmpeg(*args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-y', '-threads', '1', *map(str, args)],
                          check=True, capture_output=True, text=True).stderr

def loudness(path):
    text = ffmpeg('-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-').split('Summary:')[1]
    return float(re.search(r'I:\s+(-?[\d.]+)', text)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', text)[1])

def fetch(name, digest, work):
    path = work / (digest + '.mp3')
    if not path.exists():
        request = urllib.request.Request(BASE + urllib.parse.quote(unicodedata.normalize('NFD', name)), headers={'User-Agent': 'scene-music-fetch/1.0'})
        path.write_bytes(urllib.request.urlopen(request, timeout=90).read())
    if hashlib.sha256(path.read_bytes()).hexdigest()[:16] != digest:
        raise SystemExit(f'{name}: not the file the cuts were measured on')
    return path

def main(work):
    work.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    credits = []
    for room, (name, digest, start, end, fin, fout, title, performer, year, page, rights) in ROOMS.items():
        source, wav, mp3 = fetch(name, digest, work), work / f'{room}.wav', OUT / f'{room}.mp3'
        length = end - start
        ffmpeg('-i', source, '-map', '0:a:0', '-af', f'{CLEAN},atrim={start}:{end},asetpts=PTS-STARTPTS,'
               f'afade=t=in:d={fin},afade=t=out:st={length - fout:.3f}:d={fout}', '-ar', 44100, wav)
        gain = LUFS - loudness(wav)[0]
        for _ in range(3):                             # the limiter can take a little off, so correct and repeat
            ffmpeg('-i', wav, '-af', f'volume={gain:.2f}dB,aresample=176400,alimiter=limit={PEAK}dB:level=0:attack=2:release=60,'
                   'aresample=44100', '-map_metadata', -1, '-ac', 1, '-c:a', 'libmp3lame', '-b:a', '96k',
                   '-write_xing', 1, '-id3v2_version', 0, '-fflags', '+bitexact', '-flags:a', '+bitexact', mp3)
            level, peak = loudness(mp3)
            if abs(LUFS - level) < .2: break
            gain += LUFS - level
        print(f'{room:12s} {length:5.2f} s  {level:6.1f} LUFS  {peak:5.1f} dBTP  gain {gain:+.1f} dB')
        credits.append(dict(room=room, title=title, performer=performer, year=year, source=FMA + page, rights=rights))
    (OUT / 'credits.json').write_text(json.dumps(credits, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main(Path(sys.argv[1]))
