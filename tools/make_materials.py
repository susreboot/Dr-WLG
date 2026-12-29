"""Synthesise the building's surfaces: NAME.jpg is colour, NAME_n.jpg packs slope x, slope y and roughness.
Every texture tiles. Usage: python make_materials.py OUT_DIR   (needs numpy, pillow)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; N = 1024; R = np.random.default_rng(1883); Y, X = np.mgrid[0:N, 0:N] / N
fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)

def noise(lo, hi, power=1.0, stretch=(1, 1), seed=None):
    r = np.random.default_rng(seed) if seed is not None else R
    f = np.hypot(fx * stretch[0], fy * stretch[1]); a = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1) ** power, 0)
    n = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * a).real; return n / (n.std() + 1e-9)
def lerp(a, b, t): return np.asarray(a, float) * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]
def sat(x): return np.clip(x, 0, 1)
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def blur(a, r): return np.asarray(Image.fromarray((np.tile(sat(a), (3, 3))[N - 64:2 * N + 64, N - 64:2 * N + 64] * 65535).astype(np.uint16).astype(np.int32), 'I').convert('F').filter(ImageFilter.GaussianBlur(r)))[64:-64, 64:-64] / 65535 if r else a
def save(name, rgb, height, rough, depth=4.0, size=N):
    if name in ('plaster', 'vinyl', 'acoustic', 'concrete', 'damask', 'terrazzo', 'marble'): size = 512
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * depth; gy = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) * depth  # slope toward +u, +v(up)
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(f'{OUT}/{name}.jpg', quality=78)
    n = np.stack([sat(.5 - gx * .5), sat(.5 - gy * .5), sat(rough * np.ones((N, N)))], -1) * 255
    Image.fromarray(n.astype(np.uint8)).resize((size, size), Image.LANCZOS).save(f'{OUT}/{name}_n.jpg', quality=80, subsampling=0); print(name)

def wood(tone, vertical, seed, contrast=1.0):
    """Grain running along one axis, with growth rings, pores and the odd knot."""
    s = (1, 26) if vertical else (26, 1); a = Y if vertical else X; b = X if vertical else Y
    warp = noise(1, 6, 1.2, s, seed) * .02 + noise(2, 9, 1.4, (1, 1), seed + 1) * .004
    ring = np.sin((b + warp) * 2 * np.pi * 26 + noise(1, 5, 1, s, seed + 2) * 2.6); fine = noise(60, 420, .3, s, seed + 3); pore = noise(120, 500, .1, (1, 14) if vertical else (14, 1), seed + 4)
    v = .5 + .16 * ring * contrast + .11 * fine * contrast; d, m, l = map(hexc, tone); t = sat(v)
    rgb = np.where(t[..., None] < .5, lerp(d, m, t * 2), lerp(m, l, t * 2 - 1)); p = sat((pore - 1.5) * .8); return rgb * (1 - .4 * p[..., None]), v * .25 - p * .3
def boards(tone, across, vertical, seed, gap=.004, bow=.0, lengths=True, contrast=1.0, wear=.0):
    """Lay planks. Each gets its own piece of timber, tone, and end joint."""
    rgb, h = wood(tone, vertical, seed, contrast); b = X if vertical else Y; a = Y if vertical else X; i = np.floor(b * across).astype(int); r = np.random.default_rng(seed + 9)
    out = np.zeros_like(rgb); hh = np.zeros((N, N)); edge = np.minimum((b * across) % 1, 1 - (b * across) % 1) / across
    for k in range(across):
        m = i == k; off = int(r.integers(N)); offb = int(r.integers(N)); src = np.roll(np.roll(rgb, off, 0 if vertical else 1), offb, 1 if vertical else 0); sh = np.roll(np.roll(h, off, 0 if vertical else 1), offb, 1 if vertical else 0); cut = r.random(); half = ((a - cut) % 1) < .5
        t1, t2 = r.normal(1, .11, 2); tint = np.where(half, t1, t2 if lengths else t1) ; out[m] = (src * tint[..., None])[m]; j = np.minimum((a - cut) % .5, .5 - (a - cut) % .5) if lengths else np.ones((N, N))
        hh[m] = (sh + bow * -((b * across % 1 - .5) ** 2) * 4)[m]; edge = np.where(m, np.minimum(edge, j * 1.0), edge)
    g = sat(1 - edge / gap); e = sat(1 - edge / (gap * 4)); hh -= g * 1.0 + e * .12; out *= (1 - .78 * g - .10 * e)[..., None]
    if wear: w = sat(noise(2, 14, 1.3, seed=seed + 20) * .5 + .4); out = out * (1 - wear * .3 * w[..., None]) + np.array([150, 140, 125]) * (wear * .3 * w)[..., None]
    return out, hh

oak = ('#4a2c17', '#8a5a30', '#b9854e'); pine = ('#7a5432', '#b98d5c', '#dcbb8a'); walnut = ('#22130b', '#4a2c19', '#70492c'); weather = ('#3b332b', '#6f6355', '#968978')
c, h = boards(oak, 9, True, 11, .0022); save('oakfloor', c, h, .30 + .08 * noise(3, 30, 1), 3)
c, h = boards(pine, 6, True, 23, .0045, wear=1.0); sc = sat(noise(40, 300, .4, (1, 20)) - 1.6); save('pinefloor', c * (1 - .25 * sc[..., None]), h - sc * .3, .62 + .1 * noise(2, 20, 1), 5)
c, h = wood(walnut, True, 31); save('walnut', c, h, .33 + .04 * noise(4, 60, 1), 2, 512)
c, h = wood(oak, True, 37); save('oak', c, h, .42, 2.5, 512)
# painted boards: whitewashed beadboard (country school) and army siding
g = boards(pine, 12, True, 41, .0022, lengths=False)[1]; u = (X * 12) % 1; bead = np.exp(-((u - .13) / .035) ** 2) * .5; grim = sat(noise(1, 9, 1.4) * .22 + .18 + .3 * (sat(noise(30, 260, .5, (1, 16)) - 1.2))); wash = np.array([238, 232, 218])
save('beadboard', wash * (1 - .16 * grim[..., None]) - 60 * sat(-g - .55)[..., None], g * .55 + bead, .62 + .1 * grim, 6)
c, h = boards(pine, 7, False, 43, .003, lengths=True); chip = sat((noise(6, 90, 1.0) - 2.75) * 3); paint = np.array([244, 244, 238]) * (1 - .05 * noise(2, 40, 1)[..., None] * .6); rgb = paint * (1 - chip[..., None]) + c * chip[..., None]; save('siding', rgb * (1 - .55 * sat(-h - .3))[..., None], h * .5 - chip * .12, .55 + .2 * chip, 7)
# hewn logs with chinking
k = 5; v = Y * k + noise(1, 4, 1.6, (1, 1), 51) * .022; p = (v % 1 - .5) * 2; idx = np.floor(v).astype(int) % k; c, hw = wood(weather, False, 53, 1.3); tint = np.random.default_rng(4).normal(1, .1, k)[idx]
log = np.sqrt(sat(1 - (p / .86) ** 2)); chink = sat((np.abs(p) - .80) / .05); crack = sat((noise(8, 90, .8, (18, 1), 55) - 1.7) * 2); warm = np.array([1.22, 1.0, .78])
rgb = c * warm * tint[..., None] * (.55 + .45 * log[..., None]) * (1 - .6 * crack[..., None]); rgb = rgb * (1 - chink[..., None]) + np.array([176, 164, 142]) * (1 + .07 * noise(10, 200, .6)[..., None]) * chink[..., None]; save('logs', rgb, log * 2.4 * (1 - chink) + hw * .5 - crack * .5 + chink * (.5 + .05 * noise(20, 200, .5)), .82, 5)
c, h = boards(weather, 5, True, 57, .004, contrast=1.2); save('roughboards', c * np.array([1.3, 1.05, .8]), h * 1.3, .85, 6)
# running-bond brick
rows, cols = 14, 4.5; cols = 5; rI = np.floor(Y * rows).astype(int); xb = X * cols + (rI % 2) * .5; cI = np.floor(xb).astype(int) % cols; e = np.minimum(np.minimum(xb % 1, 1 - xb % 1) / cols, np.minimum((Y * rows) % 1, 1 - (Y * rows) % 1) / rows) + noise(8, 90, .8) * .0009
face = sat((e - .0045) / .0035); q = np.random.default_rng(6); t = q.random((rows, cols)); z = q.normal(1, .1, (rows, cols)); base = lerp(hexc('#7c3426'), hexc('#b0563b'), t[rI, cI]) * z[rI, cI][..., None]; dark = (q.random((rows, cols)) < .12)[rI, cI]; base = np.where(dark[..., None], base * .62, base) * (1 + .09 * noise(20, 400, .5)[..., None]); pit = sat((noise(60, 400, .3) - 2) * 2)
save('brick', lerp([178, 166, 150], [0, 0, 0], np.zeros((N, N))) * (1 + .06 * noise(40, 400, .3)[..., None]) * (1 - face[..., None]) + base * (1 - .3 * pit[..., None]) * face[..., None], face * 1.6 + .09 * noise(10, 300, .6) * face - pit * .25, .86, 4)
# painted cinder block, 16 x 8 in
rows, cols = 6, 3; rI = np.floor(Y * rows).astype(int); xb = X * cols + (rI % 2) * .5; e = np.minimum(np.minimum(xb % 1, 1 - xb % 1) / cols, np.minimum((Y * rows) % 1, 1 - (Y * rows) % 1) / rows); face = sat((e - .003) / .005); pore = sat((noise(50, 330, .35) - 1.35) * 1.4)
save('block', np.array([243, 238, 224]) * (1 - .05 * pore - .07 * (1 - face) + .012 * noise(2, 12, 1))[..., None], face * .9 - pore * .5 * face + .05 * noise(20, 200, .5), .48 + .2 * pore, 4)
# plaster, concrete, terrazzo
f = noise(3, 60, 1.25); save('plaster', np.array([240, 238, 233]) * (1 + .012 * noise(1, 10, 1.2) + .01 * noise(60, 400, .3))[..., None], f * .06 + noise(80, 450, .5) * .02, .8, 4)
f = noise(1, 30, 1.2); cr = np.abs(noise(2, 40, 1.6, seed=71)); cr = sat(1 - cr / .012) * sat(noise(1, 4, 1, seed=72) - .3); save('concrete', np.array([150, 147, 140]) * (1 + .07 * f + .05 * noise(60, 450, .2))[..., None] * (1 - .5 * cr[..., None]), f * .06 + noise(60, 400, .4) * .03 - cr * .5, .46 + .07 * f, 4)
base = np.full((N, N, 3), 206.) * np.array([1, .975, .93]); im = Image.fromarray(base.astype(np.uint8)); d = ImageDraw.Draw(im); q = np.random.default_rng(8)
for _ in range(5200):
    x, y, s = q.random() * N, q.random() * N, q.gamma(2.2, 1.7) + 1.4; col = tuple(int(i) for i in hexc(q.choice(['#8d5a45', '#6d6f6c', '#f4efe3', '#b99a68', '#3f4442', '#a9a499', '#d8c7a6'])) + q.normal(0, 7, 3)); a = np.sort(q.random(6)) * 6.283; pts = [(np.cos(t) * s * q.uniform(.7, 1.2), np.sin(t) * s * q.uniform(.7, 1.2)) for t in a]
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            if -20 < x + ox < N + 20 and -20 < y + oy < N + 20: d.polygon([(x + ox + a, y + oy + b) for a, b in pts], fill=col)
rgb = np.asarray(im, float); e = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); strip = e < .0022; rgb = np.where(strip[..., None], np.array([150, 120, 66.]), rgb); save('terrazzo', rgb, noise(60, 400, .3) * .004, .17 + .1 * strip, 3)
# marble chequer and vinyl tile
def marble(seed, base, vein, amt): w = noise(1, 24, 1.5, seed=seed); m = sat(1 - np.abs(np.sin((X + Y) * 2 * np.pi * 1 + w * 1.5)) * 5) * amt + sat(noise(2, 60, 1.3, seed=seed + 1)) * .12; return lerp(hexc(base), hexc(vein), sat(m))
chk = ((np.floor(X * 4) + np.floor(Y * 4)) % 2) == 0; rgb = np.where(chk[..., None], marble(81, '#e4dfd5', '#8f8a84', .5), marble(85, '#23211f', '#8d8680', .45)); e = np.minimum(np.minimum((X * 4) % 1, 1 - (X * 4) % 1), np.minimum((Y * 4) % 1, 1 - (Y * 4) % 1)) / 4; j = sat(1 - e / .0013); save('marble', rgb * (1 - .5 * j[..., None]), -j * .5 + noise(30, 200, .5) * .003, .14 + .05 * noise(2, 20, 1), 3)
q = np.random.default_rng(12); tI = q.normal(1, .012, (4, 4))[(Y * 4).astype(int), (X * 4).astype(int)]; fl = sat(noise(18, 160, .6) - 1.1); j = sat(1 - e / .0009); save('vinyl', np.array([222, 217, 205]) * tI[..., None] * (1 - .12 * fl[..., None]) * (1 - .3 * j[..., None]), -j * .3 + noise(8, 60, 1) * .008, .22 + .05 * noise(2, 20, 1), 3)
e2 = np.minimum(np.minimum((X * 2) % 1, 1 - (X * 2) % 1), np.minimum((Y * 2) % 1, 1 - (Y * 2) % 1)) / 2; grid = sat((.011 - e2) / .002); hole = sat((noise(110, 420, .1) - 1.5) * 2) * (1 - grid); save('acoustic', np.array([238, 237, 231]) * (1 - .38 * hole[..., None]) * (1 + .03 * grid[..., None]) * (1 - .3 * (sat(1 - np.abs(e2 - .012) / .0015))[..., None]), grid * .8 - hole * .6, .9, 3)
# fieldstone: Voronoi cells
q = np.random.default_rng(15); P = q.random((46, 2)); P2 = np.concatenate([P + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]); wx, wy = X + noise(3, 30, 1.2, seed=16) * .007, Y * 1.0 + noise(3, 30, 1.2, seed=17) * .007; best = np.full((N, N), 9.); sec = best.copy(); who = np.zeros((N, N), int)
for i, (a, b) in enumerate(P2): dd = np.hypot(wx - a, (wy - b) * 1.35); m = dd < best; sec = np.where(m, best, np.minimum(sec, dd)); who = np.where(m, i % 46, who); best = np.where(m, dd, best)
e = sec - best; face = sat((e - .005) / .02); pal = np.array([hexc(c) for c in ('#7d7469', '#94897a', '#6b6860', '#a08f78', '#5f5a53')]); rgb = pal[q.integers(0, 5, 46)[who]] * (1 + .13 * noise(6, 200, .8)[..., None]); save('fieldstone', rgb * face[..., None] * (.75 + .25 * face[..., None]) + np.array([112, 103, 92]) * (1 - face[..., None]), np.sqrt(face) * 2.6 + .16 * noise(4, 200, .9), .9, 4)
# damask wallpaper: one mirrored flower repeat, printed slightly glossier than its ground
S = 512; im = Image.new('L', (S * 3, S * 3), 0); d = ImageDraw.Draw(im)
def leaf(cx, cy, ang, l, w):
    t = np.linspace(0, np.pi, 26); xs = np.concatenate([np.cos(t) * l / 2 + l / 2, np.cos(t[::-1]) * l / 2 + l / 2]); ys = np.concatenate([np.sin(t) ** 1.5 * w, -np.sin(t[::-1]) ** 1.5 * w]); c, s = np.cos(ang), np.sin(ang)
    for sx in (1, -1):
        for ox in (0, S, 2 * S):
            for oy in (0, S, 2 * S):
                for hx, hy in ((0, 0), (S / 2, S / 2)): d.polygon([(ox + hx + S / 2 + sx * (cx + a * c - b * s), oy + hy + S / 2 + cy + a * s + b * c) for a, b in zip(xs, ys)], fill=255)
for a, l, w in ((-1.57, 118, 24), (-1.05, 92, 17), (-.55, 82, 15), (0, 70, 13), (.55, 70, 12)): leaf(0, -26, a, l, w)
for a, l, w in ((1.2, 95, 12), (.75, 104, 11), (1.57, 118, 8)): leaf(0, 6, a, l, w)
for x, y, a, l, w in ((62, 74, -.7, 52, 11), (62, 74, .5, 44, 9), (24, 100, .9, 50, 9), (70, -92, -1.1, 40, 9)): leaf(x, y, a, l, w)
m = np.asarray(im.crop((S, S, 2 * S, 2 * S)).filter(ImageFilter.GaussianBlur(1.1)), float) / 255; m = np.tile(m, (2, 2)); weave = np.sin(X * 2 * np.pi * 256) * .5 + np.sin(Y * 2 * np.pi * 256) * .5
save('damask', np.array([205, 205, 205]) * (1 + .20 * m + .012 * weave + .02 * noise(1, 12, 1.2))[..., None], m * .25 + weave * .01, .72 - .3 * m, 3)
