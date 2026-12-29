"""Surfaces, fittings and the view outdoors shared by the two rooms on the West Columbia campus (campus.py, today.py)."""
import math, os, json, random, shutil
import numpy as np
import bpy, bmesh
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from mathutils import Vector as V, Matrix
import kit
from kit import *
FONTS = {'besley': 'besley-latin-600-normal', 'besley4': 'besley-latin-400-normal', 'sans': 'public-sans-latin-400-normal', 'sans6': 'public-sans-latin-600-normal', 'hand': 'playwrite-us-trad-latin-400-normal'}
def font(k, px): return ImageFont.truetype(f'{ROOT}/assets/fonts/{FONTS[k]}.woff2', int(round(px)))
ART = f'{CACHE}/art_school'; os.makedirs(ART, exist_ok=True)

# ---------- drawn surfaces (all tile without a seam) ----------
def noise(n, beta=1.6, seed=1, lo=1, hi=1e9, m=None):
    """Tiling cloud noise, mean 0, deviation 1. beta: how much softer the large shapes are than the small ones."""
    m = m or n; g = np.random.default_rng(seed); fx, fy = np.fft.fftfreq(n) * n, np.fft.fftfreq(m) * m; f = np.hypot(fx[None], fy[:, None]); a = np.where((f >= lo) & (f <= hi), np.maximum(f, 1) ** -beta, 0); z = np.fft.ifft2(np.fft.fft2(g.standard_normal((m, n))) * a).real; return (z - z.mean()) / z.std()
def normal(h, px, k=1.0):
    """OpenGL normal map from a height field in metres; px is the size of a pixel in metres."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px) * k; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * px) * k; l = np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx / l, -gy / l, 1 / l], 2) * .5 + .5
def save(name, a):
    p = f'{ART}/{name}.png'; Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p); return p
def lin(c): return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c)
def hexc(h, k=1.0): h = h.lstrip('#'); return tuple(min(.95, x * k) for x in lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
def pack(r, m=None, o=None): z = np.ones_like(r); return np.stack([o if o is not None else z, r, m if m is not None else z * 0], 2)
def once(name, make, parts='dnr'):
    f = {k: f'{ART}/{name}_{k}.png' for k in parts}
    if not all(os.path.exists(p) for p in f.values()): [save(f'{name}_{k}', a) for k, a in zip(parts, make())]
    return f
def cmu(S=1024):
    """Painted concrete block, 40 x 20 cm in running bond, several coats deep: soft joints, filled pores, a few drips."""
    def make():
        W = 1.624; px = W / S; y, x = np.mgrid[0:S, 0:S] * px; row = np.floor(y / .203).astype(int); xs = (x + (row % 2) * .203) % W; col = np.floor(xs / .406).astype(int); dx = np.minimum(xs % .406, .406 - xs % .406); dy = np.minimum(y % .203, .203 - y % .203); d = np.minimum(dx, dy) + noise(S, .8, 3, 20) * .0006
        j = np.clip((d - .0035) / .0045, 0, 1); j = j * j * (3 - 2 * j); g = np.random.default_rng(4).random((8, 4)); tone = g[row % 8, col % 4]; pore = np.clip(noise(S, .35, 8, 60) - 1.75, 0, 1.2); big = noise(S, 1.2, 9, 3, 40)
        h = j * .0036 + (tone - .5) * .0009 * j + noise(S, .45, 5, 30) * .00013 * j - pore * .0009 * j + noise(S, 1.1, 6, 8, 120) * .00016
        d_ = .93 + .025 * (tone - .5) + .012 * big - .10 * (1 - j) - .05 * pore + .008 * noise(S, .6, 7); col3 = np.stack([d_, d_, d_ * (.985 + .015 * j)], 2); r = .46 + .10 * (1 - j) + .05 * noise(S, 1.3, 11, 2, 60) + .10 * np.clip(pore, 0, 1)
        return col3, normal(h, px), pack(np.clip(r, .2, .95), o=.62 + .38 * j)
    return once('cmu2', make)
def vct(S=2048, name='vct', spread=.05, accents=(), seed=2):
    """Twelve-inch vinyl-asbestos tiles, 8 x 8, streaks turned every other tile. accents: {(col, row): colour}."""
    def make():
        n = 8; T = S // n; px = 2.438 / S; g = np.random.default_rng(seed); out = np.zeros((S, S, 3)); hh = np.zeros((S, S)); rr = np.zeros((S, S)); base = np.array([.76, .735, .665]); acc = dict(accents)
        a = noise(S, 1.15, seed + 1, 10); streak = np.zeros((S, S))
        for k, w in ((1, 1), (2, .7)): q = noise(S, .55, seed + 10 + k, 14, 400); q = np.array(Image.fromarray(q.astype(np.float32)).resize((S, S // 9 + 1), Image.BILINEAR).resize((S, S), Image.BICUBIC)).T if k == 1 else q; streak += w * q
        streak = (streak - streak.mean()) / streak.std()
        for i in range(n):
            for k in range(n):
                oy, ox = g.integers(0, S, 2); p = np.roll(streak, (oy, ox), (0, 1))[:T, :T]; c = np.roll(a, (ox, oy), (0, 1))[:T, :T]
                if (i + k) % 2: p = p.T
                b = np.array(acc.get((k, i), base)); t = b * (1 + (g.random() - .5) * spread); v = np.clip(p - .9, 0, 2) * .10 - np.clip(-p - .85, 0, 2) * .13 + c * .012; out[i * T:(i + 1) * T, k * T:(k + 1) * T] = t[None, None] + v[..., None] * np.array([1, .97, .9]) * (.6 + b.mean() * .5); hh[i * T:(i + 1) * T, k * T:(k + 1) * T] = g.random() * .00012; rr[i * T:(i + 1) * T, k * T:(k + 1) * T] = g.random() * .04
        y, x = np.mgrid[0:S, 0:S]; d = np.minimum(np.minimum(x % T, T - x % T), np.minimum(y % T, T - y % T)); e = np.clip(d / 1.6, 0, 1); out *= (.62 + .38 * e)[..., None]; w = noise(S, 1.5, 21, 1, 30); scuff = np.zeros((S, S)); im = Image.new('L', (S, S)); dr = ImageDraw.Draw(im); rg = random.Random(5)
        for _ in range(46): x0, y0, an, ln = rg.random() * S, rg.random() * S, rg.random() * 6.3, rg.uniform(20, 120); dr.line([(x0, y0), (x0 + ln * math.cos(an), y0 + ln * math.sin(an))], fill=rg.randint(40, 130), width=rg.choice((2, 3, 5)))
        scuff = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4))) / 255; out = out * (1 - .30 * scuff[..., None]) * (1 + .018 * w[..., None]); hh += -(1 - e) * .0005 + noise(S, 1.6, 30, 3, 60) * .00006; r = .20 + rr + .045 * w + .22 * scuff + .25 * (1 - e) + .02 * noise(S, .5, 33)
        return out, normal(hh, px), pack(np.clip(r, .09, .9))
    return once(name, make)
def half(a): return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
def acoustic(S=2048):
    """Lay-in ceiling: 2 x 4 ft mineral tiles with pinholes and fissures in a white T-bar grid. One picture is 2.44 m: eight tiles, no two of one tone."""
    def make():
        px = 2.4384 / S; g = random.Random(3); K = 2; im = Image.new('L', (S * K, S * K), 255); d = ImageDraw.Draw(im); s = K / px
        for _ in range(21000): x, y, r = g.random() * S * K, g.random() * S * K, g.choice((.0008, .0011, .0015)) * s; d.ellipse((x - r, y - r, x + r, y + r), fill=g.randint(0, 80))
        for _ in range(3600):
            x, y, a = g.random() * S * K, g.random() * S * K, g.gauss(0, .5) + (math.pi / 2); p = [(x, y)]
            for _ in range(g.randint(3, 7)): a += g.gauss(0, .55); q = g.uniform(.002, .007) * s; p.append((p[-1][0] + q * math.cos(a), p[-1][1] + q * math.sin(a)))
            d.line(p, fill=g.randint(0, 70), width=g.randint(2, 5), joint='curve')
        hole = 1 - np.asarray(im.resize((S, S), Image.BOX)) / 255; y, x = np.mgrid[0:S, 0:S] * px; dx = np.minimum(x % .6096, .6096 - x % .6096); dy = np.minimum(y % 1.2192, 1.2192 - y % 1.2192); dd = np.minimum(dx, dy); bar = dd < .012; edge = np.exp(-((dd - .0135) / .0018) ** 2)
        n = np.random.default_rng(11); tone = 1 - n.random((2, 4)) * .085; warm = n.random((2, 4)) * .035; ty, tx = (y // 1.2192).astype(int) % 2, (x // .6096).astype(int) % 4; tn, wm = tone[ty, tx], warm[ty, tx]
        c = np.where(bar, .90, (.815 + .012 * noise(S, 1.0, 4, 4)) * tn) * (1 - .62 * hole * ~bar) * (1 - .60 * edge); h = np.where(bar, .0016, 0) - hole * .0022 * ~bar - edge * .001 + noise(S, .4, 5, 60) * .00015 * ~bar; w = np.where(bar, 0, wm); return np.stack([c, c * (.992 - w * .5), c * (.965 - w * 1.6)], 2), half(normal(h, px)), half(pack(np.where(bar, .45, .95)))
    return once('acoustic3', make)
def stained(S=512):
    """One ceiling tile that has met a leak: brown tide lines, faded inwards."""
    def make():
        a = np.asarray(Image.open(acoustic()['d']).convert('RGB').crop((0, 0, 512, 1024)).resize((S, 2 * S))) / 255; y, x = np.mgrid[0:2 * S, 0:S] / S; n = noise(S, 1.5, 5, 1, 40, 2 * S) * .05; o = np.zeros((2 * S, S))
        for cx, cy, r, k in ((.30, 1.45, .30, 1), (.42, 1.38, .19, .8)): d = np.hypot(x - cx, (y - cy) * .9) + n; o += k * (np.exp(-((d - r) / .012) ** 2) * .8 + np.where(d < r, .22 + .35 * np.exp(-(r - d) / .06), 0))
        o = np.clip(o, 0, 1)[..., None]; return (a * (1 - o * np.array([.12, .20, .32])),)
    return once('stained', make, 'd')
def flock(S=512):
    """The dyed fibre lawn of an architect's model."""
    def make():
        a, b, c = noise(S, .35, 2, 12), noise(S, 1.5, 3, 1, 12), noise(S, .1, 6, 90); t = np.stack([.40 + .035 * a + .03 * b, .475 + .04 * a + .02 * b, .27 + .02 * a + .015 * b], 2) + .025 * c[..., None]; return t, normal(a * .00035 + c * .0002, .30 / S), pack(np.full((S, S), .97))
    return once('flock', make)
def cork(S=1024):
    def make():
        a = noise(S, .8, 5, 12, 200); b = noise(S, .2, 6, 60); sp = np.clip(noise(S, .5, 7, 25, 160) - 1.3, 0, 1); t = np.stack([.70 + .045 * a + .03 * b - .28 * sp, .535 + .045 * a + .03 * b - .27 * sp, .36 + .035 * a + .025 * b - .2 * sp], 2); return t, normal(a * .0002 - sp * .0005, 1.0 / S), pack(np.full((S, S), .93))
    return once('cork', make)
def slate(S=1024, tone=(.115, .20, .165)):
    """Porcelain-steel chalkboard with the grey veil that an eraser leaves."""
    def make():
        im = Image.new('L', (S * 2, S), 0); d = ImageDraw.Draw(im); g = random.Random(8)
        for _ in range(70):
            x, y, a, l = g.random() * S * 2, g.random() * S, g.gauss(0, .35), g.uniform(120, 420); d.line([(x, y), (x + l * .5 * math.cos(a), y + l * .5 * math.sin(a) + g.uniform(-20, 20)), (x + l * math.cos(a), y + l * math.sin(a))], fill=g.randint(14, 48), width=g.randint(30, 60), joint='curve')
        v = np.asarray(im.filter(ImageFilter.GaussianBlur(11))) / 255; n1 = noise(S * 2, 1.4, 4, 2, 40, S); n2 = noise(S * 2, .7, 9, 40, 1e9, S); q = np.clip(v * (1 + .25 * n2) + .035 + .02 * n1, 0, 1); t = np.array(tone)[None, None] * (1 + .03 * n1[..., None]) + q[..., None] * np.array([.42, .43, .41]); return t, pack(.62 + .1 * q + .03 * n1)
    return once('slate' + ''.join(f'{int(c * 100)}' for c in tone), make, 'dr')

# ---------- flat things with print on them ----------
class Sheet:
    """One picture that holds many printed things (labels, notices, cards). add() draws one and remembers where it is."""
    def __init__(s, name, w=2048, h=2048, bg=(255, 255, 255)): s.name, s.im = name, Image.new('RGB', (w, h), bg); s.at = {}; s.x = s.y = s.row = 4
    def add(s, key, w, h, draw=None, im=None):
        if s.x + w + 4 > s.im.width: s.x = 4; s.y += s.row + 8; s.row = 0
        assert s.y + h <= s.im.height, f'{key} does not fit on {s.name}'
        if im is None: im = Image.new('RGB', (w, h), (250, 249, 244)); draw(ImageDraw.Draw(im), w, h, im)
        b = im.resize((w + 8, h + 8)).crop((0, 0, w + 8, h + 8)); s.im.paste(b, (s.x - 4, s.y - 4)); s.im.paste(im, (s.x, s.y)); s.at[key] = (s.x, s.y, w, h); s.x += w + 8; s.row = max(s.row, h)
    def material(s, rough=.8, res=2048, **k): p = f'{ART}/{s.name}.png'; s.im.save(p); s.mat = mat(s.name, files={'d': p}, size=1, rough=rough, res=res, **k); return s.mat
    def uv(s, key, u, v): x, y, w, h = s.at[key]; return ((x + u * w) / s.im.width, 1 - (y + (1 - v) * h) / s.im.height)
def printed(sheet, key, c, n, w, h, turn=0, bow=0, lift=0, seg=1, coll='vx', up=None, material=None):
    """A printed sheet at c facing n. bow: metres that its middle stands off; lift: metres that the lower corners curl up."""
    n = V(n).normalized(); u0 = V(up) if up else (V((0, 0, 1)) if abs(n.z) < .9 else V((0, 1, 0))); r = u0.cross(n).normalized(); t = n.cross(r); R0, T0 = r * math.cos(turn) + t * math.sin(turn), t * math.cos(turn) - r * math.sin(turn); c = V(c); v, f, uv = [], [], []; N = max(1, seg)
    for j in range(N + 1):
        for i in range(N + 1): a, b = i / N, j / N; z = bow * (1 - (2 * a - 1) ** 2) * (1 - b * .3) + lift * max(0, .45 - b) ** 2 / .2 * (.35 + .65 * abs(2 * a - 1) ** 2); v.append(c + R0 * (a - .5) * w + T0 * (b - .5) * h + n * z)
    for j in range(N):
        for i in range(N): q = (j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i); f.append(q); uv += [sheet.uv(key, (k % (N + 1)) / N, (k // (N + 1)) / N) for k in q]
    return obj('printed', v, f, material or sheet.mat, N > 1, uv, coll)
def wrap(d, text, f, w):
    out, line = [], ''
    for k in text.split():
        if d.textlength((line + ' ' + k).strip(), font=f) > w and line: out.append(line); line = k
        else: line = (line + ' ' + k).strip()
    return out + [line]

# ---------- building parts ----------
def plate(z, material, holes=(), up=False, size=None):
    """Ceiling or floor with rectangular openings (x0, y0, x1, y1)."""
    w, l = room['half'], room['len'] / 2; xs = sorted({-w, w, *[h[i] for h in holes for i in (0, 2)]}); ys = sorted({-l, l, *[h[i] for h in holes for i in (1, 3)]}); v, f = [], []
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m, n = (a + b) / 2, (c + d) / 2
            if any(h[0] < m < h[2] and h[1] < n < h[3] for h in holes): continue
            i = len(v); v += [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]; f.append((i, i + 1, i + 2, i + 3) if up else (i + 3, i + 2, i + 1, i))
    return boxuv(obj('plate', v, f, material), 1, (0, 0))
def troffer(x, y, z, enamel, tubes, watts, color, w=.6096, l=1.2192, dead=None, along='y'):
    """Recessed fluorescent fitting with a white reflector, bare tubes and a wire louvre. Returns its opening for plate()."""
    hx, hy = (w / 2, l / 2) if along == 'y' else (l / 2, w / 2); D = .10; o = [];  s = .06
    top = [(x - hx + s, y - hy + .02, z + D), (x + hx - s, y - hy + .02, z + D), (x + hx - s, y + hy - .02, z + D), (x - hx + s, y + hy - .02, z + D)]; low = [(x - hx, y - hy, z), (x + hx, y - hy, z), (x + hx, y + hy, z), (x - hx, y + hy, z)]
    boxuv(obj('reflector', top + low, [(3, 2, 1, 0), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], enamel, coll='vx'))
    for a, b in (((x - hx, y - hy), (x + hx, y - hy + .014)), ((x - hx, y + hy - .014), (x + hx, y + hy)), ((x - hx, y - hy), (x - hx + .014, y + hy)), ((x + hx - .014, y - hy), (x + hx, y + hy))): box((*a, z - .006), (*b, z + .004), enamel, .002)
    n = 3
    for i in range(n):
        px = x - hx + (i + .5) * w / n; t = tubes[(i + (0 if dead is None else dead)) % len(tubes)]; q = tube([(px, y - hy + .06, z + .055), (px, y, z + .055), (px, y + hy - .06, z + .055)], .019, t, 12); [box((px - .022, min(y + s_ * (hy - .02), y + s_ * (hy - .065)), z + .03), (px + .022, max(y + s_ * (hy - .02), y + s_ * (hy - .065)), z + .095), enamel, .004) for s_ in (-1, 1)]; q.visible_diffuse = False
    for i in range(1, 6): box((x - hx + .012, y - hy + i * l / 6 - .004, z - .001), (x + hx - .012, y - hy + i * l / 6 + .004, z + .024), enamel, 0)
    for i in range(1, 3): box((x - hx + i * w / 3 - .004, y - hy + .012, z - .001), (x - hx + i * w / 3 + .004, y + hy - .012, z + .024), enamel, 0)
    panel_light((x, y, z - .012), w * .9, l * .92, watts, color); return (x - hx, y - hy, x + hx, y + hy)
def glazing(side, u, w, z0, z1, frame, glass, cols=3, bars=(), deep=.14, sill=None, fat=.05, door=False):
    """Fixed aluminium-framed window: square sections, neoprene line, cols lights wide with transoms at the heights in bars."""
    H, L = room['half'], room['len'] / 2; n = V(INTO[side]); base = {'L': V((-H, u, 0)), 'R': V((H, u, 0)), 'B': V((u, L, 0)), 'F': V((u, -L, 0))}[side]; t = V((0, 1, 0)) if side in 'LR' else V((1, 0, 0)); h = w / 2; k = fat / 2
    def bar(a0, a1, c0, c1, d0, d1, m=frame, b=.002, along=None):
        p, q = base + t * a0 + n * -d1 + V((0, 0, c0)), base + t * a1 + n * -d0 + V((0, 0, c1)); return box([min(p[i], q[i]) for i in range(3)], [max(p[i], q[i]) for i in range(3)], m, b, along)
    d0, d1 = .045, .125
    bar(-h, -h + fat, z0, z1, d0, d1); bar(h - fat, h, z0, z1, d0, d1); bar(-h + fat, h - fat, z1 - fat, z1, d0, d1); bar(-h + fat, h - fat, z0, z0 + fat, d0, d1)
    for i in range(1, cols): x = -h + k + (w - fat) * i / cols; bar(x - k, x + k, z0 + fat, z1 - fat, d0, d1)
    for z in bars:
        for i in range(cols): x0, x1 = -h + k + (w - fat) * i / cols + k, -h + k + (w - fat) * (i + 1) / cols - k; bar(x0, x1, z - k, z + k, d0 + .001, d1)
    q = [base + t * a + n * -.09 + V((0, 0, c)) for a, c in ((-h + .02, z0 + .02), (h - .02, z0 + .02), (h - .02, z1 - .02), (-h + .02, z1 - .02))]; g = obj('pane', q, [(0, 1, 2, 3)], glass, coll='glass'); g.data.flip_normals() if g.data.polygons[0].normal.dot(n) < 0 else None; boxuv(g)
    c = base + V((0, 0, (z0 + z1) / 2)); room['windows'].append({'p': three(c), 'n': three(n), 'w': w, 'h': z1 - z0, 'cols': cols, 'rows': len(bars) + 1})
    a = bpy.data.lights.new('portal', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = w, z1 - z0; a.cycles.is_portal = True; q = bpy.data.objects.new('portal', a); q.location = c - n * (deep + .02); q.rotation_euler = (-n).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(q)
    return (u - h, u + h, z0, z1), bar
def steel_frame(side, paint, floor):
    """Pressed-steel door frame: flat 5 cm faces with a stop, as in every school since 1950."""
    w, h, l = DOOR_W / 2, DOOR_H, room['len'] / 2; s = 1 if side == 'B' else -1; f = .05; ys = lambda a, b: sorted((s * (l + a), s * (l + b)))
    y0, y1 = ys(-.014, WALL)
    for x in (-1, 1): box((min(x * w, x * (w + f)), y0, 0), (max(x * w, x * (w + f)), y1, h + f), paint, .002, 2)
    box((-w, y0, h), (w, y1, h + f), paint, .002, 0); y0, y1 = ys(.05, .09)
    for x in (-1, 1): box((min(x * w, x * (w - .016)), y0, 0), (max(x * w, x * (w - .016)), y1, h), paint, .001, 2)
    box((-w, y0, h - .016), (w, y1, h), paint, .001, 0); y0, y1 = ys(0, WALL); box((-w, y0, -.02), (w, y1, .003), floor, 0, 0)
def cove(material, h=.10, gaps=(), z=0): return trim([(0, 0), (.022, 0), (.012, .003), (.006, .010), (.0045, .022), (.0045, h - .003), (.003, h), (0, h)], material, z, gaps=gaps)
def clock(p, n, rim, face_sheet, key, r=.155, hour=10, minute=9, hand=None):
    """Round school clock with a domed rim."""
    n = V(n); q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M = Matrix.Translation(p) @ q; o = lathe([(r + .004, 0), (r + .012, .006), (r + .012, .034), (r + .004, .044), (r - .008, .046), (r - .012, .038)], rim, (0, 0, 0), 48); o.matrix_basis = M
    v, f, uv = [(0, 0, .030)], [], []; N = 48
    for i in range(N): a = i / N * math.tau; v.append(((r - .01) * math.cos(a), (r - .01) * math.sin(a), .030))
    for i in range(N): a, b = i + 1, (i + 1) % N + 1; f.append((0, a, b)); uv += [face_sheet.uv(key, .5 + v[k][0] / (2 * (r - .01)), .5 + v[k][1] / (2 * (r - .01))) for k in (0, a, b)]
    d = obj('dial', v, f, face_sheet.mat, False, uv, 'vx'); d.matrix_basis = M
    for ang, l, w, z in ((math.tau * ((hour % 12) + minute / 60) / 12, r * .52, .0065, .034), (math.tau * minute / 60, r * .78, .0045, .037), (math.tau * .62, r * .82, .0014, .040)): b = box((-w, -r * .14, z), (w, l, z + .0015), hand or rim, .0004); b.matrix_basis = M @ Matrix.Rotation(-ang, 4, 'Z')
    c = lathe([(.011, .030), (.011, .042), (0, .043)], hand or rim, (0, 0, 0), 16); c.matrix_basis = M
def dial(d, w, h, im):
    d.rectangle((0, 0, w, h), fill=(246, 244, 235)); c = w / 2; f = font('sans6', w * .115)
    for i in range(60):
        a = i / 60 * math.tau; r0 = .465; r1 = .425 if i % 5 == 0 else .445; d.line([(c + r0 * w * math.sin(a), c - r0 * w * math.cos(a)), (c + r1 * w * math.sin(a), c - r1 * w * math.cos(a))], fill=(18, 18, 18), width=max(1, int(w * (.012 if i % 5 == 0 else .005))))
    for i in range(1, 13): a = i / 12 * math.tau; d.text((c + .345 * w * math.sin(a), c - .345 * w * math.cos(a)), str(i), font=f, fill=(18, 18, 18), anchor='mm')

# ---------- outdoors: lawn, loblolly pines and a school building, rendered once to a sky that kit.sky() can load ----------
def _pine(seed, bark, needles, twig):
    """One loblolly pine: bare trunk, high open crown of needle tufts. Returns its two meshes, to be reused."""
    g = random.Random(seed); H = g.uniform(17, 24); n = 26; k = 14; lean = (g.gauss(0, .5), g.gauss(0, .5)); mid = lambda z: (lean[0] * (z / H) ** 2 + .12 * math.sin(z * .5 + seed), lean[1] * (z / H) ** 2 + .12 * math.cos(z * .43 + seed)); v, f, uv = [], [], []; r0 = g.uniform(.17, .25)
    for i in range(n + 1):
        z = H * i / n; r = r0 * (1 - .86 * (z / H) ** 1.2) + .12 * math.exp(-z / .35); cx, cy = mid(z)
        for j in range(k): a = j / k * math.tau; q = r * (1 + .05 * math.sin(a * 5 + z)); v.append((cx + q * math.cos(a), cy + q * math.sin(a), z - .05))
    for i in range(n):
        for j in range(k): f.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)); uv += [(j / k * 1.4, i * H / n / 1.2), ((j + 1) / k * 1.4, i * H / n / 1.2), ((j + 1) / k * 1.4, (i + 1) * H / n / 1.2), (j / k * 1.4, (i + 1) * H / n / 1.2)]
    t = obj('trunk', v, f, bark, True, uv); nv, nf = [], []; tw = []
    def tuft(c, d, s):
        for _ in range(44):
            q = V((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized(); q = (q + d * .75).normalized(); e = q.cross(V((g.random(), g.random(), g.random()))).normalized() * .017; b = c + d * g.uniform(-.25, .2) * s; i = len(nv); tip = b + q * s * g.uniform(.7, 1.1); nv.extend((b - e, b + e, tip)); nf.append((i, i + 1, i + 2))
    for i in range(g.randint(46, 58)):
        z = H * g.uniform(.52, .985) if i > 2 else H * g.uniform(.34, .5); a = g.random() * math.tau; ln = (.55 + 3.1 * (1 - abs(z / H - .66) * 2.1)) * g.uniform(.6, 1.15) if i > 2 else g.uniform(.7, 1.4); cx, cy = mid(z); p0 = V((cx, cy, z)); rise = g.uniform(.05, .5); pts = [p0 + V((math.cos(a) * ln * s, math.sin(a) * ln * s, rise * ln * s * s)) for s in (0, .35, .7, 1)]; tw.append(pts)
        for s in (.45, .6, .72, .84, .93, 1.0):
            for _ in range(3 if i > 2 else 1): c = p0 + V((math.cos(a) * ln * s, math.sin(a) * ln * s, rise * ln * s * s)) + V((g.gauss(0, .28), g.gauss(0, .28), g.gauss(.05, .16))); tuft(c, V((math.cos(a) * .4 + g.gauss(0, .3), math.sin(a) * .4 + g.gauss(0, .3), .8)).normalized(), .30)
    nd = obj('needles', nv, nf, needles); bv, bf = [], []
    for pts in tw:
        for j, p in enumerate(pts):
            q = .045 * (1 - j * .24); bv += [p + V((0, 0, q)), p + V((-q * .7, q * .7, -q * .5)), p + V((q * .7, -q * .7, -q * .5))]
            if j: i = len(bv) - 6; bf += [(i + m, i + (m + 1) % 3, i + 3 + (m + 1) % 3, i + 3 + m) for m in range(3)]
    return t, nd, obj('twigs', bv, bf, twig)
def _soft_sky():
    """The photographed sky without its own sun, so that ours can stand where the room needs it."""
    d = f'{CACHE}/ph/noon_grass_soft'; f = f'{d}/noon_grass_soft_2k.hdr'
    if os.path.exists(f): return
    os.makedirs(d, exist_ok=True); p = kit._get(kit._files('noon_grass')['hdri']['2k']['hdr']['url'], f'{CACHE}/ph/noon_grass/noon_grass_2k.hdr'); i = bpy.data.images.load(p); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); a = np.minimum(a.reshape(-1, 4), [1.6, 1.6, 1.7, 1]).astype(np.float32); a = a.reshape(h, w, 4)[::-1, :, :3]; e = np.ceil(np.log2(np.maximum(a.max(2), 1e-9))); q = np.column_stack([np.clip(a.reshape(-1, 3) / 2.0 ** e.reshape(-1, 1) * 256, 0, 255), (e.ravel() + 128).clip(0, 255)]).astype(np.uint8); open(f, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % (h, w) + q.tobytes()); bpy.data.images.remove(i); json.dump({'hdri': {'2k': {'hdr': {'url': 'file://noon_grass_soft'}}}}, open(f'{d}/files.json', 'w'))
def outdoors(name, seed=1, green=True, sunward=(1, .5, -.9), samples=96):
    """Renders the grounds as seen from the middle of a room with windows in its left wall. Kept in the cache under `name` for kit.sky()."""
    d = f'{CACHE}/ph/{name}'; f = f'{d}/{name}_2k.hdr'
    if os.path.exists(f): return
    os.makedirs(d, exist_ok=True); start('outdoors', 9, 10, 3); g = random.Random(seed); _soft_sky(); sky('noon_grass_soft', 1.0, turn=math.radians(200)); sun(sunward, 5.2, (1, .93, .82), .6)
    lawn = mat('lawn', 'grass_ground', 1.7, (.62, .92, .34), nscale=1.5); lawn2 = mat('straw', 'forest_leaves_02', 1.2, (.75, .50, .38)); bark = mat('bark', 'pine_bark', 1, (1.05, .95, .88)); needle = mat('needle', color=(.075, .125, .035), rough=.6, thin=.5); twig = mat('twig', color=(.12, .085, .06), rough=.9); brick = mat('pale brick', 'brick_wall_13', 1.7, (1.75, 1.6, 1.42)); shade = mat('shade', color=(.035, .04, .045), rough=.1); white = mat('white trim', color=(.72, .72, .69), rough=.6); path = mat('path', 'concrete_pavement', 3, (1.7, 1.65, 1.55)); roof = mat('roof', color=(.028, .13, .088), rough=.42, metal=.2) if green else mat('roof', 'grey_roof_01', 3, (.8, .75, .7)); leaf = mat('box leaf', 'leafy_grass', .6, (.42, .75, .30))
    boxuv(obj('lawn', [(-140, -140, -.35), (-4.9, -140, -.35), (-4.9, 140, -.35), (-140, 140, -.35)], [(0, 1, 2, 3)], lawn), 1)
    def mound(cx, cy, rx, ry, m, h=.06, z=-.35, n=40): boxuv(obj('bed', [(cx, cy, z + h)] + [(cx + rx * q * math.cos(a) * (1 + .1 * math.sin(3 * a + cx)), cy + ry * q * math.sin(a) * (1 + .12 * math.cos(2 * a)), z + h * e) for q, e in ((.7, .9), (1, 0)) for a in [i / n * math.tau for i in range(n)]], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)], m, True))
    def bush(x, y, r):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=r, location=(0, 0, 0)); o = bpy.context.object; o.name = 'bush'; [setattr(v, 'co', v.co * (1 + .16 * g.random() * (1 if (i % 3) else -.8) + .05 * math.sin(v.co.x * 9 + x) * math.cos(v.co.y * 8))) for i, v in enumerate(o.data.vertices)]; o.data.materials.append(leaf); o.matrix_basis = Matrix.Translation((x, y, -.35 + r * .72)) @ Matrix.Diagonal((1, 1.05, .82, 1)); boxuv(o)
    # a school building across the lawn: pale brick, deep eaves, a covered walk
    bx, by, bw, bl, bh = -38, 6, 13, 44, 3.4; box((bx - bw, by - bl / 2, -.4), (bx, by + bl / 2, bh), brick, 0, 1)
    for i in range(12):
        y = by - bl / 2 + 2.4 + i * 3.55
        if i == 6: box((bx - .05, y - 1.1, -.3), (bx + .03, y + 1.1, 2.2), shade, 0); box((bx, y - .05, -.3), (bx + .06, y + .05, 2.2), white, 0); continue
        for s in (-.62, .62): box((bx - .05, y + s - .5, .8), (bx + .02, y + s + .5, 2.4), shade, 0); box((bx, y + s - .55, .72), (bx + .06, y + s + .55, .82), white, 0)
    E, O = 1.0, 3.2; rz = bh + 2.5; a = [(bx + O, by - bl / 2 - E, bh), (bx + O, by + bl / 2 + E, bh), (bx - bw - E, by + bl / 2 + E, bh), (bx - bw - E, by - bl / 2 - E, bh)]; r1, r2 = (bx - bw / 2 + 1, by - bl / 2 + 5, rz), (bx - bw / 2 + 1, by + bl / 2 - 5, rz)
    boxuv(obj('roof', a + [r1, r2], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], roof)); box((bx - bw - E, by - bl / 2 - E, bh - .32), (bx + O, by + bl / 2 + E, bh + .01), roof if green else white, 0, 1)
    if green:
        for i in range(int(bl / .5)):
            y = by - bl / 2 - E + .3 + i * .5; q = min(1, max(0, min((y - a[0][1]) / 6, (a[1][1] - y) / 6))); p0, p1 = V((bx + O, y, bh + .03)), V((bx + O + (r1[0] - bx - O) * q, y, bh + (rz - bh) * q + .03)); o = tube([p0, (p0 + p1) / 2, p1], .022, roof, 4)
        for yy in (by - 9, by + 12):   # the square roof lanterns of the campus
            b0, b1, z0, z1 = 3.0, 2.2, rz - .9, rz + 1.5; c = (bx - bw / 2 + 1, yy); v = [(c[0] + sx * b, c[1] + sy * b, z) for b, z in ((b0, z0), (b1, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; boxuv(obj('lantern', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], roof))
            for s in (-.7, .7): box((c[0] + 2.35, yy + s - .4, z0 + 1.35), (c[0] + 2.72, yy + s + .4, z0 + 1.95), shade, 0)
    for i in range(9): y = by - bl / 2 + 1 + i * (bl - 2) / 8; box((bx + O - .9, y - .3, -.35), (bx + O - .3, y + .3, bh - .3), brick, 0, 2)
    boxuv(obj('walk', [(bx, by - bl / 2, -.33), (bx + O, by - bl / 2, -.33), (bx + O, by + bl / 2, -.33), (bx, by + bl / 2, -.33)], [(0, 1, 2, 3)], path), 1); boxuv(obj('walk', [(bx + O, by + 1, -.335), (-4.9, by - 9, -.335), (-4.9, by - 7.2, -.335), (bx + O, by + 3, -.335)], [(0, 1, 2, 3)], path), 0)
    mound(bx + O + 1.2, by - 11, 1.2, 9, lawn2); mound(bx + O + 1.2, by + 13, 1.2, 9, lawn2)
    for i in range(16): y = by - 19 + i * 2.5; (abs(y - by - 2) > 2.5) and bush(bx + O + 1.2, y, g.uniform(.42, .6))
    trees = [_pine(seed * 10 + i, bark, needle, twig) for i in range(5)]; spots = [(-12.5, -7.5), (-14.5, 1.8), (-17, 10.5), (-20, -3.6), (-10.8, 13.5), (-23, 5), (-25, -14), (-11.5, -15.5), (-27, 17), (-18, -22), (-16, 23)] + [(g.uniform(-90, -56), g.uniform(-60, 70)) for _ in range(46)] + [(g.uniform(-50, -12), s * g.uniform(34, 60)) for s in (-1, 1) for _ in range(9)]
    for i, (x, y) in enumerate(spots):
        x += seed * .37; y += (seed % 3 - 1) * 1.6; M = Matrix.Translation((x, y, -.35)) @ Matrix.Rotation(g.random() * 6.28, 4, 'Z') @ Matrix.Scale(g.uniform(.88, 1.12), 4)
        for o in trees[i % 5]: q = o.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_basis = M
        if i < 11: mound(x, y, g.uniform(1.4, 2.4), g.uniform(1.4, 2.6), lawn2, .08)
    for t in trees:
        for o in t: bpy.data.objects.remove(o)
    from bake import pano; pano(f, (2048, 1024), samples); json.dump({'hdri': {'2k': {'hdr': {'url': f'file://{name}'}}}}, open(f'{d}/files.json', 'w'))

# ---------- flags ----------
def us_flag(W=1500, H=900):
    """Proportions of the everyday 3 x 5 ft flag: 13 stripes, 50 stars in nine rows."""
    im = Image.new('RGB', (W, H), (244, 241, 234)); d = ImageDraw.Draw(im); s = H / 13
    for i in range(0, 13, 2): d.rectangle((0, round(i * s), W, round((i + 1) * s) - 1), fill=(170, 28, 44))
    cw, ch = W * .4, 7 * s; d.rectangle((0, 0, cw, ch - 1), fill=(32, 38, 86)); r = s * .40
    for row in range(9):
        for c in range(6 if row % 2 == 0 else 5):
            x, y = cw * ((2 * c + 1 + row % 2) / 12), ch * (row + 1) / 10; d.polygon([(x + (r if k % 2 == 0 else r * .382) * math.sin(k * math.pi / 5), y - (r if k % 2 == 0 else r * .382) * math.cos(k * math.pi / 5)) for k in range(10)], fill=(248, 246, 240))
    return im
def sc_flag(W=1500, H=900):
    """South Carolina: white palmetto on indigo, crescent in the upper hoist corner."""
    K = 2; im = Image.new('RGB', (W * K, H * K), (16, 34, 78)); d = ImageDraw.Draw(im); w = (246, 245, 240); cx, top, bot = W * K * .5, H * K * .40, H * K * .845; u = H * K; L_, R_ = [], []
    for i in range(41): t = i / 40; y = bot + (top - bot) * t; q = u * (.034 - .010 * t + .030 * math.exp(-t / .07)); off = u * .006 * math.sin(t * 3); L_.append((cx - q + off, y)); R_.append((cx + q + off, y))
    d.polygon(L_ + R_[::-1], fill=w); d.polygon([(cx - u * .13, bot + u * .012), (cx - u * .05, bot - u * .012), (cx + u * .05, bot - u * .012), (cx + u * .13, bot + u * .012), (cx + u * .07, bot + u * .022), (cx - u * .07, bot + u * .022)], fill=w); hub = (cx + u * .004, top + u * .012)
    for a0, n, bend in ((90, .235, 0), (64, .25, -.5), (116, .25, .5), (40, .265, -.85), (140, .265, .85), (16, .27, -1.15), (164, .27, 1.15), (-8, .25, -1.25), (188, .25, 1.25), (-32, .21, -1.1), (212, .21, 1.1)):
        p = []; a = math.radians(a0); x, y = hub; m = 26
        for i in range(m + 1): q = a + bend * (i / m) ** 1.2; p.append((x, y, q)); x += u * n / m * math.cos(q); y -= u * n / m * math.sin(q)
        for i in range(3, m + 1):
            x, y, q = p[i]; t = i / m; l = u * .078 * math.sin(math.pi * min(1, t ** .75 * .96 + .04)) ** .7 + u * .006
            for s in (-1, 1): b = q + s * (1.0 - .45 * t); z = u * .0050; d.polygon([(x - z * math.cos(q), y + z * math.sin(q)), (x + l * math.cos(b), y - l * math.sin(b)), (x + z * math.cos(q), y - z * math.sin(q))], fill=w)
        for i in range(m): z = u * .0055 * (1 - i / m * .75); d.line([p[i][:2], p[i + 1][:2]], fill=w, width=max(2, int(z * 2)))
    d.ellipse((hub[0] - u * .036, hub[1] - u * .03, hub[0] + u * .036, hub[1] + u * .035), fill=w)
    mx, my, r = W * K * .165, H * K * .235, u * .105; c = Image.new('L', im.size, 0); e = ImageDraw.Draw(c); e.ellipse((mx - r, my - r, mx + r, my + r), fill=255); a = math.radians(135); o = r * .46; r2 = r * .86; e.ellipse((mx + o * math.cos(a) - r2, my - o * math.sin(a) - r2, mx + o * math.cos(a) + r2, my - o * math.sin(a) + r2), fill=0); im.paste(w, (0, 0), c); return im.resize((W, H), Image.LANCZOS)
def drape(key, material, at, turn=0, w=1.5, h=.9, spread=.42, dip=.10, reach=.8, nx=56, ny=34, frames=150, flip=False):
    """A flag on an upright staff, dropped by the cloth solver and kept: hoist down the staff, a short spreader in the head seam."""
    f = f'{ART}/drape_{key}.npy'; uv = [(i / nx, 1 - j / ny) for j in range(ny + 1) for i in range(nx + 1)]; faces = [(j * (nx + 1) + i + nx + 1, j * (nx + 1) + i + nx + 2, j * (nx + 1) + i + 1, j * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    if not os.path.exists(f):
        g = random.Random(key); ph = [g.random() * 6 for _ in range(4)]; k = int(round(spread * nx)); v = []
        for j in range(ny + 1):
            for i in range(nx + 1):
                s = i / nx * w; x = min(s, spread * w) * reach + max(0, s - spread * w) * .35; y = .055 * math.sin(s * 15 + ph[0]) * min(1, s * 5) + .03 * math.sin(s * 31 + ph[1]) * min(1, s * 5); v.append((x + .012, y, -j / ny * h - dip * min(1, (s / (spread * w)) ** 1.3) - max(0, s - spread * w) * .5))
        o = obj('sim', v, faces, None); pins = [j * (nx + 1) for j in range(ny + 1)] + [i for i in range(k + 1)]; vg = o.vertex_groups.new(name='pin'); vg.add(pins, 1, 'REPLACE'); m = o.modifiers.new('c', 'CLOTH'); c = m.settings; c.quality = 8; c.mass = .16; c.tension_stiffness = c.compression_stiffness = 14; c.shear_stiffness = 5; c.bending_stiffness = .35; c.air_damping = 2.2; c.vertex_group_mass = 'pin'; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .006; sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames; m.point_cache.frame_end = frames
        for i in range(1, frames + 1): sc.frame_set(i)
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; np.save(f, np.array([q.co for q in me.vertices], np.float32)); sc.frame_set(1); bpy.data.objects.remove(o)
    o = obj('flag', [tuple(q) for q in np.load(f).tolist()], faces, material, True, [((1 - uv[q][0]) if flip else uv[q][0], uv[q][1]) for t in faces for q in t], 'vx'); o['fine'] = .2; return move(o, at, turn)
def staff(x, y, brass, wood, h=2.45):
    lathe([(0, 0), (.145, 0), (.15, .008), (.145, .022), (.09, .04), (.045, .055), (.03, .075), (.026, .16), (.030, .17), (.022, .18), (0, .18)], brass, (x, y, 0), 36); lathe([(0, .16), (.0145, .16), (.0145, h), (0, h)], wood, (x, y, 0), 16); lathe([(0, h - .01), (.019, h - .01), (.019, h + .02), (.011, h + .03), (.02, h + .045), (.011, h + .06), (.016, h + .075), (.024, h + .115), (.013, h + .16), (0, h + .20)], brass, (x, y, 0), 20)

# ---------- things students leave ----------
def backpack(cloth_, trim_, metal, at=(0, 0, 0), turn=0, lean=-8, seed=1, k=1.0):
    """A soft, half-full school bag standing on its base."""
    g = random.Random(seed); ph = [g.random() * 6 for _ in range(6)]; o = []; sp = lambda a, q: math.copysign(abs(a) ** q, a)
    def pod(c, r, e, nu=30, nv=20, sag=.12, bump=.006):
        v, f = [], []
        for j in range(nv + 1):
            b = -math.pi / 2 + math.pi * j / nv
            for i in range(nu): a = i / nu * math.tau; x, y, z = sp(math.cos(b), e) * sp(math.cos(a), e), sp(math.cos(b), e) * sp(math.sin(a), e), sp(math.sin(b), e * .9); t = bump * (math.sin(z * 9 + 3 * x + ph[0]) + .7 * math.sin(x * 11 - z * 5 + ph[1]) + .5 * math.sin(z * 21 + x * 7 + ph[2]) + .5 * math.sin(y * 13 + ph[3])); v.append((c[0] + x * r[0] * (1 - .10 * max(0, z)) + t, c[1] + y * r[1] * (1.12 - .32 * z) + t * 1.3, c[2] + z * r[2] + t * .5))
        for j in range(nv):
            for i in range(nu): f.append((j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i))
        q = obj('bag', v, f, cloth_, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(q.data); bm.free(); boxuv(q); q['fine'] = .2; return q
    o += [pod((0, 0, .225), (.155, .085, .222), .52), pod((0, -.088, .140), (.125, .045, .118), .50, 24, 14, bump=.004), pod((0, -.082, .315), (.118, .030, .062), .5, 20, 10, bump=.003)]
    o.append(tube([(-.149, -.012, .10), (-.150, -.015, .30), (-.10, -.012, .425), (0, -.010, .447), (.10, -.012, .425), (.150, -.015, .30), (.149, -.012, .10)], .0045, trim_, 6)); o.append(tube([(-.118, -.098, .06), (-.120, -.112, .19), (-.06, -.112, .252), (.06, -.112, .252), (.120, -.112, .19), (.118, -.098, .06)], .004, trim_, 6)); o.append(tube([(-.035, .05, .435), (-.028, .06, .485), (.028, .06, .485), (.035, .05, .435)], .008, trim_, 8))
    for s in (-1, 1): o.append(tube([(s * .05, .075, .43), (s * .075, .125, .33), (s * .095, .130, .18), (s * .115, .085, .06)], .013, trim_, 8))
    o.append(box((-.004, -.128, .225), (.004, -.122, .252), metal, .001)); T_ = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'X') @ Matrix.Scale(k, 4)
    for q in o: q.matrix_basis = T_ @ q.matrix_basis
    return o
def laptop(shell, keys, sheet, key, at, turn=0, open_=108, w=.322, d=.222):
    o = [box((-w / 2, -d / 2, .002), (w / 2, d / 2, .0135), shell, .004), box((-w / 2 + .022, -.012, .0134), (w / 2 - .022, d / 2 - .022, .0138), gapm(keys), 0), box((-.055, -d / 2 + .012, .0135), (.055, -.026, .01375), gapm(keys), 0)]
    for j in range(5):
        for i in range(13): x0 = -w / 2 + .026 + i * (w - .052) / 13; q = box((x0, -.008 + j * .0178, .0137), (x0 + (w - .052) / 13 * .86, -.008 + j * .0178 + .0148, .0152), keys, 0); q['fine'] = 1; o.append(q)
    lid = [box((-w / 2, -.004, 0), (w / 2, .0035, d), shell, .003), box((-w / 2 + .003, -.0046, .004), (w / 2 - .003, -.0039, d - .003), gapm(keys), 0), printed(sheet, key, (0, -.0050, d / 2 + .004), (0, -1, 0), w - .018, d - .028)]; M = Matrix.Translation((0, d / 2 - .004, .013)) @ Matrix.Rotation(math.radians(90 - open_), 4, 'X')
    for q in lid: q.matrix_basis = M @ q.matrix_basis
    return move(o + lid, at, turn)
def gapm(m): return bpy.data.materials.get('black plastic') or m
def bookrow(x0, x1, z, colours, page, depth=.17, h=(.19, .27), gap=.12, seed=1, lean=.12):
    """Books standing on a shelf that runs along local x, spines at y = 0 facing -y."""
    g = random.Random(seed); x = x0; o = []
    while x < x1:
        w, hh, dd = g.uniform(.014, .042), g.uniform(*h), depth * g.uniform(.82, 1.0); a = 0
        if g.random() < gap: a = g.uniform(.06, lean); x += hh * math.sin(a) * .9
        if x + w > x1: break
        c = colours[g.randrange(len(colours))]; y = g.uniform(0, .02); q = [box((0, y, 0), (w, y + dd, hh), c, .0015, 2), box((.002, y + .004, hh - .0005), (w - .002, y + dd + .0006, hh + .0006), page, 0)]
        if g.random() < .7: q += [box((-.0002, y - .0004, hh * k), (w + .0002, y + .004, hh * k + .004), page, 0) for k in ((.82, .12) if g.random() < .6 else (.7,))]
        for i in q: i['fine'] = .3; i.matrix_basis = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(-a, 4, 'Y') @ i.matrix_basis
        o += q; x += w + .0008
        if g.random() < .05: x += g.uniform(.03, .10)
    return o
