"""Drawn surfaces for the lounge of 1957: pencil lacquer, card stock, newsprint, record sleeves, key tops. No invented words anywhere."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import ornament
rgb = lambda h: np.array(ornament.rgb(h), np.float32)
def noise(w, h, cells, r, o=4): return ornament.noise(max(w, h), max(w, h), cells, r, o)[:h, :w]
def save(a, p): Image.fromarray(np.asarray(a).clip(0, 255).astype(np.uint8)).save(p); return p

def lacquer(art, W=1024, H=1024):
    """Sixteen pencils side by side, u round the barrel and v along it (v = 0 at the ferrule): twelve yellow, four red. Each with its own handling wear, a foil band, bare wood where the lacquer has chipped."""
    p = f'{art}/pencil_lacquer.png'; r = np.random.default_rng(12); pr = random.Random(12); n = 16; w = W // n; a = np.zeros((H, W, 3), np.float32); wood = rgb('#c79a63')
    for i in range(n):
        c = rgb(pr.choice(['#d79a1c', '#d2911a', '#dca32a', '#cb8a18'])) if i < 12 else rgb(pr.choice(['#a3201a', '#9a1c18', '#ab2a20'])); s = np.tile(c, (H, w, 1)); g = noise(w, H, 6, r); s *= (1 + .10 * g + r.normal(0, .012, (H, w)))[..., None]
        hand = np.exp(-((np.linspace(1, 0, H) - pr.uniform(.72, .9)) / .16) ** 2) * pr.uniform(.05, .16); s *= (1 - hand)[:, None, None]   # darker where fingers held it
        chip = noise(w, H, 40, r, 3) + (np.linspace(1, 0, H)[:, None] < .10) * pr.uniform(0, .25); q = np.clip((chip - (.80 if i % 5 else .62)) * 9, 0, 1)[..., None]; s = s * (1 - q) + wood * q
        im = Image.fromarray(s.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        for _ in range(pr.randint(8, 26)): x, y, l = pr.random() * w, pr.random() * H, pr.uniform(4, 40); t = pr.uniform(-.5, .5) + (1.57 if pr.random() < .5 else 0); d.line((x, y, x + l * math.cos(t), y + l * math.sin(t)), fill=(255, 226, 160, pr.randint(30, 90)) if pr.random() < .6 else (60, 34, 10, pr.randint(30, 90)), width=1)
        for k in range(2): y = H - 60 - k * 16; d.rectangle((0, y, w, y + 5), fill=(222, 184, 104, 215))   # two foil rings, no maker's name
        a[:, i * w:(i + 1) * w] = np.asarray(im, np.float32)
    save(a, p); return {'d': p}
def cedar(art, S=256):
    p = f'{art}/pencil_cedar.png'; r = np.random.default_rng(4); x = np.arange(S)[None] / S; warp = noise(S, S, 3, r) * .05; g = np.sin((x + warp) * math.tau * 9) * .5 + .5; fine = np.repeat(r.normal(0, 1, (1, S)), S, 0); a = rgb('#cfa06a')[None, None] * (1 - .20 * g[..., None] ** 3 + .035 * fine[..., None] + r.normal(0, .02, (S, S))[..., None]); save(a, p); return {'d': p}
def placards(art, marks, fonts, W=1024, H=1024):
    """Ten letterpress cards on heavy cream stock: fibres, a little foxing, corners softened by fingers, a plate mark pressed into the sheet."""
    p = {m: f'{art}/placards_{m}.png' for m in 'dn'}; r = np.random.default_rng(9); pr = random.Random(9); F = lambda s, w: ImageFont.truetype(f'{fonts}/besley-latin-{w}-normal.woff2', s)
    ink = Image.new('RGB', (W, H), (255, 255, 255)); press = Image.new('L', (W, H), 128); d, e = ImageDraw.Draw(ink), ImageDraw.Draw(press); ch = 204; low = Image.new('RGB', (W, H), (255, 255, 255)); fd = ImageDraw.Draw(low, 'RGBA')
    for i in range(1500): x, y, t, l = pr.random() * W, pr.random() * H, pr.random() * 6.3, pr.uniform(4, 16); fd.line((x, y, x + l * math.cos(t), y + l * math.sin(t)), fill=(150, 120, 80, pr.randint(10, 46)), width=1)
    for i, (a, t, y) in enumerate(marks):
        x0, y0 = i % 2 * 512, i // 2 * ch; e.rectangle((x0 + 15, y0 + 13, x0 + 496, y0 + 182), fill=112, outline=92, width=2)
        d.rectangle((x0 + 23, y0 + 21, x0 + 488, y0 + 174), outline='#8d7c5c', width=2); d.line((x0 + 164, y0 + 40, x0 + 164, y0 + 155), fill='#b9a985', width=2)
        d.text((x0 + 94, y0 + 98), str(a), '#8e1d17', font=F(92 if a < 100 else 72, 600), anchor='mm'); s = 40
        while F(s, 600).getlength(t) > 296: s -= 1
        d.text((x0 + 180, y0 + (72 if y else 98)), t, '#231a10', font=F(s, 600), anchor='lm')
        if y: d.text((x0 + 180, y0 + 129), y, '#4b3f30', font=F(42, 400), anchor='lm')
    stock = rgb('#efe6d1')[None, None] * (1 + noise(W, H, 5, r) * .045 + r.normal(0, .011, (H, W)))[..., None]; a = stock * np.asarray(ink, np.float32) / 255 * (np.asarray(low, np.float32) / 255)
    for i in range(10):   # handled edges
        x0, y0 = i % 2 * 512, i // 2 * ch; X, Y = np.meshgrid(np.arange(512), np.arange(ch)); q = np.minimum(np.minimum(X, 511 - X), np.minimum(Y, ch - 1 - Y)); a[y0:y0 + ch, x0:x0 + 512] *= (1 - .16 * np.exp(-q / 6.) * (1 + .5 * noise(512, ch, 8, r)))[..., None]
    save(a, p['d']); ornament.relief(np.asarray(press.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 + r.normal(0, .010, (H, W)), 1.0).save(p['n']); return p
def newsprint(art, W=768, H=1024):
    """A folded paper: columns of grey lines and halftone blocks that read as print from a chair, with no letters in them."""
    p = f'{art}/newsprint.png'; pr = random.Random(21); r = np.random.default_rng(21); im = Image.new('L', (W, H), 255); d = ImageDraw.Draw(im); m, n = 34, 5; cw = (W - 2 * m) / n
    d.line((m, 118, W - m, 118), fill=90, width=2); d.line((m, 124, W - m, 124), fill=150, width=1)
    for c in range(n):
        x0, x1 = m + c * cw + 6, m + (c + 1) * cw - 6; y = 140
        if c: d.line((x0 - 6, 140, x0 - 6, H - 30), fill=190, width=1)
        while y < H - 34:
            if pr.random() < .05:   # a little space, then a thicker line or two where a heading would be
                y += 8
                for _ in range(2): d.rectangle((x0, y, x0 + (x1 - x0) * pr.uniform(.6, 1), y + 6), fill=105); y += 11
                y += 5
            x = x0
            while x < x1 - 4: l = min(pr.uniform(5, 19), x1 - x); d.rectangle((x, y, x + l, y + 2), fill=pr.randint(110, 165)); x += l + 3
            y += 6.2
    for x, y, w, h in ((m + cw + 6, 150, 2 * cw - 12, 170), (m + 3 * cw + 6, 560, 2 * cw - 12, 150)):
        g = (noise(int(w), int(h), 4, r) * .5 + .5) * 150 + 60; im.paste(Image.fromarray(g.clip(0, 255).astype(np.uint8)), (int(x), int(y)))
    a = rgb('#d9ccaa')[None, None] * (.25 + .75 * np.asarray(im.filter(ImageFilter.GaussianBlur(.5)), np.float32) / 255)[..., None] * (1 + noise(W, H, 4, r) * .06)[..., None]; save(a, p); return {'d': p}
def sleeves(art, S=1024):
    """Four plain record sleeves with printed shapes and ring wear; no titles, no names."""
    p = f'{art}/sleeves.png'; im = Image.new('RGB', (S, S)); h = S // 2; pr = random.Random(3); r = np.random.default_rng(3)
    for i, (bg, cs) in enumerate((('#c8552b', ('#f0dcae', '#27424a')), ('#2d5b63', ('#e0a63a', '#efe4cb')), ('#d8c79c', ('#8c2a22', '#2c2a28')), ('#29304a', ('#c9b98f', '#a8432c')))):
        q = Image.new('RGB', (h, h), bg); d = ImageDraw.Draw(q)
        if i == 0: [d.ellipse((60 + k * 26, 60 + k * 26, 450 - k * 26, 450 - k * 26), fill=cs[k % 2]) for k in range(7)]
        if i == 1: [d.rectangle((40 + k * 56, 400 - pr.randint(60, 330), 80 + k * 56, 440), fill=cs[k % 2]) for k in range(8)]
        if i == 2: [d.polygon([(pr.randint(30, 480), pr.randint(30, 480)) for _ in range(3)], outline=cs[k % 2], width=9) for k in range(6)]
        if i == 3: [d.arc((k * 40 - 60, 90 + k * 14, k * 40 + 220, 420 - k * 10), 200, 340, fill=cs[k % 2], width=12) for k in range(9)]
        im.paste(q, (i % 2 * h, i // 2 * h))
    a = np.asarray(im, np.float32).copy(); Y, X = np.mgrid[0:h, 0:h]; q = np.hypot(X - h / 2, Y - h / 2) / h; e = np.minimum(np.minimum(X, h - 1 - X), np.minimum(Y, h - 1 - Y)); wear = .16 * np.exp(-((q - .455) / .008) ** 2) + .35 * np.exp(-e / 5.)
    for i in range(4): x, y = i % 2 * h, i // 2 * h; k = np.clip(wear * (1 + noise(h, h, 9, r)), 0, .8)[..., None]; a[y:y + h, x:x + h] = a[y:y + h, x:x + h] * (1 - k) + rgb('#e6dcc4') * k
    save(a * (.9 + .06 * noise(S, S, 5, r))[..., None], p); return {'d': p}
def keytops(art, S=512):
    """The letters of a typewriter keyboard, 8 x 8 cells, cream on black."""
    p = f'{art}/keytops.png'; im = Image.new('RGB', (S, S), '#15130f'); d = ImageDraw.Draw(im); f = ImageFont.truetype(f'{ornament.__file__.rsplit("/tools/", 1)[0]}/assets/fonts/public-sans-latin-600-normal.woff2', 34) if os.path.exists(f'{ornament.__file__.rsplit("/tools/", 1)[0]}/assets/fonts/public-sans-latin-600-normal.woff2') else ImageFont.load_default(34)
    for i, c in enumerate(KEYS): d.text((i % 8 * 64 + 32, i // 8 * 64 + 32), c, '#e9dfc6', font=f, anchor='mm')
    im.save(p); return {'d': p}
KEYS = 'ZXCVBNM,./ASDFGHJKL;\'QWERTYUIOP-1234567890'
def spines(art, W=1024, H=512):
    """Thirty-two cloth book backs: rubbed ends, gilt or blind bands, never a title."""
    p = f'{art}/spines.png'; pr = random.Random(8); r = np.random.default_rng(8); n = 32; w = W // n; a = np.zeros((H, W, 3), np.float32); pal = '#6b2620 #2f4a3a #2a3956 #7a5a2c #4a3226 #8a7a58 #5b2e3a #39504f #a08a5c #3b3a36 #7c3f22 #1f2f3a'.split()
    for i in range(n):
        c = rgb(pr.choice(pal)); weave = np.where((np.add.outer(np.arange(H), np.arange(w)) % 2) > 0, 1.03, .97); s = c[None, None] * (weave * (1 + .12 * noise(w, H, 5, r)))[..., None]; Y = np.arange(H); e = np.minimum(Y, H - 1 - Y); X = np.arange(w); k = np.clip(.55 * np.exp(-e / 9.)[:, None] + .28 * np.exp(-np.minimum(X, w - 1 - X) / 1.6)[None], 0, .7) * (.7 + .6 * noise(w, H, 12, r)); s = s * (1 - k.clip(0, 1)[..., None]) + (c * .5 + 105) * k.clip(0, 1)[..., None]
        g = rgb(pr.choice(['#c9a24c', '#b8923f', '#1c1814', '#d9ccaa'])); y0 = pr.randint(36, 80)
        for y, t in [(y0, 4), (y0 + 9, 2), (H - y0, 4)] + ([(y0 + 70, 3), (y0 + 130, 3)] if pr.random() < .5 else []): s[y:y + t, 2:-2] = s[y:y + t, 2:-2] * .3 + g * .7
        if pr.random() < .45: s[y0 + 78:y0 + 122, 3:-3] = s[y0 + 78:y0 + 122, 3:-3] * .35 + rgb(pr.choice(['#241a14', '#5a1f1a', '#d8caa6'])) * .65   # a plain label
        a[:, i * w:(i + 1) * w] = s
    save(a, p); return {'d': p}
