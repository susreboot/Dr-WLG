"""Draws the patterned surfaces no scan exists for: a Victorian damask wallpaper and a Persian-style rug. Writes colour, normal and roughness."""
import math, os, random, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
def tag(name, *settings): return f'{name}-{zlib.crc32(repr(settings).encode()):08x}'   # a new setting makes a new picture
def leaf(d, x, y, n, w, a, c, bend=0):
    """Pointed leaf from (x, y), n long, w wide, pointing at angle a, curling by bend."""
    L, R = [], []
    for i in range(17):
        t = i / 16; b = a + bend * t; px, py = x + n * t * math.cos(a + bend * t / 2), y + n * t * math.sin(a + bend * t / 2); h = w * math.sin(math.pi * t ** .8) ** .9 / 2; L.append((px - h * math.sin(b), py + h * math.cos(b))); R.append((px + h * math.sin(b), py - h * math.cos(b)))
    d.polygon(L + R[::-1], fill=c)
def scroll(d, x, y, r, a, turns, w, c, s=1):
    p = []
    for i in range(60): t = i / 59; q = r * (1 - .82 * t); b = a + s * turns * math.tau * t; p.append((x + q * math.cos(b), y + q * math.sin(b)))
    for i, (u, v) in enumerate(p): k = w * (1 - .55 * i / 59) / 2; d.ellipse((u - k, v - k, u + k, v + k), fill=c)
    u, v = p[-1]; k = w * .75; d.ellipse((u - k, v - k, u + k, v + k), fill=c)
def fan(d, x, y, n, w, c, up=-math.pi / 2, spread=2.4, k=9):
    for i in range(k): t = i / (k - 1) * 2 - 1; leaf(d, x, y, n * (1 - .42 * abs(t) ** 1.5), w, up + t * spread / 2, c, t * .7)
def damask(W=768, H=1152):
    """One half-drop repeat, mirrored left and right. Returns a grey mask, 0 ground .. 255 pattern."""
    S = 2; im = Image.new('L', (W * S, H * S)); d = ImageDraw.Draw(im); w, h = W * S, H * S; X = w / 2
    def motif(cx, cy):
        k = w / 1536
        def F(f, *a): f(d, *a)
        for s in (-1, 1):
            pts = [(cx + s * w * .5 * math.sin(math.pi * (t / 60)) ** 1.0 * .92, cy - h * .5 + h * t / 60) for t in range(61)]
            for i, (x, y) in enumerate(pts): q = 9 * k + 5 * k * math.sin(i * .4); d.ellipse((x - q, y - q, x + q, y + q), fill=170)
            for i in range(5, 57, 5): x, y = pts[i]; a = math.atan2(pts[i + 1][1] - pts[i - 1][1], pts[i + 1][0] - pts[i - 1][0]); leaf(d, x, y, 120 * k, 44 * k, a + .75, 200, -.5); leaf(d, x, y, 105 * k, 38 * k, a - .75, 200, .5)
            for a, n, y0, b in ((-.25, 330, 60, -.9), (-.72, 380, 0, -.8), (.32, 300, 130, -1.1)): leaf(d, cx, cy + y0 * k, n * k, 92 * k, a if s > 0 else math.pi - a, 235, b * s)
            scroll(d, cx + s * 150 * k, cy + 330 * k, 95 * k, math.pi / 2, 1.35, 30 * k, 225, -s); scroll(d, cx + s * 215 * k, cy - 250 * k, 70 * k, 0 if s < 0 else math.pi, 1.3, 22 * k, 210, s)
        fan(d, cx, cy + 40 * k, 430 * k, 78 * k, 255); fan(d, cx, cy + 30 * k, 230 * k, 46 * k, 60, k=7); fan(d, cx, cy + 20 * k, 130 * k, 34 * k, 255, k=5); fan(d, cx, cy + 180 * k, 240 * k, 60 * k, 225, up=math.pi / 2, spread=1.9, k=5); d.ellipse((cx - 52 * k, cy + 40 * k, cx + 52 * k, cy + 165 * k), fill=255); d.ellipse((cx - 28 * k, cy + 62 * k, cx + 28 * k, cy + 142 * k), fill=70)
    for cx, cy in ((X, h / 2), (0, 0), (w, 0), (0, h), (w, h)): motif(cx, cy)
    return im.resize((W, H), Image.LANCZOS)
def relief(height, k):
    g = np.asarray(height, np.float32); x = (np.roll(g, -1, 1) - np.roll(g, 1, 1)) * -k; y = (np.roll(g, -1, 0) - np.roll(g, 1, 0)) * k; n = np.dstack([x, y, np.ones_like(g)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8))
def noise(h, w, cells, rng, octaves=4):
    a = np.zeros((h, w), np.float32)
    for o in range(octaves): c = cells * 2 ** o; q = rng.random((c, c), np.float32); q = np.pad(q, 2, 'wrap'); im = Image.fromarray(q).resize((w * (c + 4) // c, h * (c + 4) // c), Image.BICUBIC); m = np.asarray(im)[2 * h // c:2 * h // c + h, 2 * w // c:2 * w // c + w]; a += (m - .5) / 2 ** o
    return a
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def wallpaper(out, ground='#41574a', pattern='#62755d', seed=3):
    name = tag('wallpaper', ground, pattern, seed)
    if os.path.exists(f'{out}/{name}_d.png'): return {k: f'{out}/{name}_{k}.png' for k in 'dnr'}
    r = np.random.default_rng(seed); m = np.asarray(damask(), np.float32) / 255; H, W = m.shape; a = rgb(ground), rgb(pattern); age = noise(H, W, 3, r); weave = r.normal(0, 1, (H, W)); lines = np.sin(np.arange(W) * math.tau / 4)[None] * .5
    c = a[0] + (a[1] - a[0]) * m[..., None]; c *= (1 + age * .16 + weave * .018 + lines * .02)[..., None]; Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(f'{out}/{name}_d.png'); relief(m * 1.0 + weave * .03, .55).save(f'{out}/{name}_n.png')
    z = np.dstack([np.full_like(m, 255), (.82 - .28 * m + age * .1) * 255, np.zeros_like(m)]); Image.fromarray(z.clip(0, 255).astype(np.uint8)).save(f'{out}/{name}_r.png'); return {k: f'{out}/{name}_{k}.png' for k in 'dnr'}
def marble(out, name='marble', base='#26282b', vein='#c9c4b8', amount=1.0, seed=9, S=1024):
    name = tag(name, base, vein, amount, seed, S)
    if not os.path.exists(f'{out}/{name}_d.png'):
        r = np.random.default_rng(seed); a, b, c = noise(S, S, 3, r, 6), noise(S, S, 4, r, 6), noise(S, S, 9, r, 5); v = np.exp(-np.abs(a + c * .18) * 46) * (.35 + 1.3 * (b + .2).clip(0, 1)) + .45 * np.exp(-np.abs(b + a * .4) * 80) * (c + .4).clip(0, 1); v = (v * amount).clip(0, 1)[..., None]; g = rgb(base) * (1 + (b * .5 + c * .3))[..., None]; Image.fromarray((g + (rgb(vein) - g) * v).clip(0, 255).astype(np.uint8)).save(f'{out}/{name}_d.png')
        z = np.dstack([np.full((S, S), 255.), 255 * (.9 + c * .25), np.zeros((S, S))]); Image.fromarray(z.clip(0, 255).astype(np.uint8)).save(f'{out}/{name}_r.png')
    return {k: f'{out}/{name}_{k}.png' for k in 'dr'}
def rug(out, name='rug', W=1024, H=1536, seed=5, field='#6a2320', deep='#232a3d', cream='#a8926a', gold='#8c6234', green='#475140'):
    name = tag(name, W, H, seed, field, deep, cream, gold, green)
    if os.path.exists(f'{out}/{name}_d.png'): return {k: f'{out}/{name}_{k}.png' for k in 'dnr'}
    pr = random.Random(seed); q = Image.new('RGB', (W // 2, H // 2), field); d = ImageDraw.Draw(q); w, h = W // 2, H // 2; b = 118
    def rose(x, y, r, a, c, e):
        for i in range(8): leaf(d, x, y, r, r * .55, i * math.tau / 8 + .2, a)
        for i in range(8): leaf(d, x, y, r * .66, r * .34, i * math.tau / 8 + .6, c)
        d.ellipse((x - r * .22, y - r * .22, x + r * .22, y + r * .22), fill=e)
    for i in range(210):   # field: small blooms on curling stems
        x, y = pr.uniform(b, w), pr.uniform(b, h); a = pr.random() * 6.3; scroll(d, x, y, pr.uniform(12, 24), a, .8, 2.6, pr.choice((green, gold, deep)), pr.choice((-1, 1)))
    for i in range(14):
        for j in range(22): x, y = b + 16 + i * 32 + (j % 2) * 16, b + 14 + j * 30; k = (i * 2 + j) % 5; (rose(x, y, 9, cream, gold, deep) if k in (1, 3) else rose(x, y, 13, deep, gold, cream) if k == 0 else rose(x, y, 7, gold, field, cream)); leaf(d, x + 8, y + 6, 15, 6, .8, green); leaf(d, x - 8, y - 6, 15, 6, 3.9, green)
    for r, c in ((300, gold), (292, deep), (228, cream), (221, field), (120, gold), (113, deep), (60, cream)):   # medallion with a scalloped edge
        p = []
        for i in range(91): a = math.pi + i / 90 * math.pi / 2; s = r * (1 + .075 * abs(math.sin(a * 8))); p.append((w + s * .78 * math.cos(a), h + s * 1.18 * math.sin(a)))
        d.polygon(p + [(w, h)], fill=c)
    for r, n, z in ((258, 7, 21), (168, 5, 24), (88, 3, 15)):
        for i in range(n): a = math.pi + (i + .5) / n * math.pi / 2; rose(w + r * .78 * math.cos(a), h + r * 1.18 * math.sin(a), z, cream if r != 258 else gold, field, gold)
    d.polygon([(b, b), (b + 190, b), (b + 150, b + 60), (b + 95, b + 80), (b + 80, b + 130), (b + 40, b + 210), (b, b + 260)], fill=deep); rose(b + 60, b + 70, 34, cream, field, gold); rose(b + 125, b + 30, 17, gold, cream, field); rose(b + 28, b + 160, 19, gold, cream, field)
    def band(k0, k1, c): d.rectangle((k0, k0, w, k1), fill=c); d.rectangle((k0, k0, k1, h), fill=c)
    for k0, k1, c in ((0, 118, field), (0, 14, deep), (14, 18, cream), (18, 36, gold), (36, 40, cream), (40, 94, deep), (94, 98, cream), (98, 114, green), (114, 118, cream)): band(k0, k1, c)
    for i in range(1, 19):
        for P in (lambda t, o: (t, o), lambda t, o: (o, t)):
            t = 20 + i * 44; x, y = P(t, 67); rose(x, y, 20 if i % 2 else 15, field if i % 2 else gold, cream, deep if i % 2 else field); u = P(t + 22, 67); scroll(d, *u, 13, i, 1, 3, green, 1 if i % 2 else -1)
    for i in range(80):
        for P in (lambda t, o: (t, o), lambda t, o: (o, t)): t = 24 + i * 11; x, y = P(t, 27); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=field); x, y = P(t, 106); d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=cream)
    im = Image.new('RGB', (W, H)); im.paste(q, (0, 0)); im.paste(q.transpose(0), (w, 0)); im.paste(q.transpose(1), (0, h)); im.paste(q.transpose(3), (w, h)); r = np.random.default_rng(seed); wob = noise(H, W, 5, r) * 5; yy, xx = np.mgrid[0:H, 0:W]; a = np.asarray(im, np.float32)[(yy + wob).round().astype(int).clip(0, H - 1), (xx + wob.T[:W, :H].T if wob.T.shape == wob.shape else xx + wob).round().astype(int).clip(0, W - 1)]
    a = a.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3)).repeat(2, 0).repeat(2, 1); k = r.normal(0, 1, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1); abr = noise(H, 1, 24, r)[:, :1] if False else np.repeat(r.normal(0, 1, (H // 6 + 1, 1)), 6, 0)[:H]; wear = noise(H, W, 3, r); g = a.mean(2, keepdims=True)
    a = a * (1 + k * .075 + abr * .035 + wear * .22)[..., None]; a = a + (g * 1.15 + 14 - a) * (.10 + .25 * wear.clip(0, 1))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f'{out}/{name}_d.png'); relief(k * .5 + r.normal(0, .3, (H, W)), .35).save(f'{out}/{name}_n.png'); Image.fromarray(np.full((8, 8, 3), (255, 240, 0), np.uint8)).save(f'{out}/{name}_r.png'); return {k: f'{out}/{name}_{k}.png' for k in 'dnr'}
