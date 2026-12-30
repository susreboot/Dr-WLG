"""Drawn surfaces of the Voorhees room: the lesson on the slate, copybook pages, sheet music, the globe and the wall map. Everything written here is a plain exercise made for the reconstruction, not a copy of a document."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from ornament import noise as _noise
from denmark_geo import LAND, COUNTIES
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/fonts/')
def hand(n): return ImageFont.truetype(FONT + 'playwrite-us-trad-latin-400-normal.woff2', n)
def serif(n, w=600): return ImageFont.truetype(FONT + f'besley-latin-{w}-normal.woff2', n)
def noise(n, cells, r, o=4): return _noise(n, n, cells, r, o)

def lesson(path, w=1536, h=640):
    """A slate board with a lesson for grown-ups on it: letters, two sentences to copy, three sums. Chalk drags, breaks up and leaves dust where the felt has been."""
    out = {m: f'{path}/lesson_{m}.png' for m in 'dr'}; r = np.random.default_rng(12); rr = random.Random(4); c = Image.new('L', (w, h), 0)
    for i in range(46):
        x, y, q, a = r.uniform(-100, w), r.uniform(-60, h), r.uniform(120, 420), r.uniform(180, 330); k = Image.new('L', (w, h), 0); ImageDraw.Draw(k).arc((x, y, x + q * 2, y + q), a, a + r.uniform(30, 90), fill=int(r.uniform(16, 42)), width=int(r.uniform(30, 64))); c = Image.fromarray(np.maximum(np.asarray(c) * .985, np.asarray(k.filter(ImageFilter.GaussianBlur(8)))).astype(np.uint8))
    ink = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(ink)
    def line(x, y, t, n, tilt=0):
        f = hand(n * 2); g = Image.new('L', (int(f.getlength(t)) + 80, n * 5), 0); ImageDraw.Draw(g).text((30, n * 1.1), t, 255, font=f, stroke_width=1); g = g.rotate(tilt, resample=Image.BICUBIC); ink.paste(255, (int(x * 2) - 30, int(y * 2 - n * 1.1)), g)
    def rule(x0, y0, x1, y1, wd=6): d.line([(x0 * 2, y0 * 2), ((x0 + x1) + rr.uniform(-3, 3), (y0 + y1) + rr.uniform(-3, 3)), (x1 * 2, y1 * 2)], fill=215, width=wd)
    for i, t in enumerate(('Aa Bb Cc Dd Ee Ff Gg', 'Hh Ii Jj Kk Ll Mm Nn', 'Oo Pp Qq Rr Ss Tt Uu')): y = 40 + i * 92; [rule(60, y + q, 960, y + q + rr.uniform(-2, 2), 2) for q in (18, 62)]; line(72, y, t, 40, .15 * (i - 1))
    rule(56, 342, 968, 338, 5); line(72, 368, 'I can read my own letters.', 38, .25); line(72, 470, 'I can write my own name.', 38, -.1); rule(1010, 50, 1016, 596, 5)
    f = serif(120, 400)
    for x, a, op, b, s in ((1060, '24', '+', '38', '62'), (1300, '75', '−', '48', '27')):
        for j, t in enumerate((a, b, s)):
            for k, q in enumerate(t): d.text(((x + 70 + k * 44 + rr.uniform(-3, 3)) * 2, (56 + j * 78 + (14 if j == 2 else 0) + rr.uniform(-3, 3)) * 2), q, 240, font=f)
        d.text(((x + 14) * 2, 136 * 2), op, 240, font=f); rule(x + 8, 222, x + 168, 219, 7)
    line(1050, 352, '1 dozen = 12', 32); line(1050, 432, '3 dozen eggs = 36', 28, .3); line(1050, 512, '4 pecks = 1 bushel', 28, -.2)
    ink = np.asarray(ink.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.55)), np.float32); grit = r.random((h, w)); grit = np.asarray(Image.fromarray((grit * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255; drag = noise(1536, 260, r, 2)[:h, :w]; ink = ink * (.98 + 1.5 * (grit - .5) + .30 * drag).clip(.30, 1)
    g = np.asarray(c, np.float32); n = noise(1536, 4, r, 6)[:h, :w]; g = g * (.7 + n * .9) + 9 * (n + .5).clip(0, 1); base = np.array((34, 39, 37))[None, None] * (1 + n * .2)[..., None]; o = base + (np.array((205, 205, 196)) - base) * (g.clip(0, 110) / 255)[..., None]; o = o + (np.array((233, 231, 221)) - o) * (ink / 255 * .90)[..., None]
    Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(out['d']); Image.fromarray(np.dstack([np.full((h, w), 255.), (.55 + (g + ink) / 255 * .5).clip(0, .95) * 255, np.zeros((h, w))]).astype(np.uint8)).save(out['r']); return out

def papers(path, S=1024):
    """Four sheets on one picture, each a quarter: letters copied in pencil (top left), sums (top right), music (bottom left), a ruled page begun and left (bottom right)."""
    p = f'{path}/papers_d.png'; q = S; r = np.random.default_rng(3); rr = random.Random(8); im = Image.new('RGB', (2 * S, 2 * S), (232, 223, 200)); d = ImageDraw.Draw(im); pen = (72, 70, 72); blue = (164, 178, 192)
    def ruled(x0, y0, n=15):
        d.line([(x0 + 120, y0), (x0 + 120, y0 + q)], fill=(206, 146, 136), width=3)
        for i in range(n): y = y0 + 110 + i * 62; d.line([(x0, y), (x0 + q, y)], fill=blue, width=3)
    def write(x, y, t, n, col=pen, f=None):
        for ch in t.split(' '):   # one word at a time, never quite on the line
            fo = f or hand(n); d.text((x, y + rr.uniform(-4, 4)), ch, col, font=fo, anchor='ls'); x += fo.getlength(ch + ' ')
    ruled(0, 0)
    for i, t in enumerate(('A a A a A a A a', 'B b B b B b', 'C c C c C c C c', 'D d D d D d', 'I can read', 'I can read', 'I can read', 'I can write', 'I can write', 'I can write my own')): write(140, 172 + i * 62 + (62 if i > 3 else 0), t, 34 + (i % 3))
    ruled(q, 0); f = serif(46, 400)
    for i in range(3):
        for j in range(3):
            a, b = rr.randint(12, 60), rr.randint(11, 39); x, y = q + 210 + i * 270, 172 + j * 248; plus = (i + j) % 2 == 0; a, b = (a, b) if plus else (a + b, b)
            write(x + 40, y, str(a), 0, f=f); write(x, y + 62, ('+' if plus else '−') + ' ' + str(b), 0, f=f); d.line([(x - 5, y + 78), (x + 110, y + 76)], fill=pen, width=4); write(x + 40, y + 124, str(a + b if plus else a - b), 0, f=f) if (i, j) != (2, 2) else None
    for k in range(5):   # piano score: staves, bar lines and notes, no known tune
        for h_ in (0, 1):
            y0 = q + 120 + k * 172 + h_ * 76
            for i in range(5): d.line([(70, y0 + i * 10), (q - 60, y0 + i * 10)], fill=(60, 54, 48), width=2)
            x = 130
            while x < q - 90:
                s = rr.randint(0, 8); y = y0 + s * 5; d.ellipse((x - 8, y - 5, x + 8, y + 6), fill=(38, 33, 29)); up = s > 3; X = x + 7 if up else x - 7; d.line([(X, y), (X, y - 32 if up else y + 32)], fill=(38, 33, 29), width=3); x += rr.choice((34, 34, 46, 62))
        y0 = q + 120 + k * 172; d.line([(70, y0), (70, y0 + 116)], fill=(38, 33, 29), width=5); [d.line([(70 + (q - 130) * i / 4, y0), (70 + (q - 130) * i / 4, y0 + 116)], fill=(60, 54, 48), width=3) for i in range(1, 5)]
    ruled(q, q); [write(q + 140, q + 172 + i * 62, t, 34) for i, t in enumerate(('My name is', 'My name is'))]
    im = im.resize((S, S), Image.LANCZOS); n = noise(S, 5, r, 5); a = np.asarray(im, np.float32) * (1 + n * .07 + r.normal(0, .008, (S, S)))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p); return {'d': p}

def globe(path, w=1024, h=512):
    """Coastlines in the varnished colours of a school globe. No borders and no names."""
    p = f'{path}/globe_d.png'; W, H = w * 2, h * 2; r = np.random.default_rng(9); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); X = lambda q: ((q[0] + 180) / 360 * W, (90 - q[1]) / 180 * H)
    def whole(ring):   # a coast that crosses the date line runs on instead of jumping back, and is drawn on both edges
        o = [list(ring[0])]
        for a, b in ring[1:]: a += 360 * round((o[-1][0] - a) / 360); o.append([a, b])
        if abs(o[-1][0] - o[0][0]) > 180: o += [[o[-1][0], -90], [o[0][0], -90]]
        return o
    rings = [[(a + k, b) for a, b in whole(q)] for q in LAND for k in (-360, 0, 360)]
    for ring in rings: d.polygon([X(q) for q in ring], fill=255)
    e = m.filter(ImageFilter.GaussianBlur(9)); land, rim = np.asarray(m, np.float32) / 255, np.asarray(e, np.float32) / 255; n = np.concatenate([noise(1024, 4, r, 5)] * 2, 1); lat = np.linspace(90, -90, H)[:, None]
    sea = np.array((116, 146, 142)) * (1 + .10 * n)[..., None] * (1 - .22 * rim)[..., None]; t = np.exp(-((np.abs(lat) - 24) / 9) ** 2) * .6 + n * .5; g = np.array((190, 172, 112)) + np.clip(t, -.4, .8)[..., None] * np.array((26, 0, -30)) - np.exp(-(lat / 14) ** 2)[..., None] * np.array((46, 12, 26)); g = g + (np.array((222, 214, 190)) - g) * np.clip((np.abs(lat) - 64) / 10, 0, 1)[..., None]; a = sea + (g - sea) * land[..., None]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); col = (94, 92, 78)
    for ring in rings: [d.line([X(a), X(b)], fill=(84, 74, 56), width=3) for a, b in zip(ring, ring[1:]) if min(a[1], b[1]) > -89 and abs(abs(a[0]) - 180) + abs(abs(b[0]) - 180) > .3]
    for i in range(24): d.line([(i * W / 24, 0), (i * W / 24, H)], fill=col, width=2)
    for i in range(1, 12): d.line([(0, i * H / 12), (W, i * H / 12)], fill=col if i != 6 else (150, 62, 44), width=2 if i != 6 else 5)
    a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) * np.array((1, .955, .82)); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p); return {'d': p}

def statemap(path, w=1024, h=832):
    """South Carolina and its counties on oiled cloth, as a school wall map shows them; only the name of the state and a dot for Denmark."""
    p = f'{path}/scmap_d.png'; S = 2; W, H = w * S, h * S; r = np.random.default_rng(5); im = Image.new('RGB', (W, H), (214, 203, 172)); d = ImageDraw.Draw(im); k = math.cos(math.radians(33.6)); x0, x1, y0, y1 = -83.5, -78.1, 31.85, 35.5; s = min(W * .92 / ((x1 - x0) * k), H * .92 / (y1 - y0)); X = lambda q: (W / 2 + (q[0] - (x0 + x1) / 2) * k * s, H / 2 - (q[1] - (y0 + y1) / 2) * s)
    coast = [(-81.2, 31.0), (-80.95, 31.95), (-80.9, 32.3), (-80.3, 32.8), (-79.7, 33.2), (-79.3, 33.5), (-78.9, 33.8), (-78.54, 33.86), (-77, 34.3), (-77, 31)]; d.polygon([X(q) for q in coast], fill=(158, 178, 166)); tints = [(222, 186, 120), (190, 196, 138), (226, 168, 138), (206, 178, 156), (232, 208, 140)]; done = {}
    cen = {n: np.mean(P[0], 0) for n, P in COUNTIES}
    for n, P in COUNTIES:   # neighbours in different colours
        near = {done[m] for m in done if np.hypot(*((cen[n] - cen[m]) * (k, 1))) < .62}; c = next((i for i in range(5) if i not in near), len(done) % 5); done[n] = c; [d.polygon([X(q) for q in P_], fill=tints[c]) for P_ in P]
    for n, P in COUNTIES: [d.line([X(q) for q in P_ + P_[:1]], fill=(112, 84, 62), width=4) for P_ in P]
    x, y = X((-81.14, 33.32)); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(122, 30, 22)); d.text((x + 24, y), 'Denmark', (66, 34, 26), font=serif(40), anchor='lm'); d.text((W * .80, H * .095), 'SOUTH', (70, 48, 34), font=serif(80), anchor='mm'); d.text((W * .80, H * .155), 'CAROLINA', (70, 48, 34), font=serif(80), anchor='mm')
    for q, wd in ((26, 9), (44, 3)): d.rectangle((q, q, W - q, H - q), outline=(84, 58, 42), width=wd)
    a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32); n = noise(1024, 4, r, 5)[:h, :w]; crease = sum(np.exp(-((np.arange(w) - w * q) / 2.2) ** 2) for q in (.333, .667)); a = a * (.96 + n * .13)[..., None] * (1 - .10 * crease)[None, :, None] * np.array((1, .955, .85)); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p); return {'d': p}
def calico(path, S=512):
    """Printed dress cotton: small white sprigs in half-drop rows on indigo, with the weave showing."""
    p = f'{path}/calico_d.png'; Q = S * 2; im = Image.new('RGB', (Q, Q), (52, 70, 108)); d = ImageDraw.Draw(im); n = 8; c = Q / n
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            x, y, a = (i + .5) * c, (j + .5 + (i % 2) * .5) * c, (i + 2 * j) % 4 * 1.57
            for k in range(5): b = a + k * math.tau / 5; u, v = x + 13 * math.cos(b), y + 13 * math.sin(b); d.ellipse((u - 9, v - 9, u + 9, v + 9), fill=(214, 208, 192))
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(176, 92, 62)); b = a + .6; d.line([(x + 22 * math.cos(b), y + 22 * math.sin(b)), (x + 46 * math.cos(b + .25), y + 46 * math.sin(b + .25))], fill=(150, 168, 172), width=5)
    a = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32); w = np.indices((S, S)); a = a * (1 + .06 * (((w[0] + w[1]) % 4 < 2) - .5))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p); return {'d': p}
if __name__ == '__main__':
    import sys; os.makedirs(sys.argv[1], exist_ok=True); print(lesson(sys.argv[1]), papers(sys.argv[1]), globe(sys.argv[1]), statemap(sys.argv[1]))
