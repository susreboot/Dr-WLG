"""1947: a wartime barracks at the former Columbia Army Air Base, half turned into a school. Bare studs and trusses, late sun over the old runway; study tables,
a typewriter and a workbench where bunks were cleared, crates of surplus, sewing machines, wash day, a few beds that each belong to somebody, and a scale model
of a B-25 hanging under the roof. The smaller things are in airbase_things.py."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament, airbase_things as T_
from airbase_things import *
from nightschool import stock, open_book, shut_book, potbelly, coat, hat, sheet, face, SCRIPT, rad, scanmap
from tamassee import grid, bedding, mug, paper, pencil
from PIL import ImageDraw, ImageFont, ImageFilter
ART = f'{CACHE}/art'; os.makedirs(ART, exist_ok=True)

# ---------- drawn surfaces ----------
def boards(name, tex, seams, n, span, src, S=2048, seed=1, tone=.13, nails=0.0, stain=.10, gap=.35):
    """A tile of n boards, span metres square, cut from a scan of src metres: every board another length of the scan, with its own tone, one butt joint on a
    framing member and nails at every member, so a long wall or floor never shows the same knot in a row."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    f = kit._files(tex); A = {}
    for k, keys in (('d', ('Diffuse', 'diffuse', 'col', 'coll1', 'col1')), ('n', ('nor_gl',)), ('r', ('arm',))): u = f[next(x for x in keys if x in f)]['2k']['jpg']['url']; A[k] = np.asarray(Image.open(kit._get(u, f'{CACHE}/ph/{tex}/{os.path.basename(u)}')).convert('RGB'), np.float32)
    g = np.random.default_rng(seed); out = {k: np.zeros((S, S, 3), np.float32) for k in 'dnr'}; e = np.linspace(0, S, n + 1).round().astype(int); L_ = int(S * src / span); stud = S / 4; last = -1
    for i in range(n):
        j = g.integers(len(seams) - 1)
        while j == last: j = g.integers(len(seams) - 1)
        last = j; a, b = int(seams[j] * 2) + 1, int(seams[j + 1] * 2) - 1; h = e[i + 1] - e[i]; off = g.integers(L_); joint = int(stud * g.integers(4)); flip = g.random() < .5
        for k in 'dnr':
            q = np.asarray(Image.fromarray(A[k][a:b].astype(np.uint8)).resize((L_, h), Image.LANCZOS), np.float32); q = q[:, (np.arange(S) + off) % L_]
            if flip: q = q[:, ::-1].copy(); q[..., 0] = 255 - q[..., 0] if k == 'n' else q[..., 0]
            if k == 'd': q = q * (1 + g.normal(0, tone)) * np.array((1 + g.normal(0, .02), 1, 1 + g.normal(0, .04)))
            out[k][e[i]:e[i + 1]] = np.roll(q, joint, 1)
        x = joint % S; out['d'][e[i]:e[i + 1], x:x + 3] *= .30; out['r'][e[i]:e[i + 1], x:x + 3, 1] = 240
        if nails:
            for s in range(4):
                for q in (.24, .76):
                    for dx in ((-9, 11) if int(stud * s) == x else (0,)):
                        cx, cy = int(stud * s + dx + g.normal(0, 1.5)) % S, int(e[i] + h * q + g.normal(0, 2)); yy, xx = np.ogrid[-9:10, -9:10]; r2 = np.hypot(yy, xx); Y, X = (cy + np.arange(-9, 10)) % S, (cx + np.arange(-9, 10)) % S; w = (np.clip(4.2 - r2, 0, 1) * .75 + np.exp(-(r2 / 6) ** 2) * .25) * nails; out['d'][np.ix_(Y, X)] *= (1 - w)[..., None]
        for y in (e[i], e[i + 1] - 1): out['d'][y] *= gap; out['r'][y, :, 1] = 235
        out['n'][e[i], :, 1] = 90; out['n'][e[i + 1] - 1, :, 1] = 165
    if stain: a, b = ornament.noise(S, S, 3, g, 6), ornament.noise(S, S, 24, g, 3); out['d'] *= (1 + a * stain * 1.6 + b * stain * .5)[..., None]; out['r'][..., 1] += a * 22
    out['r'][..., 2] = 0
    for k in 'dnr': Image.fromarray(out[k].clip(0, 255).astype(np.uint8)).save(p[k])
    return p
def paint(name, tone, seed=3, chips=1.0):
    """Wartime paint on aluminium plate: lapped seams, rows of flush rivets, patches touched up in a slightly different shade, chalked by the sun and worn to bare metal along edges and round fasteners. One tile is 36 cm of the model."""
    p = {k: f'{ART}/{name}_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    S = 1024; g = np.random.default_rng(seed); t = np.ones((S, S), np.float32); r = np.full((S, S), .62, np.float32); h = np.zeros((S, S), np.float32); wear = np.zeros((S, S), np.float32); xs = [0, 190, 330, 540, 700, 860, S]; ys = [0, 150, 330, 480, 700, 850, S]; yy, xx = np.mgrid[0:S, 0:S]
    for i in range(6):
        for j in range(6): k = g.normal(0, 1); t[ys[j]:ys[j + 1], xs[i]:xs[i + 1]] *= 1 + k * .030; r[ys[j]:ys[j + 1], xs[i]:xs[i + 1]] += k * .03
    for q in xs[:-1]: t[:, q:q + 2] *= .66; h[:, q:q + 2] -= 1; wear += np.exp(-np.minimum(abs(xx - q), S - abs(xx - q)) / 9.)
    for q in ys[:-1]: t[q:q + 2] *= .66; h[q:q + 2] -= 1; wear += np.exp(-np.minimum(abs(yy - q), S - abs(yy - q)) / 9.)
    dots = np.zeros((S, S), bool)
    for q in xs[:-1]:
        for y in range(6, S, 14): dots[y:y + 3, (q + 9) % S:(q + 9) % S + 3] = True
    for q in ys[:-1]:
        for x in range(6, S, 14): dots[(q + 9) % S:(q + 9) % S + 3, x:x + 3] = True
    t[dots] *= .74; h[dots] += .8; a, b, c = ornament.noise(S, S, 4, g, 6), ornament.noise(S, S, 60, g, 3), ornament.noise(S, S, 14, g, 4); t *= 1 + a * .16 + b * .05; r += a * .08 + b * .04
    bare = np.clip((wear * .42 + c * 1.1 + b * .75 + dots * .22 - 1.02 + .12 * (chips - 1)) * 14, 0, 1); d = np.array(tone, np.float32) * t[..., None]; m = np.array((178, 178, 174), np.float32) * (1 + b * .2)[..., None]; d = d * (1 - bare[..., None]) + m * bare[..., None]; r = r * (1 - bare) + .34 * bare; h -= bare * .25
    Image.fromarray(d.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(h, .22).save(p['n']); Image.fromarray(np.dstack([np.full((S, S), 255.), r.clip(.2, .9) * 255, bare * 255]).astype(np.uint8)).save(p['r']); return p
def roundel():
    """The national marking of 1943 to 1947: white star on a blue disc between white bars, edged in blue."""
    def draw(im, d):
        W_, H_ = im.size; blue, white = (30, 38, 60), (186, 184, 172); im.paste(blue, (0, 0, W_, H_)); c = (W_ / 2, H_ / 2); u = H_ / 2 / 1.125; d.rectangle((c[0] - 2 * u, c[1] - .25 * u, c[0] + 2 * u, c[1] + .25 * u), fill=white); 
        d.ellipse((c[0] - u, c[1] - u, c[0] + u, c[1] + u), fill=blue); d.polygon([(c[0] + (u if k % 2 == 0 else u * .382) * math.sin(k * math.pi / 5), c[1] - (u if k % 2 == 0 else u * .382) * math.cos(k * math.pi / 5)) for k in range(10)], fill=white)
        a = np.asarray(im, np.float32) * (1 + ornament.noise(H_, W_, 4, np.random.default_rng(5), 5)[..., None] * .20); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return sheet('roundel43', 768, 408, draw)
def ticking():
    def draw(im, d):
        S = im.size[0]; g = np.random.default_rng(1); a = np.ones((S, S, 3), np.float32) * (196, 188, 166); x = np.arange(S)
        for q in range(0, S, 64):
            for o, w in ((8, 14), (30, 3), (38, 3), (46, 3)): a[:, (x >= q + o) & (x < q + o + w)] = (62, 74, 98)
        a *= (1 + ornament.noise(S, S, 4, g, 5) * .22 + g.normal(0, .05, (S, S)))[..., None]; im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return sheet('ticking', 512, 512, draw)
def lesson():
    """An evening's work on the blackboard: the school's motto to copy, and sums."""
    def draw(im, d):
        W_, H_ = im.size; g = np.random.default_rng(6); q = random.Random(9); a = np.full((H_, W_, 3), (33, 37, 35), np.float32) * (1 + ornament.noise(H_, W_, 3, g, 5) * .25)[..., None]; im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8))); dust = Image.new('L', im.size); e = ImageDraw.Draw(dust)
        for _ in range(60): x, y = q.random() * W_, q.random() * H_; e.line([(x, y), (x + q.uniform(.08, .25) * W_, y + q.uniform(-.09, .09) * H_)], fill=q.randint(12, 40), width=int(q.uniform(.05, .12) * H_))
        im.paste((200, 199, 190), mask=dust.filter(ImageFilter.GaussianBlur(15))); ink = Image.new('L', im.size); e = ImageDraw.Draw(ink); f = lambda k: ImageFont.truetype(SCRIPT, int(H_ * k))
        e.text((W_ * .06, H_ * .03), 'Why stop learning?', font=f(.125), fill=230)
        for y in (.36, .49): e.line([(W_ * .06, H_ * y), (W_ * .94, H_ * (y + .004))], fill=120, width=3)
        e.text((W_ * .08, H_ * .34), 'Why stop', font=f(.082), fill=170)
        for i, (x, l) in enumerate(((.08, ('  12', 'x  4', '  48')), (.32, (' 365', '-  90', ' 275')), (.58, ('$ 2.50', '+ 1.75', '$ 4.25')))):
            for j, s in enumerate(l): e.text((W_ * x, H_ * (.55 + j * .125 + (.012 if j == 2 else 0))), s, font=f(.078), fill=220)
            e.line([(W_ * (x - .01), H_ * .825), (W_ * (x + .17), H_ * .822)], fill=215, width=4)
        k = np.asarray(ink, np.float32) * (.45 + .75 * g.random((H_, W_))); k *= g.random((H_, W_)) > .13; im.paste((228, 226, 216), mask=Image.fromarray(k.clip(0, 235).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)))
    return sheet('lesson47', 1024, 720, draw)

def ground(name, base, spread, fleck, seed):
    """Modelmaker's ground: dyed sawdust or sifted sand on glue."""
    def draw(im, d):
        S = im.size[0]; g = np.random.default_rng(seed); a, b = ornament.noise(S, S, 5, g, 5), ornament.noise(S, S, 110, g, 2); c = np.array(base, np.float32) * (1 + a * spread + b * fleck + g.normal(0, fleck * .35, (S, S)))[..., None]; c += (a[..., None] * 30).clip(0, 40) * np.array((1, .75, .3)); im.paste(Image.fromarray(c.clip(0, 255).astype(np.uint8)))
    return sheet(name, 512, 512, draw)
def silhouettes():
    """A recognition card: the bomber from three sides in black, no lettering."""
    def draw(im, d):
        W_, H_ = im.size; im.paste((214, 206, 184), (0, 0, W_, H_)); k = W_ / 24; blk = (30, 29, 27); P_ = lambda q, x, y: d.polygon([(x + a * k, y + b * k) for a, b in q], fill=blk); cx, cy = W_ / 2, H_ * .33
        for s in (-1, 1): P_([(0, -2.9), (s * 2.95, -2.75), (s * 10, -2.0), (s * 10.3, -1.4), (s * 10, -.4), (s * 2.95, .45), (0, 1)], cx, cy); d.ellipse((cx + (s * 2.95 - .76) * k, cy - 4.2 * k, cx + (s * 2.95 + .76) * k, cy - 2.4 * k), fill=blk); P_([(s * 2.95 - .72, -3.6), (s * 2.95 + .72, -3.6), (s * 2.95 + .6, .4), (s * 2.95 + .1, 2.7), (s * 2.95 - .1, 2.7), (s * 2.95 - .6, .4)], cx, cy); P_([(0, 5.6), (s * 3.4, 5.9), (s * 3.4, 7.4), (0, 7.5)], cx, cy); P_([(s * 3.28, 5.4), (s * 3.46, 5.4), (s * 3.46, 7.8), (s * 3.28, 7.8)], cx, cy)
        P_([(-.3, -7.9), (.3, -7.9), (.72, -6), (.72, 3), (.35, 7.6), (0, 8.2), (-.35, 7.6), (-.72, 3), (-.72, -6)], cx, cy); y = H_ * .70
        P_([(-8, .3), (-7.6, -.2), (-6, -.6), (-5, -1.15), (2, -1.1), (8, -.9), (8, -.2), (4, .7), (0, 1.05), (-6, 1.05), (-7.7, .8)], cx, y); P_([(5.4, -.3), (5.2, -1.9), (5.9, -2.6), (7.2, -1.9), (7.8, -.4), (7.2, .4), (6, .4)], cx, y); d.ellipse((cx - 4.6 * k, y - .7 * k, cx - 1 * k, y + .8 * k), fill=blk); y = H_ * .89
        for s in (-1, 1): P_([(0, -.4), (s * 2.95, -.75), (s * 10.3, -.75), (s * 10.3, -.62), (s * 2.95, -.2), (0, .2)], cx, y); d.ellipse((cx + (s * 2.95 - .76) * k, y - 1.2 * k, cx + (s * 2.95 + .76) * k, y + .3 * k), fill=blk); P_([(s * 3.3, -2.3), (s * 3.45, -2.3), (s * 3.45, .2), (s * 3.3, .2)], cx, y)
        d.ellipse((cx - .72 * k, y - 1.2 * k, cx + .72 * k, y + 1.05 * k), fill=blk); d.rectangle((W_ * .03, W_ * .03, W_ * .97, H_ - W_ * .03), outline=(70, 66, 58), width=3); a = np.asarray(im, np.float32) * (1 + ornament.noise(H_, W_, 3, np.random.default_rng(8), 5)[..., None] * .16); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return sheet('silhouettes', 640, 900, draw)

def galvanised():
    """Hot-dipped zinc: big soft crystals, dulled."""
    def draw(im, d):
        S = im.size[0]; g = np.random.default_rng(12); n = 1100; P = g.random((n, 2)) * S; yy, xx = np.mgrid[0:S:2, 0:S:2]; best = np.full(xx.shape, 1e9); who = np.zeros(xx.shape, int)
        for i, (x, y) in enumerate(P): dx, dy = np.abs(xx - x), np.abs(yy - y); q = np.minimum(dx, S - dx) ** 2 + np.minimum(dy, S - dy) ** 2; k = q < best; best[k] = q[k]; who[k] = i
        t = g.normal(1, .045, n)[who]; t = np.asarray(Image.fromarray(t.astype(np.float32)).resize((S, S), Image.BICUBIC)); t = t * (1 + ornament.noise(S, S, 4, g, 5) * .22); im.paste(Image.fromarray((np.array((168, 171, 172), np.float32) * t[..., None]).clip(0, 255).astype(np.uint8)))
    return sheet('galvanised', 512, 512, draw)
def speckle():
    """Blue enamelled ware with white flecks."""
    def draw(im, d):
        q = random.Random(2); im.paste((34, 52, 78), (0, 0, *im.size)); S = im.size[0]
        for _ in range(5200): x, y, r = q.random() * S, q.random() * S, q.choice((.8, 1, 1.2, 1.8, 2.6)); c = q.randint(120, 215); d.ellipse((x - r, y - r, x + r, y + r), fill=(c - 14, c - 6, c))
    return sheet('speckle', 512, 512, draw)
def notices():
    """Things for the notice board: a timetable grid, typed sheets, a hand-ruled list. The lines are only the look of writing."""
    def draw(im, d):
        q = random.Random(5); im.paste((224, 215, 190), (0, 0, *im.size)); ink = (62, 58, 56)
        def words(x0, x1, y, h, c=ink, gap=.35):
            x = x0
            while x < x1 - 8:
                w = q.uniform(1.2, 5) * h; w = min(w, x1 - x); xx = x
                while xx < x + w - 1: e = q.choice((0, 0, 0, -.45)) * h; d.rectangle((xx, y + e, xx + h * .34, y + h * .62), fill=tuple(int(v + q.randint(0, 60)) for v in c)); xx += h * .56
                x += w + h * .6
        W, H = im.size; a = W // 2; b = H // 2
        words(60, a - 60, 40, 26); [d.line((50, 100 + i * 62, a - 50, 100 + i * 62), fill=(96, 90, 84), width=2) for i in range(7)]; [d.line((50 + i * (a - 100) / 5, 100, 50 + i * (a - 100) / 5, 100 + 6 * 62), fill=(96, 90, 84), width=2) for i in range(6)]
        for r in range(6):
            for c in range(5): x = 50 + c * (a - 100) / 5; words(x + 8, x + q.uniform(50, 80), 122 + r * 62, 11)
        d.rectangle((a, 0, W, b), fill=(232, 226, 208)); words(a + 130, W - 130, 46, 18); [words(a + 50, W - (50 if i % 6 != 5 else 220), 100 + i * 21, 9) for i in range(18)]
        d.rectangle((0, b, a, H), fill=(206, 212, 202)); [d.line((0, b + 60 + i * 40, a, b + 60 + i * 40), fill=(150, 165, 178), width=1) for i in range(12)]; [d.line([(40 + k * 9, b + 52 + i * 40 - 9 * abs(math.sin(k * 1.7 + i)) * q.uniform(.4, 1.3)) for k in range(int(q.uniform(12, 34)))], fill=(52, 60, 96), width=2) for i in range(11)]
        d.rectangle((a, b, W, H), fill=(214, 184, 120)); words(a + 70, W - 70, b + 50, 34, (120, 40, 34)); [words(a + 70, W - 90, b + 140 + i * 34, 14) for i in range(8)]
        n = np.asarray(im, np.float32) * (1 + ornament.noise(H, W, 3, np.random.default_rng(4), 5)[..., None] * .12); im.paste(Image.fromarray(n.clip(0, 255).astype(np.uint8)))
    return sheet('notices', 1024, 1024, draw)

# ---------- pieces ----------
def box(lo, hi, material, b=.004, along=None, coll='vx', shift=None):
    """The kit's softened block with a single chamfer instead of a double one: this room has some seven hundred."""
    (x, y, z), (X, Y, Z) = lo, hi; e = sorted((X - x, Y - y, Z - z)); b = 0 if b <= .002 or e[0] < .006 and b < .003 else min(b, .45 * e[0])
    if b < 1e-4 or coll == 'lm': o = _box(lo, hi, material, b, along, coll, shift)
    else:
        v, f = [], []; ix = {}
        for i, sx in enumerate((x, X)):
            for j, sy in enumerate((y, Y)):
                for k, sz in enumerate((z, Z)):
                    d = [b * (1 - 2 * q) for q in (i, j, k)]
                    for a in range(3): ix[i, j, k, a] = len(v); c = [sx + d[0], sy + d[1], sz + d[2]]; c[a] = (sx, sy, sz)[a]; v.append(c)
        for a in range(3):
            q, w = [t for t in range(3) if t != a]
            for s in (0, 1):
                g = lambda m, n, ax=a: ix[(*[{a: s, q: m, w: n}[t] for t in range(3)], ax)]; f.append((g(0, 0), g(1, 0), g(1, 1), g(0, 1)))
            for m in (0, 1):   # edges that run along a
                for n in (0, 1): c = lambda t, ax: ix[(*[{a: t, q: m, w: n}[k] for k in range(3)], ax)]; f.append((c(0, q), c(1, q), c(1, w), c(0, w)))
        f += [tuple(ix[i, j, k, a] for a in range(3)) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; o = obj('box', v, f, material, True, coll=coll); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        big = 2 * b * 1.6; me = o.data; nm = [None] * len(me.loops); fl = [p.normal.copy() for p in me.polygons]; own = {}
        for p in me.polygons:
            if p.area > 0 and p.index % 6 < 2 and p.index < 18:
                for i in p.vertices: own[i] = fl[p.index]
        me.normals_split_custom_set([own[me.loops[i].vertex_index] for i in range(len(me.loops))]); boxuv(o, along, shift)
    if e[1] < .062: o['fine'] = min(.5, .6 * e[2])   # always a point in the middle: both ends may be buried in other pieces and dark
    elif e[0] < .062: o['fine'] = min(.20, .6 * e[2])
    return o
_box = kit.box
def tube(pts, r, material, seg=8, coll='vx', closed=False, k=5):
    """Round bar along a smooth curve through pts, built straight as a mesh (from entrance.py)."""
    P = [V(p) for p in pts]; n = len(P); C = []; k = 1 if n == 2 else k
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; o_, e = P[i - 1] if closed or i else a * 2 - b, P[(i + 2) % n] if closed or i + 2 < n else b * 2 - a
        for j in range(k): t = j / k; C.append(.5 * (2 * a + (b - o_) * t + (2 * o_ - 5 * a + 4 * b - e) * t * t + (3 * a - o_ - 3 * b + e) * t ** 3))
    if not closed: C.append(P[-1])
    m = len(C); D = [(C[(i + 1) % m] - C[i - 1]) if closed or 0 < i < m - 1 else (C[1] - C[0] if i == 0 else C[-1] - C[-2]) for i in range(m)]; D = [d.normalized() for d in D]; x = D[0].orthogonal().normalized(); v, f, uv = [], [], []; sz = MATS[material.name][0]; run = R.random()
    for i in range(m):
        x = (x - D[i] * x.dot(D[i])).normalized(); y = D[i].cross(x); v += [C[i] + (x * math.cos(q * math.tau / seg) + y * math.sin(q * math.tau / seg)) * r for q in range(seg)]
    for i in range(m if closed else m - 1):
        j = (i + 1) % m; ln = (C[j] - C[i]).length
        for q in range(seg): z = (q + 1) % seg; f.append((i * seg + q, i * seg + z, j * seg + z, j * seg + q)); c = math.tau * r / seg / sz; uv += [(run, q * c), (run, (q + 1) * c), (run + ln / sz, (q + 1) * c), (run + ln / sz, q * c)]
        run += ln / sz
    if not closed: f += [tuple(range(seg))[::-1], tuple(range((m - 1) * seg, m * seg))]; uv += [(0, 0)] * (2 * seg)
    o = obj('tube', v, f, material, True, uv, coll); o.data.set_sharp_from_angle(angle=rad(50)); o['fine'] = min(1.0 if r < .005 else .3, .6 * max((b - a).length for a, b in zip(P, P[1:])) if n == 2 else 9); return o
def beam(p, q, w, d, material, up=(0, 0, 1), c=0, fine=.6, back=None):
    """Sawn timber from p to q, w across and d along `up`; c breaks the arrises. back: the direction of the wall or roof it is nailed to, where nobody sees it."""
    p, q = V(p), V(q); t = (q - p).normalized(); s = V(up).cross(t).normalized(); u = t.cross(s); a, b = w / 2, d / 2; P = [(-a, -b), (a, -b), (a, b), (-a, b)] if not c else [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]; v = [e + s * x + u * y for e in (p, q) for x, y in P]; f, uv = [], []; sz = MATS[material.name][0]; ln = (q - p).length; r0, r1 = R.random() * 3, R.random() * 3; run = 0
    N = len(P)
    for i in range(N):
        j = (i + 1) % N; e = math.dist(P[i], P[j]); m_ = (P[i][0] + P[j][0]) / 2 / a, (P[i][1] + P[j][1]) / 2 / b; hid = back and (s * (m_[0] if abs(m_[0]) > .8 else 0) + u * (m_[1] if abs(m_[1]) > .8 else 0)).normalized().dot(V(back)) > (.6 if c else .8)
        if hid: run += e; continue
        f.append((i, j, j + N, i + N)); uv += [(r0, r1 + run / sz), (r0, r1 + (run + e) / sz), (r0 + ln / sz, r1 + (run + e) / sz), (r0 + ln / sz, r1 + run / sz)]; run += e
    if not back: f += [tuple(range(N))[::-1], tuple(range(N, 2 * N))]; uv += [(0, 0)] * (2 * N)
    o = obj('beam', v, f, material, False, uv, 'vx'); o['fine'] = min(fine, .6 * ln); return o
def W(side, u, d, z): return {'L': V((-H + d, u, z)), 'R': V((H - d, u, z)), 'B': V((u, L - d, z)), 'F': V((u, -L + d, z))}[side]
def slabw(side, u0, u1, d0, d1, z0, z1, m, b=.004, along=None, coll='vx'):
    p, q = W(side, u0, d0, z0), W(side, u1, d1, z1); return box([min(p[k], q[k]) for k in range(3)], [max(p[k], q[k]) for k in range(3)], m, b, along, coll)
def standing(o, at, n=(0, -1, 0)):
    M_ = Matrix.Translation(at) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for x in (o if isinstance(o, list) else [o]): x.matrix_basis = M_ @ x.matrix_basis
    return o
def roof(x): return EAVE + (RIDGE - EAVE) * (1 - abs(x) / H)
def cot(x, y, turn, made=True, seed=0, cover=None, spare=None, paint_=None):
    """Folding steel cot, 76 x 193 cm. cover: what lies on it, spare: what is folded at its foot. made: taut wool over a white sheet, a spare blanket at the foot. Otherwise stripped: springs, mattress folded back."""
    q = random.Random(seed); o = []; w, l, z = .38, .965, .40; steel = paint_ or globals()['steel']; cover = cover or wool
    for s, h in ((1, .98), (-1, .74)):
        yy = s * l; o.append(tube([(-w, yy, .012), (-w, yy, h * .55), (-w, yy, h - .09), (-w + .025, yy, h - .025), (-w + .09, yy, h), (0, yy, h), (w - .09, yy, h), (w - .025, yy, h - .025), (w, yy, h - .09), (w, yy, h * .55), (w, yy, .012)], .0135, steel, 7, k=1)); o.append(tube([(-w, yy, z + .10), (w, yy, z + .10)], .008, steel, 6)); o += [tube([(k * w * .5, yy, z + .10), (k * w * .5, yy, h - .004)], .006, steel, 6) for k in (-1, 0, 1)]
        for k in (-1, 1): o.append(lathe([(.021, 0), (.020, .014), (.013, .022)], rubber, (k * w, yy, 0), 8))
    for k in (-1, 1): e = k * (w - .018); o += [box((e - .002, -l, z - .036), (e + .002, l, z), steel, 0, 1), box((min(e, e - k * .03), -l, z - .004), (max(e, e - k * .03), l, z), steel, 0, 1)]
    if made:
        o += bedding(0, .75, .77, .38, z + .125, .10, linen, .35, folds=.005, nu=14, nv=4, seed=seed, foot=False, ragged=.004, thick=.045)
        o += bedding(0, -.19, .785, 1.50, z + .137, .185, cover, .42, folds=.0095, nu=18, nv=17, seed=seed + 1, ragged=.012, thick=.05); o += bedding(0, .615, .842, .17, z + .152, .16, linen, .35, folds=.003, nu=20, nv=3, seed=seed + 2, foot=False, ragged=.01, thick=.05)
        o += pillow(q.uniform(-.02, .02), .775, z + .128, .60, .36, .12, linen, q.uniform(-.05, .05), rad(4), seed)
        t = q.uniform(-.05, .05); zz = z + .142
        for i in range(3 if spare else 0): b = box((-.27 + q.uniform(-.006, .006), -.17 + q.uniform(-.006, .006), 0), (.27 + q.uniform(-.006, .006), .17 + q.uniform(-.006, .006), .026), spare, .0125, 0); b['fine'] = .3; o += [move(b, (0, -.68, zz + i * .025), t)]
    else:
        for i in range(9): x_ = -w + .05 + i * (2 * w - .10) / 8; o.append(tube([(x_, -l + .04, z - .012), (x_, 0, z - .032), (x_, l - .04, z - .012)], .0022, steel, 3, k=2))
        for i in range(17): y_ = -l + .06 + i * (2 * l - .12) / 16; o.append(tube([(-w + .03, y_, z - .012), (0, y_, z - .030), (w - .03, y_, z - .012)], .0022, steel, 3, k=2))
        # mattress folded in three towards the head, blankets, sheet and pillow squared on top
        pr = [(.20, .0), (.955, .0), (.965, .05), (.955, .10), (.24, .105), (.215, .115), (.24, .125), (.955, .125), (.965, .17), (.95, .215), (.20, .22), (.165, .20), (.15, .16), (.16, .125), (.165, .11), (.16, .09), (.15, .05), (.165, .012), (.20, .0)]; b = sweep([(-.36, 0, z - .012), (.36, 0, z - .012)], [(-a, c_) for a, c_ in pr], tick, side=-1); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(b.data); bm.free(); boxuv(b, 1); b.data.set_sharp_from_angle(angle=rad(60)); o.append(b); zz = z + .212; t = q.uniform(-.06, .06)
        for i, m_ in enumerate((wool, wool, linen, wool2)): b = box((-.26 + q.uniform(-.008, .008), -.16, 0), (.26 + q.uniform(-.008, .008), .16, .034), m_, .016, 0); b['fine'] = .3; o.append(move(b, (0, .56, zz + i * .033), t + q.uniform(-.03, .03)))
        o += pillow(.01, .56, zz + .130, .52, .33, .11, linen, t, 0, seed)
    return move(o, (x, y, 0), turn)
def pillow(cx, cy, z, w, d, h, material, turn=0, tilt=0, seed=0):
    """tamassee.py's pillow with fewer facets; soft, dented where a head has lain."""
    q = random.Random(seed); a, b = q.random() * 6, q.random() * 6
    def side(s):
        def fn(u, t): x, y = -math.cos(u * math.pi) * .5 + (u - .5), -math.cos(t * math.pi) * .5 + (t - .5); e = max(0, (1 - abs(x) ** 2.6) * (1 - abs(y) ** 2.6)); return x * w / 2 * (1 - .06 * (1 - x * x) * y * y), y * d / 2 * (1 - .07 * (1 - y * y) * x * x), s * h / 2 * e ** .42 * (1 + .05 * math.sin(x * 4 + a) + .06 * math.sin(y * 5 + x * 2 + b) - (.16 * math.exp(-(x * x + y * y) * 4) if s > 0 else 0))
        return grid('pillow', fn, 12, 8 if s > 0 else 3, material, MATS[material.name][0], lambda u, t: (u * w, t * d), flip=s < 0)
    o = [side(1), side(-1)]; M = Matrix.Translation((cx, cy, z + h / 2)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    for q in o: q.matrix_basis = M @ q.matrix_basis
    return o
def locker(x, y, turn, tone=0, paint_=None):
    """Plywood foot locker with pressed-steel corners, lid on top."""
    m_ = paint_ or (olive, olive2)[tone]; w, d, h = .39, .20, .33; o = [box((-w, -d, .022), (w, d, .235), m_, .004, 0), box((-w - .002, -d - .002, .239), (w + .002, d + .002, h), m_, .005, 0)]; o[0]['fine'] = o[1]['fine'] = .11
    for k in (-1, 1):
        o.append(box((k * .30 - .02, -d, 0), (k * .30 + .02, d, .022), m_, .002, 1)); a, b = sorted((k * w, k * (w + .012))); o.append(standing(tube([(-.06, 0, 0), (-.05, .024, 0), (.05, .024, 0), (.06, 0, 0)], .005, leather, 5, k=1), (k * (w + .002), 0, .165), (0, 0, 1))); o[-1].matrix_basis = Matrix.Translation((k * (w + .002), 0, .165)) @ Matrix.Rotation(rad(-90) * k, 4, 'Z')
        for e in (-1, 1):
            for z0, z1 in ((.022, .075), (.285, h)): o.append(box((k * (w + .004) - .022 * (k > 0) - .0 * (k < 0), e * (d + .004) - .022 * (e > 0), z0 - .002), (k * (w + .004) + .022 * (k < 0), e * (d + .004) + .022 * (e < 0), z1 + .003), hard, 0))
    o += [box((-.022, -d - .008, .205), (.022, -d, .275), hard, .002), box((-.012, -d - .014, .212), (.012, -d - .006, .232), hard, .002)] + [box((k * .22 - .012, -d - .005, .222), (k * .22 + .012, -d, .262), hard, .002) for k in (-1, 1)]; return move(o, (x, y, 0), turn)
def dome_lamp(x, y, z, top, watts=70):
    """Barracks light: enamelled steel shade, green outside and white inside, on a cloth-covered cord."""
    lathe([(.178, 0), (.181, .006), (.150, .036), (.105, .066), (.062, .088), (.036, .102), (.033, .150), (.024, .160), (0, .162)], enamel, (x, y, z), 17); lathe([(0, .096), (.034, .095), (.060, .084), (.103, .062), (.148, .032), (.176, .003), (.178, 0)], white, (x, y, z), 17)
    lathe([(.0, .036), (.012, .037), (.024, .046), (.030, .062), (.028, .078), (.018, .092), (.013, .10)][::1], bulb, (x, y, z - .024), 9); tube([(x, y, z + .16), (x + .004, y + .002, (z + top) / 2), (x, y, top)], .0036, rubber, 6, k=2); lathe([(0, -.03), (.022, -.028), (.034, -.012), (.036, 0), (0, 0)], china, (x, y, top), 18); lamp((x, y, z - .012), watts, (1, .70, .40), .03)
def shelf(side, u0, u1, z=1.78):
    """Plank shelf on the studs with a rod for coat hangers under it."""
    slabw(side, u0, u1, .092, .36, z, z + .022, pine2, .003, 1 if side in 'LR' else 0); slabw(side, u0, u1, .092, .112, z - .07, z, pine2, .003)
    for u in (u0 + .10, u1 - .10): beam(W(side, u, .105, z - .20), W(side, u, .32, z - .008), .034, .02, pine2, up=(0, 1, 0) if side in 'BF' else (0, 0, 1)); tube([W(side, u, .26, z), W(side, u, .26, z - .07)], .004, zinc, 6)
    tube([W(side, u0 + .04, .26, z - .07), W(side, u1 - .04, .26, z - .07)], .011, zinc, 8)
def hung(side, u, z, m_, long=.72, seed=1, wide=.205):
    """A shirt or jacket on a wire hanger over the shelf rod, shoulders square to the wall, sleeves hanging free."""
    q = random.Random(seed); ph = [q.random() * 6 for _ in range(5)]; o = []; at = W(side, u, .27, z); nz, na = 8, 14; size = MATS[m_.name][0]
    def fn(i, t):
        a = i * math.tau; sh = min(1, t / .10); w = .045 + (wide - .045) * math.sin(sh * math.pi / 2) ** .75 + .018 * t; d = (.020 + .026 * min(1, t / .22) + .010 * t) * (1 + .28 * t * math.sin(3 * a + ph[0]) + .20 * t * math.sin(7 * a + ph[1] + t)); x = w * math.copysign(abs(math.cos(a)) ** .85, math.cos(a)); drop = .055 * (abs(x) / wide) ** 1.2 * (1 - t) + .008 * math.sin(2 * a + ph[2]) * t; return x + .008 * math.sin(t * 4 + ph[3]) * t, d * math.sin(a), -.045 - long * t - drop
    o.append(grid('shirt', fn, na, nz, m_, size, lambda a, t: (a * .9, t * long), flip=True))
    # a turned-down collar with points at the front, buttons down the placket
    def collar(i, t): a = math.pi / 2 + rad(16) + i * rad(328); f = math.exp(-((min(i, 1 - i)) / .13) ** 2); k, z_ = ((.040, -.060), (.047, -.022), (.068 + .012 * f, -.058 - .034 * f))[round(t * 2)]; return k * math.cos(a), k * .72 * math.sin(a), z_
    o.append(grid('collar', collar, 12, 2, m_, size, lambda a, t: (a * .3, t * .08))); b = []
    for k in range(5): x, y, zz = fn(.25, .10 + k * .19); b += [(x + e * .0055, y + .003, zz + g) for e, g in ((-1, -.0055), (1, -.0055), (1, .0055), (-1, .0055))]
    o.append(boxuv(obj('buttons', b, [(k * 4 + 3, k * 4 + 2, k * 4 + 1, k * 4) for k in range(5)], white if m_.name in ('dark serge', 'work denim') else leather, coll='vx')))
    for s in (-1, 1):
        ln = min(.56, long * .8)
        def sl(a, t, s=s): c = s * (wide - .012 + .034 * math.sin(t * 1.9)), .012 * math.sin(t * 3 + ph[4] + s), -.105 - ln * t; a *= math.tau; rx, ry = .030 * (1 - .15 * t), .050 * (1 - .22 * t) * (1 + .06 * math.sin(t * 14 + ph[0])); return c[0] + rx * math.cos(a), c[1] + ry * math.sin(a), c[2] + .035 * (1 - t) ** 3 * (1 - s * math.cos(a)) * .5
        o.append(grid('sleeve', sl, 7, 4, m_, size, lambda a, t: (a * .3, t * ln), flip=True)); o.append(lathe([(.0, 0), (.036, 0)], m_, (s * (wide - .012 + .034 * math.sin(1.9)), 0, -.105 - ln + .004), 5))
    o.append(tube([(0, 0, -.035), (0, 0, .0), (.004, .012, .022), (0, .002, .032), (0, -.012, .020), (0, -.014, .006)], .0016, zinc, 3, k=1)); return move(o, tuple(at), {'L': 0, 'R': math.pi, 'B': rad(-90), 'F': rad(90)}[side] + q.uniform(-.16, .16))
def shoes(x, y, turn, m_, sole):
    """A pair of plain oxfords set under a cot."""
    o = []
    for s in (-1, 1):
        wd = lambda t: .047 * (.72 + .28 * math.cos((t - .68) * 4.4)) * min(1, (1 - (2 * t - 1) ** 8)) ** .5 + .002; ht = lambda t: float(np.interp(t, (0, .06, .30, .42, .60, .85, .96, 1), (.050, .078, .082, .080, .060, .046, .034, .012)))
        a = [grid('upper', lambda u, t: (wd(t) * math.cos(u * math.pi) * (1 if u in (0, 1) else 1.02), (t - .5) * .285, .022 + ht(t) * max(0, math.sin(u * math.pi)) ** .62), 8, 9, m_, .3, flip=True), grid('sole', lambda u, t: ((wd(t) + .004) * (2 * u - 1), (t - .5) * .293, .0225), 2, 8, sole, .3)]
        rim = [((wd(t) + .004) * k, (t - .5) * .293) for k, ts in ((1, range(9)), (-1, range(8, -1, -1))) for t in [q / 8 for q in ts]]; n = len(rim); a.append(obj('welt', [(p[0], p[1], z) for z in (0, .023) for p in rim], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], sole, coll='vx')); boxuv(a[-1]); a.append(standing(lathe([(.0, 0), (.026, 0)], sole, seg=12), (0, -.080, .1048), (0, .10, 1))); a[-1].matrix_basis = a[-1].matrix_basis @ Matrix.Diagonal((1, 1.6, 1, 1))
        o += move(a, (s * .058, .012 * s, 0), s * -.07)
    return move(o, (x, y, 0), turn)
def towel(x, y, z, turn, m_, w=.34, drop=.36):
    """A towel over the head rail of a cot."""
    def fn(u, t): q = (t - .5) * 2; e = abs(q); a = min(e * drop, .02) / .02 * math.pi / 2; return (u - .5) * w * (1 - .05 * e), math.copysign(.017 * math.sin(a) + .010 * e * math.sin(u * 13 + q * 2), q), .017 * math.cos(a) - max(0, e * drop - .02) * (1 if q > 0 else .8)
    return move([grid('towel', fn, 10, 12, m_, .35, lambda u, t: (u * w, t * drop * 2))], (x, y, z), turn)
def suitcase(x, y, z, turn, k=1, tint=None, tag=''):
    """One of the two cases in the scanned set."""
    c = scan('vintage_suitcase', (0, 0, 0), 0, 1, 3600, tint=tint, tag=tag); far = [q for q in c if max((q.matrix_basis @ v.co).x for v in q.data.vertices) < 0]; [bpy.data.objects.remove(q) for q in far]; c = [q for q in c if q not in far]; return move(c, (x, y, z), turn, k, (.455, 0, 0))
def chair(x, y, turn): c = scan('painted_wooden_chair_02', (x, y, 0), turn, .80, None, tint=(.66, .33, .17)); [q.__setitem__('fine', .28) for q in c]; solid(x - .22, y - .22, x + .22, y + .22)
def pchip(X, Y, x):
    """Smooth curve through stations that never overshoots."""
    X, Y = np.asarray(X, float), np.asarray(Y, float); h = np.diff(X); s = np.diff(Y) / h; d = np.zeros(len(X)); d[0], d[-1] = s[0], s[-1]
    for i in range(1, len(X) - 1):
        if s[i - 1] * s[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; d[i] = (a + b) / (a / s[i - 1] + b / s[i])
    x = float(np.clip(x, X[0], X[-1])); i = min(int(np.searchsorted(X, x, 'right')) - 1, len(h) - 1); t = (x - X[i]) / h[i]; return float((1 + 2 * t) * (1 - t) ** 2 * Y[i] + t * (1 - t) ** 2 * h[i] * d[i] + t * t * (3 - 2 * t) * Y[i + 1] + t * t * (t - 1) * h[i] * d[i + 1])

# ---------- the aircraft ----------
def bomber(at, turn, bank, pitch, k=1 / 7):
    """North American B-25J from its published measurements (span 20.6 m, length 16.1 m, propellers 3.84 m), lofted section by section at full size and scaled by k.
    Nose at x=0, tail at x=16.1, y to the left wing, z up from the wing root."""
    o = []; alu, low, od, per, frame_, black, red_, inside = bm_['alu'], bm_['low'], bm_['olive'], bm_['glass'], bm_['frame'], bm_['black'], bm_['yellow'], bm_['inside']; S = MATS[alu.name][0] / k * 1.0
    def loft(rings, uvx, m_, mats=None, closed=True, smooth=40):
        n = len(rings[0]); v = [p for r in rings for p in r]; f, uv, mi = [], [], []; per_ = [[0] for _ in rings]
        for i, r in enumerate(rings): [per_[i].append(per_[i][-1] + math.dist(r[j], r[(j + 1) % n])) for j in range(n)]
        for i in range(len(rings) - 1):
            for j in range(n if closed else n - 1):
                j2 = (j + 1) % n; f.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j2, i * n + j2)); uv += [(uvx[i] / S, per_[i][j] / S), (uvx[i + 1] / S, per_[i + 1][j] / S), (uvx[i + 1] / S, per_[i + 1][j + 1] / S), (uvx[i] / S, per_[i][j + 1] / S)]; mi.append(mats(i, j) if mats else 0)
        ms = m_ if isinstance(m_, list) else [m_]; a = obj('skin', v, f, ms[0], True, uv, 'vx'); [a.data.materials.append(x) for x in ms[1:]]; a.data.polygons.foreach_set('material_index', mi); bm = bmesh.new(); bm.from_mesh(a.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(a.data); bm.free(); a.data.set_sharp_from_angle(angle=rad(smooth)); o.append(a); return a
    #      station  top    bottom  half width  height of the widest line, squareness
    F = np.array([(0.00, -.28, -.34, .02, -.31, 2.0), (.10, -.02, -.60, .27, -.31, 2.0), (.30, .14, -.76, .43, -.31, 2.05), (.70, .32, -.90, .57, -.30, 2.15), (1.30, .47, -.98, .67, -.28, 2.35), (2.10, .60, -1.03, .71, -.22, 2.6), (2.35, .66, -1.04, .715, -.2, 2.6), (3.05, 1.12, -1.05, .72, -.14, 2.5), (3.60, 1.20, -1.06, .72, -.10, 2.5), (4.6, 1.19, -1.06, .72, -.06, 2.7), (6.5, 1.14, -1.05, .72, 0, 2.9), (8.6, 1.08, -1.02, .72, 0, 2.9), (10.0, 1.03, -.92, .70, .05, 2.8), (12.0, .97, -.62, .60, .2, 2.6), (14.0, .92, -.22, .44, .38, 2.4), (15.2, .92, .04, .34, .50, 2.2), (15.75, .84, .16, .29, .50, 2.1), (16.05, .66, .32, .16, .49, 2.0), (16.13, .50, .46, .02, .48, 2.0)])
    def P(x, a):
        t, b, w, m_, n = (pchip(F[:, 0], F[:, i], x) for i in range(1, 6)); c, s = math.cos(a), math.sin(a); c, s = math.copysign(abs(c) ** (2 / n), c), math.copysign(abs(s) ** (2 / n), s); return (x, w * c, m_ + (t - m_ if s > 0 else m_ - b) * s)
    xs = [0, .03, .10, .20, .34, .52, .74, 1.0, 1.3, 1.36, 1.7, 2.1, 2.35, 2.55, 2.8, 3.05, 3.3, 3.62, 3.9, 4.4, 4.9, 5.5, 6.1, 6.7, 7.3, 7.9, 8.6, 9.3, 10.0, 10.7, 11.4, 12.0, 12.7, 13.4, 14.0, 14.6, 15.0, 15.2, 15.5, 15.75, 15.95, 16.05, 16.13]; N = 32; A = [math.tau * (j + .5) / N for j in range(N)]
    def fm(i, j):
        x = (xs[i] + xs[i + 1]) / 2; s = math.degrees(A[j] + math.pi / N) % 360; up = abs(s - 90)
        if x < 1.33 and not (x > .5 and 235 < s < 305): return 1
        if 2.35 < x < 3.05 and up < 62: return 1
        if 3.05 < x < 3.62 and 28 < up < 62: return 1
        if 15.2 < x < 15.95 and up < 75: return 1
        if 1.33 < x < 2.35 and up < 42 or 3.05 < x < 3.9 and up <= 28: return 2
        return 3 if 180 + 14 * math.sin(x * 1.7) - 6 * math.sin(x * 4.1) < s < 360 - 14 * math.sin(x * 1.7) + 6 * math.sin(x * 4.1) else 0
    def part(a, keep):
        bm = bmesh.new(); bm.from_mesh(a.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index == 1) != keep], context='FACES'); bm.to_mesh(a.data); bm.free()
    hull = loft([[P(x, a) for a in A] for x in xs], xs, [alu, per, od, low], fm); panes = hull.copy(); panes.data = hull.data.copy(); bpy.context.scene.collection.objects.link(panes); part(hull, False); part(panes, True); panes['bake'] = 'glass'; o.append(panes)
    # what the glass lets one see: painted walls, bulkheads, seats, instrument panel, control columns
    def liner(x0, x1, d0, d1, n=9, k=.965):
        X_ = [x0 + (x1 - x0) * i / 5 for i in range(6)]; c = lambda x, d: tuple(V((x, 0, -.05)) + (V(P(x, rad(d))) - V((x, 0, -.05))) * k); loft([[c(x, d0 + (d1 - d0) * j / (n - 1)) for j in range(n)] for x in X_], X_, inside, closed=False)
    def bulkhead(x, m_=inside, k=.97, lo=-1e9, hi=1e9): v = [V((x, 0, -.05)) + (V(P(x, a)) - V((x, 0, -.05))) * k for a in A]; q = obj('bulkhead', [(p.x, p.y, min(hi, max(lo, p.z))) for p in v], [tuple(range(N))], m_, coll='vx'); o.append(boxuv(q))
    liner(.5, 1.36, 232, 308); bulkhead(1.36); liner(2.36, 3.64, 176, 364, 13); bulkhead(2.37, hi=.62); bulkhead(3.66, hi=1.10); liner(15.2, 15.95, 165, 375, 9)
    o.append(box((.62, -.34, -.70), (1.34, .34, -.66), inside, 0)); o += [box((.98, -.16, -.66), (1.26, .16, -.46), leather, .03), box((.62, -.05, -.62), (.86, .10, -.36), black, .02), tube([(.72, .02, -.36), (.70, .02, -.18)], .03, black, 6)]
    o.append(box((2.38, -.62, .10), (3.64, .62, .14), inside, 0)); o.append(box((2.40, -.60, .48), (2.50, .60, .74), black, .03))
    for s in (-1, 1): o += [box((3.05, s * .33 - .20, .20), (3.42, s * .33 + .20, .34), leather, .04), box((3.40, s * .33 - .20, .28), (3.50, s * .33 + .20, .92), leather, .04), tube([(2.74, s * .33, .14), (2.70, s * .33, .54)], .022, black, 6), tube([(2.71, s * .33 - .13, .66), (2.71, s * .33 - .11, .54), (2.71, s * .33 + .11, .54), (2.71, s * .33 + .13, .66)], .020, black, 6, k=2)]
    def rib(pts, r=.022, m_=None, cl=False): o.append(tube(pts, r, m_ or frame_, 6, closed=cl, k=1))
    for x in (.20, .52, 1.0, 1.34): rib([P(x, a) for a in A], cl=True)
    for d in (0, 45, 90, 135, 180, 225, 315): rib([P(x, rad(d)) for x in xs[1:9]])
    for d in (28, 62, 90, 118, 152): rib([P(x, rad(d)) for x in (2.35, 2.55, 2.8, 3.05)] + ([P(x, rad(d)) for x in (3.3, 3.62)] if d != 90 else []))
    for x in (2.35, 3.05, 3.62): rib([P(x, rad(a)) for a in range(28, 153, 8)])
    for x in (15.2, 15.6, 15.95): rib([P(x, rad(a)) for a in range(15, 166, 10)])
    for d in (15, 50, 90, 130, 165): rib([P(x, rad(d)) for x in (15.2, 15.5, 15.75, 15.95)])
    # turret, waist windows, guns, aerial
    o.append(standing(lathe([(.50, 0), (.50, .06), (.47, .20), (.40, .36), (.28, .48), (.14, .545), (0, .56)], per, seg=24), (5.05, 0, 1.13), (0, 0, 1))); o[-1]['bake'] = 'glass'; o += [box((4.72, s * .15 - .06, 1.30), (5.25, s * .15 + .06, 1.46), black, .02) for s in (-1, 1)] + [box((5.02, -.12, 1.14), (5.30, .12, 1.34), leather, .03), standing(lathe([(0, 0), (.47, 0)], inside, seg=20), (5.05, 0, 1.145), (0, 0, 1))]; o.append(standing(lathe([(.53, -.06), (.53, .04), (.505, .05)], alu, seg=24), (5.05, 0, 1.13), (0, 0, 1))); rib([(5.05 + .50 * math.cos(a), 0, 1.13 + .56 * math.sin(a)) for a in [rad(q) for q in range(0, 181, 15)]], .02)
    for s in (-1, 1): rib([(4.75, s * .15, 1.40), (3.55, s * .15, 1.47)], .028, black); rib([(15.9, s * .09, .50), (16.75, s * .09, .48)], .025, black)
    rib([(.12, 0, -.40), (-.55, 0, -.43)], .026, black); rib([(.35, -.22, -.05), (-.25, -.22, -.05)], .022, black)
    for s in (-1, 1):
        for z in (-.38, -.62): rib([(2.0, s * .72, z), (1.05, s * .76, z)], .03, black); o.append(standing(lathe([(.02, .75), (.085, .65), (.095, .3), (.08, 0), (0, 0)], alu, seg=10), (2.35, s * .70, z), (-1, 0, 0)))
        a0, a1 = 8, 40; c = [(10.0, a0), (10.0, a1), (11.15, a1 + 2), (11.15, a0 + 2)]; pr = lambda x, d, off=.012: V(P(x, rad(d if s > 0 else 180 - d))) + V((0, s * off, 0)); q = [pr(*c_) for c_ in c]; w_ = obj('waist', q, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], bm_['dark'], coll='vx'); boxuv(w_); o.append(w_); rib(q, .022, cl=True); g = pr(10.5, 25, .0); rib([g, g + V((-.55, s * .75, -.05))], .025, black)
        # star and bars on the rear fuselage
        gx, gz = 6, 6; u0, u1, zc, hh = 11.55, 13.15, .28, .425; v = []
        for j in range(gz + 1):
            for i in range(gx + 1):
                x = u0 + (u1 - u0) * i / gx; z = zc - hh + 2 * hh * j / gz + .06 * (x - 12.3) / .8; lo, hi = rad(-89), rad(89)
                for _ in range(30): mid = (lo + hi) / 2; lo, hi = (mid, hi) if P(x, mid)[2] < z else (lo, mid)
                p = P(x, lo); v.append((x, s * (p[1] + .010), z))
        f = [(j * (gx + 1) + i, j * (gx + 1) + i + 1, (j + 1) * (gx + 1) + i + 1, (j + 1) * (gx + 1) + i) for j in range(gz) for i in range(gx)]; uv = [((c_ % (gx + 1)) / gx, (c_ // (gx + 1)) / gz) for q_ in f for c_ in (q_ if s < 0 else q_[::-1])]; o.append(obj('star', v, f if s < 0 else [q_[::-1] for q_ in f], bm_['star'], True, uv, 'vx'))
    # wing: level outer panels on a raised centre section, the shallow gull of the B-25
    def foil(le, ch, y, z, t, n=11, camber=.02, lift=0):
        up, lo = [], []
        for i in range(n + 1): u = .5 * (1 - math.cos(math.pi * i / n)); th = 5 * t * (.2969 * math.sqrt(u) - .1260 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4); cb = camber * 4 * u * (1 - u); up.append((le + u * ch, y, z + (cb + th) * ch - u * ch * lift)); lo.append((le + u * ch, y, z + (cb - th) * ch - u * ch * lift))
        return up[::-1] + lo[1:-1]
    G = [(0, 5.00, 3.95, .14, .17), (.72, 5.02, 3.85, .16, .17), (1.7, 5.08, 3.62, .25, .168), (2.95, 5.16, 3.35, .37, .165), (3.75, 5.24, 3.17, .42, .16), (5.5, 5.42, 2.74, .415, .15), (7.5, 5.62, 2.25, .41, .135), (9.2, 5.80, 1.83, .405, .12), (9.85, 5.90, 1.62, .405, .115), (10.12, 6.02, 1.38, .405, .105), (10.26, 6.20, 1.02, .405, .09), (10.31, 6.45, .5, .405, .06)]
    zw = lambda y: pchip([g[0] for g in G], [g[3] for g in G], y)
    for s in (-1, 1):
        loft([foil(le, c_, s * y, z, t, lift=.05) for y, le, c_, z, t in G], [g[0] for g in G], [alu, low], lambda i, j: int(11 <= j < 22), smooth=50)
        for y0, y1 in ((4.1, 6.6), (6.7, 9.6)):   # hinge line of flap and aileron
            q = []; 
            for y in (y0, (y0 + y1) / 2, y1): le, c_, z, t = (pchip([g[0] for g in G], [g[i] for g in G], y) for i in (1, 2, 3, 4)); q.append((le + .76 * c_, s * y, z + .040 * c_ + .012 - .76 * c_ * .05 + (.02 * .73 * c_)))
            rib(q, .012, black)
        # nacelle, running back past the trailing edge
        yc = s * 2.95; zc = .20; prof = [(4.95, .655, zc), (5.3, .665, zc), (6.2, .66, zc - .02), (7.2, .60, zc - .03), (8.2, .50, zc + .02), (9.2, .36, zc + .08), (10.0, .20, zc + .13), (10.45, .08, zc + .15), (10.55, .01, zc + .15)]; X_ = [4.95, 5.3, 5.8, 6.4, 7.0, 7.6, 8.2, 8.8, 9.4, 10.0, 10.3, 10.45, 10.55]
        loft([[(x, yc + pchip([p[0] for p in prof], [p[1] for p in prof], x) * math.cos(a) * .94, pchip([p[0] for p in prof], [p[2] for p in prof], x) + pchip([p[0] for p in prof], [p[1] for p in prof], x) * math.sin(a)) for a in [math.tau * j / 18 for j in range(18)]] for x in X_], X_, [alu, low], lambda i, j: int(10 <= j < 17))
        # cowling with its open mouth, cowl flaps, exhaust collector, air scoop, two rows of cylinders
        ax = lambda ob: standing(ob, (0, yc, zc), (-1, 0, 0)); o.append(ax(lathe([(.66, -4.98), (.735, -5.02), (.755, -4.75), (.77, -4.45), (.765, -4.1), (.735, -3.86), (.68, -3.74), (.62, -3.70), (.575, -3.73), (.565, -3.85), (.60, -4.15), (.62, -4.7)], alu, seg=30))); o.append(ax(lathe([(.735, -4.80), (.785, -5.03), (.775, -5.04), (.70, -4.95)], alu, seg=30)))
        o.append(ax(lathe([(.62, -4.42), (0, -4.42)][::-1], black, seg=24))); o[-1].data.flip_normals() if o[-1].matrix_basis.to_3x3() @ o[-1].data.polygons[0].normal @ V((1, 0, 0)) > 0 else None
        o.append(ax(lathe([(.30, -4.40), (.30, -4.12), (.26, -4.02), (.17, -3.93), (.10, -3.88), (.085, -3.70), (0, -3.70)], bm_['case'], seg=20)))
        for i in range(14):
            a = math.tau * i / 14; x_ = 4.10 if i % 2 else 4.28; d = V((0, math.cos(a), math.sin(a))); c = lathe([(.078, .30), (.10, .35), (.10, .50), (.07, .54)], bm_['case'], seg=7); c.matrix_basis = Matrix.Translation((x_, yc, zc)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.append(c); o.append(tube([(x_ - .12, yc + d.y * .28, zc + d.z * .28), (x_ - .13, yc + d.y * .50, zc + d.z * .50)], .014, zinc, 5))
        b = [(4.25, zc + .72), (4.32, zc + .92), (4.7, zc + .97), (5.3, zc + .93), (5.75, zc + .70)]; loft([[(x, yc + .19 * math.cos(a) * math.sin(math.pi * min(1, max(.25, (i + 1.2) / 3))), zc + .66 + (z - zc - .66) * max(0, math.sin(a)) ** .6) for a in [math.pi * j / 10 for j in range(11)]] for i, (x, z) in enumerate(b)], [q[0] for q in b], alu, closed=False); o.append(standing(lathe([(0, 0), (.13, 0)], black, seg=14), (4.27, yc, zc + .80), (-1, 0, 0)))
        o.append(tube([(4.95, yc + s * .70, zc - .06), (5.25, yc + s * .80, zc - .08), (5.55, yc + s * .84, zc - .08)], .085, bm_['burnt'], 8))
        # main wheel doors
        # propeller: three broad blades with yellow tips
        px = 3.52; blades = [standing(lathe([(0, .24), (.05, .23), (.09, .16), (.10, .04), (.13, 0), (.13, -.10), (.08, -.14), (0, -.14)], bm_['case'], seg=16), (px, yc, zc), (-1, 0, 0))]
        for i in range(3):
            a0 = math.tau * i / 3 + (.35 if s > 0 else 1.0); rr = [(.10, .06, .055, 80), (.32, .07, .055, 62), (.55, .15, .040, 50), (.85, .185, .028, 40), (1.2, .19, .020, 31), (1.5, .175, .015, 26), (1.72, .155, .012, 23), (1.73, .155, .012, 23), (1.87, .11, .008, 21), (1.915, .04, .004, 20)]; e_ = V((0, math.cos(a0), math.sin(a0))); tv = V((0, -math.sin(a0), math.cos(a0))); rings = []
            for r, hw, th, tw in rr: tw = rad(tw); u = tv * math.cos(tw) + V((1, 0, 0)) * math.sin(tw); w_ = e_.cross(u); rings.append([V((px, yc, zc)) + e_ * r + u * hw * math.cos(q) + w_ * th * math.sin(q) for q in [math.tau * j / 10 for j in range(10)]])
            blades.append(loft(rings, [q[0] for q in rr], [black, red_], lambda i, j: int(i >= 7))); o.pop()
        for q in blades: q['prop'] = 1 if s < 0 else 2
        o.extend(blades)
        # star and bars: top of the left wing, underside of the right, and wingtip light
        top = s > 0; yy0, yy1, x0, hw = 6.2, 8.6, 6.42, .64; v = []; n1, n2 = 6, 3
        for j in range(n2 + 1):
            for i in range(n1 + 1):
                y = yy0 + (yy1 - yy0) * i / n1; x = x0 + hw * (1 - 2 * j / n2) + .06 * (y - 7.4); le, c_, z, t = (pchip([g[0] for g in G], [g[q] for g in G], y) for q in (1, 2, 3, 4)); u = (x - le) / c_; th = 5 * t * (.2969 * math.sqrt(u) - .1260 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4); cb = .02 * 4 * u * (1 - u); v.append((x, s * y, z + (cb + (th if top else -th)) * c_ - u * c_ * .05 + (.012 if top else -.012)))
        f = [(j * (n1 + 1) + i, j * (n1 + 1) + i + 1, (j + 1) * (n1 + 1) + i + 1, (j + 1) * (n1 + 1) + i) for j in range(n2) for i in range(n1)]; a = obj('star', v, f, bm_['star'], True, [((c_ % (n1 + 1)) / n1, (c_ // (n1 + 1)) / n2) for q_ in f for c_ in q_], 'vx'); o.append(a)
        if (a.data.polygons[0].normal.z > 0) != top: a.data.flip_normals()
        # tailplane and the twin fins
    tz = .86; T_ = [(0, 13.55, 1.95), (.5, 13.60, 1.90), (3.32, 13.85, 1.62)]; tf = [foil(le, c_, y, tz, .10, 8, 0) for y, le, c_ in [(-y, a, b) for y, a, b in T_[::-1]] + T_[1:]]; loft(tf, [g[0][1] for g in tf], [alu, low], lambda i, j: int(8 <= j < 16), smooth=50); rib([(14.90, -3.2, tz + .065), (14.90, 3.2, tz + .065)], .012, black)
    for s in (-1, 1):
        fin = [(-.62, 13.75, 1.05), (-.60, 13.55, 1.45), (-.50, 13.42, 1.85), (-.15, 13.32, 2.22), (.40, 13.36, 2.28), (1.00, 13.52, 2.12), (1.55, 13.76, 1.80), (1.75, 13.92, 1.50), (1.82, 14.10, 1.10)]; r = [[(p[0], s * 3.36 + (p[2] - tz * 1.0), z + tz - .55) for p in foil(le, c_, 0, tz, .085, 8, 0)] for z, le, c_ in fin]; r = [[(x, y, z) for x, y, z in q] for q in r]
        def cap(q): c = V((sum(p[0] for p in q) / len(q), s * 3.36, q[0][2])); return [tuple(V(p).lerp(c, .55) + V((0, 0, (.03 if q is r[-1] else -.03)))) for p in q]
        loft([cap(r[0])] + r + [cap(r[-1])], [0] + [q[0] for q in fin] + [2], alu, smooth=60); [rib([(14.55, s * 3.36 + e * .075, tz - 1.0), (14.62, s * 3.36 + e * .075, tz + .9)], .012, black) for e in (-1, 1)]
    # scale, bank, hang
    M_ = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(bank, 4, 'X') @ Matrix.Scale(k, 4) @ Matrix.Translation((-6.9, 0, -.2))
    for q in o: q.matrix_basis = M_ @ q.matrix_basis
    for q in o:
        q['fine'] = .08
        if q.get('prop'): i = q['prop']; q['move'] = f'propeller{i}'; q['pivot'] = tuple(M_ @ V((3.52, -2.95 if i == 1 else 2.95, .20)))
    ax_ = (M_.to_3x3() @ V((-1, 0, 0))).normalized(); room['move'] = {f'propeller{i}': {'axis': three(ax_), 'speed': 1.5} for i in (1, 2)}; return M_

# ---------- the model of the camp ----------
def camp(cx, cy, z, turn):
    """A tabletop model of a typical cantonment of about 1943: rows of barracks, a mess hall, a chapel, a water tower, a hangar beside its apron, pines. Boxwood and card."""
    o = []; q = random.Random(4); w, l = .60, 1.05; cream, roofm, dark, road, turf, tarmac = cm_['wall'], cm_['roof'], cm_['pane'], cm_['road'], cm_['turf'], cm_['tarmac']; roofs = (cm_['roof'], cm_['roof2'], cm_['roof3'])
    o.append(box((-w, -l, -.045), (w, l, 0), pine2, .003, 1)); [o.append(box(a, b, pine, .003)) for a, b in (((-w - .022, -l - .022, -.06), (-w, l + .022, .014)), ((w, -l - .022, -.06), (w + .022, l + .022, .014)), ((-w, -l - .022, -.06), (w, -l, .014)), ((-w, l, -.06), (w, l + .022, .014)))]
    def flat(x0, y0, x1, y1, h, m_): a = obj('ground', [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [(0, 1, 2, 3)], m_, coll='vx'); a['fine'] = .11; o.append(boxuv(a, 1)); return a
    flat(-w, -l, w, l, .0010, turf); flat(-.055, -l, .055, .40, .0020, road); flat(-w, .40, w, .47, .0021, road); flat(-w, .60, w, .98, .0020, tarmac); flat(-w, .70, w, .705, .0026, cream)
    for y in (-.72, -.36, 0): flat(-w + .06, y - .012, w - .06, y + .012, .0024, road)
    def house(x, y, a, b, h, rise, t=0, win=9, m_=None, stack=True, top=None):
        """Long side along y before turning."""
        p = [box((-a, -b, 0), (a, b, h), m_ or cream, 0, 1)]; e = .006; ov = .008; v = [(-a - ov, -b - ov, h - .003), (0, -b - ov, h + rise), (a + ov, -b - ov, h - .003), (-a - ov, b + ov, h - .003), (0, b + ov, h + rise), (a + ov, b + ov, h - .003)]; g = obj('roof', v + [(x_, y_, z_ + .004) for x_, y_, z_ in v], [(0, 1, 4, 3), (1, 2, 5, 4), (6, 9, 10, 7), (7, 10, 11, 8), (0, 6, 7, 1), (1, 7, 8, 2), (3, 4, 10, 9), (4, 5, 11, 10), (0, 3, 9, 6), (2, 8, 11, 5)], top or roofs[q.choice((0, 0, 1, 1, 2))], coll='vx'); bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(g.data); bm.free(); p.append(boxuv(g, 1))
        for s in (-1, 1):
            g = obj('gable', [(-a, s * b, h - .001), (a, s * b, h - .001), (0, s * b, h + rise - .002)], [(0, 1, 2) if s < 0 else (2, 1, 0)], m_ or cream, coll='vx'); p.append(boxuv(g, 0)); d = obj('door', [(-.007, s * (b + .0006), .001), (.007, s * (b + .0006), .001), (.007, s * (b + .0006), .026), (-.007, s * (b + .0006), .026)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], dark, coll='vx'); p.append(boxuv(d))
            vv, ff = [], []
            for i in range(win): y_ = -b + (i + .5) * 2 * b / win; k_ = len(vv); xx = s * (a + .0006); vv += [(xx, y_ - .0045, h * .38), (xx, y_ + .0045, h * .38), (xx, y_ + .0045, h * .74), (xx, y_ - .0045, h * .74)]; ff.append((k_, k_ + 1, k_ + 2, k_ + 3) if s > 0 else (k_ + 3, k_ + 2, k_ + 1, k_))
            p.append(boxuv(obj('panes', vv, ff, dark, coll='vx')))
        for s in (-1, 1): p += [box((-.010, min(s * b, s * (b + .010)), 0), (.010, max(s * b, s * (b + .010)), .0035), pine2, 0, 0), box((-.012, min(s * b, s * (b + .013)), .030), (.012, max(s * b, s * (b + .013)), .0315), roofm, 0, 0)]
        if stack: p += [tube([(a + .0015, y_, 0), (a + .0015, y_, h)], .0012, zinc, 3) for y_ in (-b + .004, b - .004)]
        if stack: p += [tube([(a * .3, y_, h + rise * .5), (a * .3, y_, h + rise + .018)], .0022, black_, 4) for y_ in (-b * .5, b * .5)]
        for c in p: c['fine'] = .2
        o.extend(move(p, (x, y, .001), t)); return p
    for row, y in enumerate((-.90, -.54, -.18, .19)):
        for i in range(4):
            for s in (-1, 1): x = s * (.125 + i * .125); house(x + q.uniform(-.002, .002), y + q.uniform(-.003, .003), .030, .125, .036, .017, q.uniform(-.015, .015)) if not (row == 3 and i > 1) else None
    house(-.44, .20, .055, .15, .042, .024, 0, 11); house(.40, .28, .036, .078, .046, .036, 0, 5, cm_['white'], False)   # mess hall, chapel
    o += move([box((-.012, -.012, .06), (.012, .012, .125), cm_['white'], .001), lathe([(.016, 0), (0, .075)], roofm, (0, 0, .125), 4)], (.40, .22, 0), 0)
    # hangar with a bowed roof beside the apron
    n = 14; hw, hl, he, hr = .15, .13, .055, .05; arc = [(hw * math.cos(math.pi * (1 - i / n)), he + hr * math.sin(math.pi * (i / n))) for i in range(n + 1)]; v = [(x, y, z_) for y in (-hl, hl) for x, z_ in arc]; g = obj('hangar', v, [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)], roofm, True, coll='vx'); hv = [boxuv(g, 1), box((-hw, -hl + .002, 0), (hw, hl - .002, he), cream, 0)]
    for s in (-1, 1): g = obj('end', [(x, s * (hl - .002), z_) for x, z_ in arc], [tuple(range(n + 1))[::-1 if s < 0 else 1]], cream, coll='vx'); hv.append(boxuv(g, 0))
    hv.append(boxuv(obj('hdoor', [(-hw * .8, hl - .001, .001), (hw * .8, hl - .001, .001), (hw * .8, hl - .001, .052), (-hw * .8, hl - .001, .052)], [(3, 2, 1, 0)], dark, coll='vx'))); o.extend(move(hv, (-.30, .585, .001), 0))
    # water tower
    tx, ty = .47, .53; legs = [(.022 * a, .022 * b) for a in (-1, 1) for b in (-1, 1)]; o += [tube([(tx + a * 1.5, ty + b * 1.5, .001), (tx + a, ty + b, .125)], .0017, zinc, 5) for a, b in legs] + [tube([(tx, ty, 0), (tx, ty, .12)], .003, zinc, 6), lathe([(0, .115), (.018, .118), (.032, .13), (.036, .145), (.036, .175), (.034, .18), (0, .20)], zinc, (tx, ty, 0), 18)] + [tube([(tx + a * k_, ty + b * k_, z_) for a, b in ((-.022, -.022), (.022, -.022), (.022, .022), (-.022, .022))], .001, zinc, 4, closed=True, k=1) for k_, z_ in ((1.33, .045), (1.16, .085))]
    # two aircraft on the apron, whittled small
    for x, y, t in ((.08, .80, .3), (.30, .84, .15), (-.06, .87, .5)):
        p = [box((-.035, -.0042, .006), (.035, .0042, .014), zinc, .003), box((-.012, -.045, .0095), (.002, .045, .0125), zinc, .001), box((.028, -.013, .012), (.036, .013, .0135), zinc, 0)] + [box((-.022, s * .0125 - .003, .006), (.004, s * .0125 + .003, .012), zinc, .002) for s in (-1, 1)] + [box((.026, s * .013 - .0008, .008), (.037, s * .013 + .0008, .019), zinc, 0) for s in (-1, 1)]; o.extend(move(p, (x, y, .001), t))
    # motor pool and traffic: trucks with canvas tops, jeeps, a tanker by the apron
    def wheel_(x, y, r=.0042): return standing(lathe([(0, -.0016), (r, -.0016), (r, .0016), (0, .0016)], black_, seg=9), (x, y, r), (1, 0, 0))
    def truck(x, y, t, kind=0):
        g = cm_['drab']; c = [box((-.0085, -.028, .0045), (.0085, .027, .0065), black_, 0), box((-.008, .012, .0065), (.008, .027, .0135), g, .0012), box((-.0095, .001, .0065), (.0095, .013, .0205), g, .0012), box((-.0080, .0085, .0140), (.0080, .0135, .0190), dark, 0)] + [wheel_(s * .0082, v_) for s in (-1, 1) for v_ in (.020, -.010, -.0205)]
        if kind == 0: n = 8; v = [(.0105 * math.cos(math.pi * i / n), y_, .0135 + .0125 * math.sin(math.pi * i / n) ** .7) for y_ in (-.029, -.001) for i in range(n + 1)] + [(e * .0105, y_, .007) for y_ in (-.029, -.001) for e in (1, -1)]; m = n + 1; k = 2 * m; c.append(boxuv(obj('tilt', v, [(i, i + 1, i + m + 1, i + m) for i in range(n)] + [(k, 0, m, k + 2), (n, k + 1, k + 3, n + m), (k,) + tuple(range(n + 1)) + (k + 1,), (k + 3,) + tuple(range(k - 1, m - 1, -1)) + (k + 2,)], cm_['tilt'], False, coll='vx')))
        elif kind == 1: c += [box((-.0105, -.029, .0065), (.0105, -.001, .0085), pine2, 0), box((-.0105, -.029, .0085), (-.0095, -.001, .015), g, 0), box((.0095, -.029, .0085), (.0105, -.001, .015), g, 0)]
        else: c.append(standing(lathe([(0, 0), (.0085, .0006), (.0095, .002), (.0095, .026), (.0085, .0274), (0, .028)], g, seg=12), (0, -.029, .0155), (0, 1, 0)))
        o.extend(move(c, (x, y, .0026), t))
    def jeep(x, y, t):
        g = cm_['drab']; o.extend(move([box((-.0062, -.013, .0035), (.0062, .013, .0085), g, .001), box((-.0050, .003, .0085), (.0050, .0125, .0100), g, .0008), box((-.0055, .0015, .0085), (.0055, .0022, .0150), dark, 0), box((-.0050, -.0085, .0085), (.0050, -.0045, .0115), black_, 0)] + [wheel_(s * .0062, v_, .0034) for s in (-1, 1) for v_ in (-.009, .009)], (x, y, .0026), t))
    for x, y, t, k in ((.026, -.80, 0, 0), (.027, -.70, .03, 0), (-.028, -.30, math.pi, 1), (-.30, .435, rad(90), 0), (.12, .72, rad(-80), 2), (-.12, .64, rad(75), 1), (.030, .16, 0, 2)): truck(x, y, t, k)
    for x, y, t in ((-.030, -.52, math.pi + .04), (.24, .43, rad(-88)), (.045, .345, .5), (-.42, .435, rad(95)), (.40, .60, 1.1), (-.03, .05, math.pi)): jeep(x, y, t)
    # telephone poles along the main street, wires sagging between them
    for s in (-1, 1):
        ys_ = [-.98 + .27 * i for i in range(6)]
        for y in ys_: o.append(tube([(s * .072, y, 0), (s * .0725, y, .078)], .0013, cm_['trunk'], 5)); o.append(box((s * .072 - .009, y - .0008, .069), (s * .072 + .009, y + .0008, .071), cm_['trunk'], 0))
        for e in (-.007, .007): o.append(tube([p_ for a_, b_ in zip(ys_, ys_[1:]) for p_ in ((s * .072 + e, a_, .0715), (s * .072 + e, (a_ + b_) / 2, .064))] + [(s * .072 + e, ys_[-1], .0715)], .00035, black_, 3, k=2))
    # paths trodden between the huts
    for y in (-.90, -.54, -.18):
        for s in (-1, 1): flat(s * .32 - .245, y - .1405, s * .32 + .245, y - .1335, .0022, road); flat(s * .32 - .245, y + .1335, s * .32 + .245, y + .1405, .0022, road)
    # flagpole and pines of lichen on wire
    o.append(tube([(0.085, .33, 0), (.085, .33, .16)], .0014, cm_['white'], 5)); vs, fs, tv, tf = [], [], [], []
    pines = [([], []), ([], [])]
    def pine_(x, y, h):
        lean = V((q.uniform(-.06, .06), q.uniform(-.06, .06), 0)); vs, fs = pines[q.randrange(2)]
        for lv in range(9):   # longleaf pine: bare below, a loose crown of tufts at the ends of the boughs
            r = h * (.24 - .020 * lv) * q.uniform(.7, 1.15); zz = h * (.44 + .065 * lv)
            for _ in range(5):
                a = q.random() * math.tau; d = V((math.cos(a), math.sin(a), q.uniform(-.05, .5))).normalized(); c = V((x, y, zz)) + lean * zz + d * r * q.uniform(.45, 1)
                for _ in range(4): e = V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.4, 1))).normalized(); g_ = d.cross(e).normalized() * h * .022; k_ = len(vs); vs.extend([c - g_, c + g_, c + e * h * .085 * q.uniform(.7, 1.2)]); fs.append((k_, k_ + 1, k_ + 2))
        o.append(tube([(x, y, 0), (x + h * .02, y, h * .9)], h * .014, cm_['trunk'], 4))
    for i in range(58):
        s = q.choice((-1, 1)); 
        if i < 30: x, y = s * q.uniform(.555, .59), q.uniform(-1.02, .38)
        elif i < 40: x, y = q.uniform(-.56, .56), q.uniform(-1.035, -1.02) + .01
        elif i < 46: x, y = q.uniform(-.55, .55), q.uniform(.992, 1.03)
        else: x, y = q.choice(((.10, .34), (-.15, .36), (.27, .36), (.52, .30), (-.55, .54), (.36, .55))); x += q.uniform(-.015, .015); y += q.uniform(-.015, .015)
        pine_(x, y, q.uniform(.070, .135))
    for (vs, fs), m_ in zip(pines, (cm_['pine'], cm_['pine2'])): t = obj('needles', vs, fs, m_, False, coll='vx'); t['fine'] = 1; o.append(boxuv(t))
    return move(o, (cx, cy, z), turn)

def build():
    global japan, brass_, castiron, oak, veneer, beech, benchtop, cratewood, chrome, steel_, alu_, crinkle, keycap, grille, dial, rulewood, curl, rust, hemp, galv, suds, bristle, paperm, glassy, thread, khaki, denim, pageink, H, L, EAVE, RIDGE, steel, zinc, rubber, linen, wool, wool2, tick, hard, olive, olive2, leather, enamel, white, bulb, china, pine, pine2, black_, bm_, cm_
    kit.box = box; import tamassee, nightschool; tamassee.box = nightschool.box = box
    start('airbase', 7, 13, 3, ceiling='gable', ambience='barracks', exposure=2.25); H, L, EAVE, RIDGE = 3.5, 6.5, 3.0, 5.2; m = stock()
    m['cloths'][2] = m['cloths'][3]
    # the sky's own sun stands 18 degrees up, 36 degrees right of the middle of the picture; turned so that it lies on the line of sun()
    el, az = rad(18), rad(25); sky('derelict_airfield_01', 5, turn=rad(144 - 155), view_exposure=.8, tint=(1, .95, .88)); sun((math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), -math.sin(el)), 26, (1, .78, .52), .9)
    hin, wpl = [i / 13 * 1024 for i in range(14)], [0, 139, 256, 380, 484, 589, 713, 817, 922, 1023]
    sheath = mat('pine sheathing', files=boards('sheath1', 'hinoki_planks', hin, 18, 2.6, 1.9, seed=2, tone=.12, stain=.16), size=2.6, color=(.56, .61, .74), rough=1, grain='u', res=2048, nscale=1.1); decking = mat('roof decking', maps={k: f'{TEX}/airbase-pine-sheathing_{k}.webp' for k in 'dnr'}, size=2.6, color=(.56, .57, .62), grain='u', nscale=1.1)
    floor = mat('barracks floor', files=boards('bfloor1', 'wood_planks', wpl, 20, 2.6, 1.17, seed=5, tone=.12, nails=.8, stain=.22), size=2.6, color=(.74, .80, .86), rough=.8, grain='u', res=2048, nscale=1.1)
    stud = mat('sawn stud', 'plywood', .9, (.62, .60, .60), 1, grain='u', nscale=.8); pine = mat('planed pine', 'plywood', .8, (.54, .46, .39), .85, grain='u', nscale=.6); pine2 = mat('shelf pine', 'plywood', .8, (.80, .62, .44), .85, grain='u', nscale=.7); sash = mat('sash paint', 'white_planks_clean', 1.1, (.74, .71, .60), .8, nscale=.25); glass = mat('window glass', color=(.95, .97, .96), rough=.02, glass=True)
    steel = mat('cot enamel', color=(.050, .046, .034), rough=.42, metal=.1); zinc = mat('zinc', color=(.42, .42, .41), rough=.42, metal=.9); rubber = mat('black rubber', color=(.02, .02, .019), rough=.6); linen = mat('bed linen', 'rough_linen', .35, (1.55, 1.18, .80), 1); wool = mat('olive wool', 'poly_wool_herringbone', .28, (.31, .30, .15), 1, nscale=1.8); wool2 = mat('brown wool', 'poly_wool_herringbone', .28, (.21, .165, .095), 1); tick = mat('ticking', files=ticking(), size=.34, rough=.95, res=512)
    olive = mat('locker paint', 'painted_plaster_wall', .9, (.135, .135, .070), .75, nscale=.3); olive2 = olive; leather = mat('leather', color=(.085, .038, .017), rough=.42); enamel = mat('green enamel', color=(.022, .075, .048), rough=.18); white = mat('white enamel', color=(.80, .79, .74), rough=.22); bulb = mat('bulb', color=(.9, .8, .6), rough=.2, emissive=(11, 7.2, 3.4)); china = white; black_ = rubber; redp = mat('fire red', color=(.36, .030, .018), rough=.38); m['tin'] = zinc; m['pipe'] = mat('stove pipe', 'rusty_metal_02', .9, (.07, .064, .06), .75, metal=0, nscale=.4); hard = mat('locker steel', color=(.17, .16, .125), rough=.5, metal=.5); sand = mat('sand', 'burned_ground_01', .5, (1.6, 1.35, 1.05), 1, nscale=.6); coal = rubber; khaki = mat('khaki cotton', 'rough_linen', .3, (.62, .37, .165), 1); dark_ = mat('dark serge', 'poly_wool_herringbone', .28, (.075, .085, .115), 1); denim = mat('work denim', 'rough_linen', .3, (.16, .19, .24), 1); yel = mat('pencil yellow', color=(.62, .33, .04), rough=.4)
    bm_ = {'alu': mat('olive drab paint', files=paint('drab', (104, 98, 70), 3, 1.3), size=.36, metal=1.0), 'low': mat('neutral grey paint', files=paint('neutral', (138, 141, 139), 8, 1.1), size=.36, metal=1.0), 'inside': mat('interior green', color=(.085, .115, .040), rough=.6), 'dark': mat('dark perspex', color=(.035, .045, .05), rough=.05), 'olive': olive, 'glass': mat('perspex bottle', color=(.93, .95, .93), rough=.02, glass=True, double=True), 'frame': zinc, 'black': rubber, 'yellow': yel, 'case': hard, 'burnt': hard, 'star': mat('insignia', files=roundel(), size=1, rough=.5, res=1024)}
    cm_ = {'wall': mat('card cream', files=ground('modelwall', (190, 178, 146), .22, .06, 11), size=.4, color=(.80, .78, .72), rough=.85, res=512), 'white': sash, 'pane': bm_['dark'], 'drab': olive, 'tilt': wool, 'pine2': mat('lichen dark', color=(.030, .055, .024), rough=1, double=True),
        'roof': mat('card roof', files=ground('modelroof', (92, 98, 92), .55, .16, 9), size=.45, color=(.72, .72, .72), rough=.95, res=512), 'roof2': mat('card roof worn', maps={'d': f'{TEX}/airbase-card-roof_d.webp'}, size=.38, color=(1.15, 1.08, .98), rough=.95), 'roof3': mat('card roof patched', maps={'d': f'{TEX}/airbase-card-roof_d.webp'}, size=.5, color=(.42, .45, .44), rough=.9), 'road': mat('model road', files=ground('modelroad', (140, 122, 94), .22, .14, 3), size=.5, res=512, color=(.82, .80, .78)), 'turf': mat('model turf', files=ground('modelturf', (92, 98, 52), .30, .30, 4), size=.5, res=512, color=(.72, .74, .72)), 'tarmac': mat('model tarmac', files=ground('modeltarmac', (112, 110, 104), .32, .12, 14), size=.7, res=512, color=(.36, .36, .36), rough=.9), 'pine': mat('lichen', color=(.050, .080, .030), rough=1, double=True), 'trunk': leather}
    japan = mat('black japan', color=(.012, .011, .010), rough=.16); brass_ = m['brass']; castiron = m['iron']; oak = mat('oak cabinet', 'oak_veneer_01', .7, (.36, .235, .15), .62, nscale=.6); veneer = mat('radio veneer', 'walnut_veneer', .5, (.95, .72, .52), .42, nscale=.4); beech = mat('handled beech', color=(.27, .150, .066), rough=.5); benchtop = mat('bench top', 'wood_table_worn', 1.3, (1.05, .86, .62), 1)
    cratewood = mat('crate wood', 'plywood', .7, (.74, .74, .66), 1, grain='u', nscale=1.1); chrome = steel_ = mat('bright steel', color=(.60, .60, .58), rough=.28, metal=1.0); alu_ = zinc; crinkle = mat('crinkle black', color=(.020, .020, .021), rough=.55); keycap = china; grille = wool2; dial = mat('mount card', color=(.60, .555, .45), rough=.95); rulewood = yel; curl = mat('wood shavings', color=(.62, .43, .23), rough=.85, double=True); rust = hard; hemp = khaki
    galv = mat('galvanised', files=galvanised(), size=.5, color=(.80, .82, .83), rough=.95, metal=.55, res=512); suds = mat('soapy water', color=(.50, .52, .50), rough=.12); bristle = curl; paperm = (m['page'], dial); glassy = mat('shaving mirror', color=(.86, .87, .87), rough=.03, metal=1.0); thread = (redp, linen, denim, white); ware = mat('graniteware', files=speckle(), size=.25, rough=.20, res=512); pageink = m['ink']
    quilt_ = mat('quilt from home', maps={k: f'{TEX}/tamassee-quilt_{k}.webp' for k in 'dnr'}, size=1.25, color=(.74, .72, .68)); blue_ = mat('blue blanket', 'poly_wool_herringbone', .28, (.115, .15, .21), 1, nscale=1.8); cream_ = sash; green_ = mat('trunk green', 'painted_plaster_wall', .9, (.040, .085, .062), .7, nscale=.3); brownp = mat('trunk brown', 'brown_leather', .4, (.42, .30, .20), 1)
    T_.bind(globals())
    # shell: floor, sheathing, roof boards
    ww, z0, z1 = 1.08, .96, 2.36; wy = (-5.2, -2.6, 0, 2.6, 5.2); door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H); 
    def sashes(s, y):   # the kit's sill has long horns; here it stops between the studs
        old = set(bpy.data.objects); h = window(s, y, ww, z0, z1, sash, glass, cols=3, rows=2, deep=.13, casing=False)
        for q in set(bpy.data.objects) - old:
            if q.type == 'MESH' and max(v.co.y for v in q.data.vertices) - y > .60:
                for v in q.data.vertices: v.co.y = y + max(-.612, min(.612, v.co.y - y))
        return h
    wd = {s: [sashes(s, y) for y in wy] for s in 'LR'}
    slab(0, floor, along=1)
    for s in 'LRFB': wall(s, sheath, holes=wd.get(s, [door]), along=1 if s in 'LR' else 0)
    for s in (-1, 1):
        a = obj('roof', [(s * H, -L, EAVE), (s * H, L, EAVE), (0, L, RIDGE), (0, -L, RIDGE)], [(0, 1, 2, 3)], decking); a.data.update()
        if a.data.polygons[0].normal.z > 0: a.data.flip_normals()
        ln = math.hypot(H, RIDGE - EAVE); lu = a.data.uv_layers.new(name='uv'); [setattr(lu.data[lo.index], 'uv', ((a.data.vertices[lo.vertex_index].co.y + 9.1) / 2.6 + .37 * s, (0 if a.data.vertices[lo.vertex_index].co.z > 4 else ln) / 2.6 + (.2 if s > 0 else 0))) for lo in a.data.loops]
        gw, g0, g1 = .92, 3.44, 4.36; e = gw / 2; window('B' if s > 0 else 'F', 0, gw, g0, g1, sash, glass, cols=3, rows=2, sash=False, deep=.13, casing=False)
        v = [(-H, EAVE), (-e, EAVE), (-e, roof(e)), (e, EAVE), (H, EAVE), (e, roof(e)), (e, g0), (-e, g0), (-e, g1), (e, g1), (0, RIDGE)]; a = obj('gable', [(x, s * L, z) for x, z in v], [(0, 1, 2), (3, 4, 5), (1, 3, 6, 7), (8, 9, 5, 10, 2)], sheath); a.data.update()
        if a.data.polygons[0].normal.y * s > 0: a.data.flip_normals()
        boxuv(a, 0, (0, 0))
    beyond('F', (.34, .27, .20), .08); beyond('B', (.34, .27, .20), .08)
    for sd, s in (('F', -1), ('B', 1)):   # plain board lining and casing of the doorways
        y0, y1 = sorted((s * L, s * (L + WALL))); w = DOOR_W / 2
        for q in (-1, 1): box((min(q * w, q * (w + .02)), y0, 0), (max(q * w, q * (w + .02)), y1, DOOR_H), pine, 0, 2); slabw(sd, *sorted((q * (w - .008), q * (w + .10))), 0, .022, 0, DOOR_H + .004, pine, .003, 2)
        box((-w, y0, DOOR_H), (w, y1, DOOR_H + .02), pine, 0, 0); box((-w, y0, -.02), (w, y1, .004), pine, 0, 0); slabw(sd, -w - .13, w + .13, 0, .026, DOOR_H + .004, DOOR_H + .12, pine, .003, 0)
    # frame: sole plate, studs at 65 cm with doubles at the windows, plates, blocking, headers
    P_ = .65; D_ = .09; ys = [-L + P_ * i for i in range(21)]
    for s, q in (('L', -1), ('R', 1)):
        bk = (q, 0, 0)
        beam(W(s, -L, D_ / 2, .02), W(s, L, D_ / 2, .02), D_, .04, stud, back=bk)
        for z in (EAVE - .02, EAVE - .062): beam(W(s, -L, D_ / 2 + .002, z), W(s, L, D_ / 2 + .002, z), D_, .040, stud, back=bk)
        for y in ys:
            y = min(max(y, -L + .02), L - .02); mid = any(abs(y - c) < .1 for c in wy)
            if mid: beam(W(s, y, D_ / 2, .04), W(s, y, D_ / 2, z0 - .184), .040, D_, stud, up=(1, 0, 0), back=bk); beam(W(s, y, D_ / 2, z1 + .13), W(s, y, D_ / 2, EAVE - .08), .040, D_, stud, up=(1, 0, 0), back=bk)
            else: beam(W(s, y, D_ / 2, .04), W(s, y, D_ / 2, EAVE - .08), .040, D_, stud, up=(1, 0, 0), c=.004, fine=.37, back=bk)
        for c in wy:
            a, b = c - .63, c + .63
            for z in (z0 - .165, z1 + .055, z1 + .10): beam(W(s, a, D_ / 2, z), W(s, b, D_ / 2, z), D_, .040, stud, back=bk)
            for u in (c - ww / 2 - .042, c + ww / 2 + .042): slabw(s, u - .036, u + .036, 0, .020, z0, z1 + .07, sash, .002, 2)
            slabw(s, c - ww / 2 - .078, c + ww / 2 + .078, 0, .020, z1 + .002, z1 + .035, sash, .002, 1)
        for i in range(20):
            a, b = ys[i] + .02, ys[i + 1] - .02
            if not any(a - .02 < c < b + .02 or abs(a - c) < .7 and abs(b - c) < .7 for c in wy): z = 1.32 + (.045 if i % 2 else 0); beam(W(s, a, D_ / 2, z), W(s, b, D_ / 2, z), D_, .040, stud, back=bk)
    for s, q in (('F', -1), ('B', 1)):
        bk = (0, q, 0)
        for x in [-H + .11 + i * .65 for i in range(11)]:
            if abs(x) > DOOR_W / 2 + .12: beam(W(s, x, D_ / 2, .04), W(s, x, D_ / 2, roof(x) - .05), .040, D_, stud, up=(0, 1, 0), c=.004, fine=.2, back=bk)
        for x in (-.545, .545): beam(W(s, x, D_ / 2, EAVE), W(s, x, D_ / 2, roof(x) - .05), .040, D_, stud, up=(0, 1, 0), back=bk)
        for z in (3.36, 4.42): beam(W(s, -.525, D_ / 2, z), W(s, .525, D_ / 2, z), D_, .040, stud, back=bk)
        for x in (-.5, .5): slabw(s, x - .036, x + .036, 0, .020, 3.44, 4.40, sash, .002, 2)
        beam(W(s, 0, D_ / 2, DOOR_H + .24), W(s, 0, D_ / 2, EAVE - .04), .040, D_, stud, up=(0, 1, 0), back=bk)
        for a in (-1, 1): beam(W(s, a * (DOOR_W / 2 + .125), D_ / 2, 0), W(s, a * (DOOR_W / 2 + .125), D_ / 2, DOOR_H + .14), .040, D_, stud, up=(0, 1, 0), back=bk); beam(W(s, *sorted((a * (DOOR_W / 2 + .15), a * H))[:1], D_ / 2, .02), W(s, *sorted((a * (DOOR_W / 2 + .15), a * H))[1:], D_ / 2, .02), D_, .040, stud, back=bk)
        for z in (DOOR_H + .165, DOOR_H + .215): beam(W(s, -.75, D_ / 2, z), W(s, .75, D_ / 2, z), D_, .045, stud, back=bk)
        beam(W(s, -H, D_ / 2 + .004, EAVE - .02), W(s, H, D_ / 2 + .004, EAVE - .02), D_, .040, stud, back=bk)
    # rafters, ridge board, trusses with bolted plates
    sl = V((H, 0, EAVE - RIDGE)).normalized(); trusses = (-3.9, -1.3, 1.3, 3.9)
    beam((0, -L + .01, RIDGE - .125), (0, L - .01, RIDGE - .125), .024, .19, stud)
    for y in ys:
        y = min(max(y, -L + .022), L - .022)
        for s in (-1, 1): n = V((s * -(RIDGE - EAVE), 0, -H)).normalized(); d = V((s * sl.x, 0, sl.z)); a = V((0, y, RIDGE)) + n * .066 + d * .03; beam(a, V((s * H, y, EAVE)) + n * .066 - d * .02, .042, .125, stud, up=-n, back=-n)
    for y in trusses:
        for e in (-1, 1):   # the chords are cut to the slope of the roof
            o = beam((-H + .02, y + e * .042, EAVE + .055), (H - .02, y + e * .042, EAVE + .055), .036, .135, stud, c=.004, fine=.6)
            for v in o.data.vertices: v.co.x = math.copysign(min(abs(v.co.x), H * (RIDGE - .02 - v.co.z) / (RIDGE - EAVE)), v.co.x)
        beam((0, y, EAVE), (0, y, RIDGE - .20), .040, .10, stud, up=(1, 0, 0))
        for s in (-1, 1): beam((s * .06, y, EAVE + .10), (s * 1.62, y, roof(1.62) - .13), .038, .09, stud, up=(0, 1, 0)); beam((s * 1.75, y, EAVE + .08), (s * 1.70, y, roof(1.7) - .13), .038, .09, stud, up=(1, 0, 0))
        for s in (-1, 1):
            for x, z in ((0, EAVE + .055), (1.72, EAVE + .055), (-1.72, EAVE + .055), (3.1, EAVE + .055), (-3.1, EAVE + .055)):
                for dx in ((-.03, .03) if abs(x) < 2 else (0,)): standing(lathe([(.017, 0), (.016, .005), (0, .007)], zinc, seg=6), (x + dx, y + s * .060, z + dx * .8), (0, s, 0))
        for e in (-1, 1): a = obj('gusset', [(-.20, y + e * .026, RIDGE - .36), (.20, y + e * .026, RIDGE - .36), (.20, y + e * .026, RIDGE - .19), (.0, y + e * .026, RIDGE - .07), (-.20, y + e * .026, RIDGE - .19)], [(0, 1, 2, 3, 4) if e < 0 else (4, 3, 2, 1, 0)], pine2, coll='vx'); boxuv(a, 0)
    # electric: porcelain cleats along the chords, a switch by the door
    for y in (-3.9, 1.3, 3.9):
        for e in (0, .05): tube([(-H + .1, y - .075 - e * .4, EAVE + .13 + e), (0, y - .072 - e * .4, EAVE + .128 + e), (H - .1, y - .075 - e * .4, EAVE + .13 + e)], .0038, rubber, 5, k=2)
        for x in (-2.7, -1.2, 1.2, 2.7): standing(lathe([(0, 0), (.013, 0), (.013, .012), (.009, .016), (.013, .02), (.013, .03), (0, .032)], china, seg=10), (x, y - .058, EAVE + .13), (0, -1, 0))
        for x in (-1.95, 1.95): dome_lamp(x, y, 2.16, EAVE - .012)
    tube([W('B', .92, .10, EAVE), W('B', .92, .10, 1.42)], .008, zinc, 8); slabw('B', .885, .955, .09, .125, 1.28, 1.42, zinc, .006); slabw('B', .912, .928, .125, .145, 1.33, 1.36, rubber, .002)
    for x in (-1.05, .85):
        c, d = (x, -1.3 + .062, EAVE + .07), (0, 1, 0); standing([lathe([(.048, 0), (.048, .012), (.036, .026), (.024, .034), (.022, .05), (0, .05)], white, seg=20), lathe([(.013, .046), (.016, .060), (.028, .080), (.031, .097), (.026, .114), (.013, .125), (0, .127)], bulb, seg=14)], c, d); lamp((x, -1.3 + .215, EAVE + .07), 32, (1, .72, .44), .03)
    # the aircraft, nose towards the visitor
    M_ = bomber((.10, -.05, 2.86), rad(90 - 17), rad(-7), rad(-3)); wp = lambda x, y, z: M_ @ V((x, y, z))
    for p, (tx, ty) in ((wp(6.0, 1.9, .62), (0, 0)), (wp(6.0, -1.9, .62), (0, 0)), (wp(12.6, 0, .95), (0, 0))):
        x = p.x * 1.04; y = min(ys, key=lambda q: abs(q - p.y)); tube([p, (x, y, roof(x) - .13)], .0016, zinc, 5); lathe([(0, 0), (.006, 0), (.006, .02), (0, .02)], zinc, tuple(p), 8)
    anchor('bomber', (.10, -.05, 2.86), (0, -1, 0), 2.9, .9, view=(-.72, -2.45, 1.60), to=(.18, 0, 2.74), hit=(2.9, .9, 2.4))
    # the camp on its table, left
    tx, ty, th = -2.08, -3.95, .80
    for x in (-.52, .52):
        for y in (-.88, .88): beam((tx + x * 1.0, ty + y, 0), (tx + x, ty + y, th - .06), .07, .07, pine, up=(0, 1, 0))
    for y in (-.88, .88): beam((tx - .52, ty + y, .30), (tx + .52, ty + y, .30), .03, .08, pine)
    beam((tx, ty - .88, .30), (tx, ty + .88, .30), .08, .03, pine)
    for x in (-.55, .55): beam((tx + x, ty - .98, th - .105), (tx + x, ty + .98, th - .105), .025, .09, pine)
    for y in (-.98, .98): beam((tx - .55, ty + y, th - .105), (tx + .55, ty + y, th - .105), .025, .09, pine)
    camp(tx, ty, th, 0); solid(tx - .64, ty - 1.09, tx + .64, ty + 1.09); anchor('model', (tx, ty, th + .10), (.9, -.45, 0), 1.3, .4, view=(tx + 1.55, ty - 1.05, 1.62), to=(tx + .05, ty + .05, th + .02), hit=(1.3, .5, 2.2))
    # stove on its sand box, right
    sx, sy = 1.98, -.975; [box(a, b, stud, .004) for a, b in (((sx - .50, sy - .50, 0), (sx + .50, sy - .46, .09)), ((sx - .50, sy + .46, 0), (sx + .50, sy + .50, .09)), ((sx - .50, sy - .46, 0), (sx - .46, sy + .46, .09)), ((sx + .46, sy - .46, 0), (sx + .50, sy + .46, .09)))]
    g = grid('sand', lambda u, t: (sx + (u - .5) * .92, sy + (t - .5) * .92, .062 + .010 * math.sin(u * 11 + t * 5) * math.sin(t * 9 - u * 3) + .006 * math.sin(u * 27) * math.sin(t * 23)), 14, 14, sand, .5); g['fine'] = .07
    stove = potbelly(m, m['iron'], (sx, sy, .066), rad(205), pipe_to=5.4, wall_x=.5, k=1.0, watts=0); room.update(flame=False, flames=[]); [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.type == 'LIGHT' and q.get('flame')]   # a warm day: the stove is cold
    for q in stove:
        if len(q.data.polygons) > 60 and q.name.split('.')[0] != 'pipe': d = q.modifiers.new('d', 'DECIMATE'); d.ratio = .5; apply(q); q['bake'] = 'vx'; solid(sx - .5, sy - .5, sx + .5, sy + .5)
    for z in (2.93, 3.39): lathe([(.068, -.012), (.073, -.006), (.073, .006), (.068, .012)], m['pipe'], (sx, sy, z), 24)
    c = lathe([(.070, 0), (.17, 0), (.172, .004), (.09, .02), (.075, .05), (.070, .05)], zinc, seg=28); a = math.atan2(RIDGE - EAVE, H); c.matrix_basis = Matrix.Translation((sx, sy, roof(sx) - .004)) @ Matrix.Rotation(math.pi + a, 4, 'Y')
    move(coffeepot(ware, black_), (sx - .03, sy + .01, .066 + .99), rad(150)); move(mug(ware, 0, 0, 0, rim=black_), (sx + .125, sy - .06, .066 + .978), .6)
    sc = [lathe([(0, .0), (.10, 0), (.105, .02), (.135, .20), (.15, .27), (.144, .27), (.128, .20), (.09, .16), (0, .16)], black_, seg=24)]; sc.append(tube([(-.145, 0, .26), (-.10, 0, .38), (0, 0, .43), (.10, 0, .38), (.145, 0, .26)], .004, zinc, 6)); move(sc, (sx + .30, sy - .30, .066) if False else (sx + .78, sy + .22, 0), .4)
    for i in range(26):
        r = R.uniform(.018, .036); a, d = R.random() * math.tau, R.random() ** .5 * .10; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r); o = bpy.context.object; o.scale = (1, R.uniform(.7, 1.2), R.uniform(.6, .9)); bpy.context.view_layer.update(); o.matrix_basis = Matrix.Translation((sx + .78 + d * math.cos(a), sy + .22 + d * math.sin(a), .185 + (.12 - d) * .4 + R.uniform(0, .03))) @ Matrix.Rotation(R.random() * 6, 4, (.3, .5, .8)) @ o.matrix_basis; o.data.materials.append(coal); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o['bake'] = 'vx'; o['fine'] = 1; boxuv(o)
    # five beds are left, heads to the walls; each belongs to somebody
    bl = -H + 1.10; br = H - 1.10; t_ = lambda e=.02: R.uniform(-e, e)
    def at(objs, x, y, z, turn=0, tilt=0, lean=0):
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(lean, 4, 'Y')
        for q in objs: q.matrix_basis = M @ q.matrix_basis
        return objs
    # left 1: made tight as in the army, spare blanket squared; razor kit on the locker
    y = 1.98; cot(bl, y, rad(90) + t_(), True, 10, wool, wool2); locker(-1.13, y + .02, rad(90) + t_(.05), 0); at(razor_kit(), -1.15, y + .03, .331, rad(96)); at(mirror(), -1.20, y - .25, .331, rad(65)); solid(-H, y - .42, -.92, y + .42); shoes(-1.80, y + .16, rad(-90) + .25, leather, rubber); towel(-H + .135, y - .12, .982, rad(90), linen)
    # left 2: a quilt from home, an open locker, a book put down
    y = 3.56; cot(bl, y, rad(90) + t_(), True, 13, quilt_, None, cream_); at(open_locker(green_, (khaki, denim, linen), 2), -1.03, y - .03, 0, rad(90) + .03); solid(-H, y - .42, -.80, y + .42); shut_book(m, -2.05, y + .10, .545, .14, .20, .026, .5, 0); shut_book(m, -2.06, y + .10, .571, .12, .18, .020, .9, 2); o = pillow(-2.95, y + .03, .60, .50, .33, .11, linen, rad(80), rad(8), 5)
    # right 1: not moved in yet: springs, mattress folded, two suitcases waiting
    y = 2.30; cot(br, y, rad(-90) + t_(), False, 22); suitcase(br - .60, y + .02, .392, rad(96), .84, (1.0, .52, .34), 'tan'); suitcase(1.14, y + .06, 0, rad(97), .96); solid(.92, y - .42, H, y + .42)
    # right 2: letters, a harmonica, a cap
    y = 3.78; cot(br, y, rad(-90) + t_(), True, 25, blue_, None); locker(1.13, y + .03, rad(-90) - .04, 1, brownp); solid(.92, y - .42, H, y + .42); at(letters(pageink, 4, 3), 1.82, y - .12, .546, rad(-70)); paper(m['page'], 1.78, y + .13, .546, w=.15, d=.21, turn=rad(-105), ink=pageink, lines=10); at(harmonica(), 1.12, y + .10, .331, rad(-60)); shut_book(m, 1.15, y - .14, .331, .13, .19, .024, .3, 3); shoes(1.80, y - .20, rad(90) + .2, rubber, rubber)
    # right 3: work clothes thrown over the foot rail, a spare blanket
    y = 5.26; cot(br, y, rad(-90) + t_(), True, 28, wool2, wool); locker(1.13, y - .02, rad(-90) + .05, 0); solid(.92, y - .42, H, y + .42); q_ = cloth_over(.40, .34, .30, denim, .017, 4, wave=.014); at([q_], br - .965, y + .10, .742, rad(90)); at(rope(.10, 3), 1.12, y - .10, .331); mug(ware, 1.16, y + .14, .331, turn=2.5, rim=black_)
    towel(H - .135, y - .10, .982, rad(90), khaki); o = shoes(-1.86, 3.56 + .2, rad(-90) - .15, rubber, rubber)

    # the sewing corner under the photograph
    o = move(sewing(1, khaki), (-2.66, 6.06, 0), rad(180) * 0 + .015); o = move(sewing(2), (-1.44, 6.08, 0), -.02); solid(-3.14, 5.80, -.98, L); chair(-2.72, 5.52, rad(180) + .12); chair(-1.32, 5.40, rad(180) - .34)
    for i, (m_, x, t) in enumerate(((denim, -1.74, .1), (linen, -1.735, .03), (wool2, -1.75, -.06))): b = box((-.13, -.10, 0), (.13, .10, .022), m_, .010, 0); b['fine'] = .06; move(b, (x, 6.06, .7455 + i * .021), t)
    sc_ = [tube([(0, 0, .003), (.10, .012, .004)], .0035, steel_, 5), tube([(0, .012, .003), (.10, 0, .004)], .0035, steel_, 5)] + [tube([(-.045 + .022 * math.cos(a), k + .014 * math.sin(a), .004) for a in [i * math.tau / 8 for i in range(8)]], .003, japan, 5, closed=True, k=2) for k in (-.012, .024)]; at(sc_, -2.32, 5.95, .7455, .9)
    c = [q for q in scan('wicker_basket_01', (-3.22, 5.30, 0), .4, 1, 1200)]; b = bpy.context.view_layer.update(); hi_ = max((q.matrix_basis @ v.co).z for q in c for v in q.data.vertices)
    for i, m_ in enumerate((khaki, denim, linen, wool)): a = i * 1.7; w_ = cloth_over(.20, .09, .08, m_, .035, 20 + i, 8, 8, wave=.02); at([w_], -3.22 + .05 * math.cos(a), 5.30 + .05 * math.sin(a), hi_ * .62 + .025 * i + .06, a)

    # the workshop along the left wall
    wx_, wy_ = -3.075, -1.28; o = move(workbench(), (wx_, wy_, 0), rad(90)); solid(-H, wy_ - 1.16, -2.60, wy_ + 1.16); bh = .861
    at(vise(), wx_ + .31, wy_ - .70, bh, rad(90)); at(plane(), -2.94, -.86, bh, rad(80)); at(shavings(40, .26, 4), -2.92, -1.02, bh); at(shavings(46, .42, 6), -2.42, -1.15, .002)
    at(hammer(), -2.96, -1.62, bh, .5); at(square(), -3.12, -1.42, bh, 1.9); at(folding_rule(), -2.90, -1.36, bh, 1.2); [at(chisel(.012 + .008 * i), -3.22 + .02 * i, -.50 + .055 * i, bh, .1 + .06 * i) for i in range(3)]; pencil(yel, rubber, pine2, -3.02, -1.20, bh, 1.0)
    # a bookcase end being made: board on the bench, two shelves housed in it
    b = [box((-.36, -.11, 0), (.36, .11, .019), pine2, .002, 0)] + [box((x - .010, -.11, .019), (x + .010, .11, .21 + .02 * k), pine2, .002, 1) for k, x in enumerate((-.24, .08))]; at(b, -3.17, -2.02, bh, rad(86)); at([lathe([(0, 0), (.032, 0), (.034, .004), (.034, .070), (.030, .078), (.030, .086), (.027, .086), (.027, .078), (0, .078)], alu_, seg=16)], -3.24, -.16, bh); at([tube([(0, 0, 0), (0, 0, .062)], .0012, hard, 3) for _ in range(1)] + [standing(lathe([(.0012, 0), (.0012, .06), (.003, .06), (0, .061)], steel_, seg=5), (.004 * i, .003 * i, .035), (.18 * math.cos(i * 1.3), .18 * math.sin(i * 1.3), 1)) for i in range(-4, 5)], -3.24, -.16, bh)
    # tool board between the windows
    slabw('L', -1.30 - .62, -1.30 + .62, .090, .104, 1.24, 2.06, olive, .002, 1)
    def hang(objs, u, z, spin, off=.106):   # laid flat, then hung: its x runs along the wall
        M = Matrix.Translation(W('L', u, off, z)) @ Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4() @ Matrix.Rotation(spin, 4, 'Z')
        for q in objs: q.matrix_basis = M @ q.matrix_basis
        return objs
    def nail(u, z): standing(lathe([(.0022, 0), (.0022, .030), (.0045, .031), (0, .032)], hard, seg=6), W('L', u, .103, z), (1, 0, 0))
    hang(handsaw(), -1.60, 1.90, rad(2)); hang(handsaw(), -1.48, 1.72, rad(-3)); hang(square(), -1.86, 1.40, rad(3)); hang(brace(), -1.42, 1.50, rad(4)); hang(hammer(), -.80, 1.36, rad(91)); hang(hammer(), -.98, 1.35, rad(88)); [hang(chisel(.010 + .006 * i, (beech, redp, beech, beech)[i]), -1.10 + .075 * i, 1.915, rad(-90)) for i in range(4)]
    for u, z in ((-1.645, 1.955), (-1.525, 1.775), (-1.79, 1.43), (-1.45, 1.575), (-.80, 1.62), (-.98, 1.61)): nail(u, z)
    slabw('L', -1.16, -.78, .104, .150, 1.925, 1.940, pine2, .001, 1); at(rope(.085, 3), 0, 0, 0) if False else None
    move(toolbox(), (-2.30, -.42, 0), rad(74)); solid(-2.50, -.75, -2.10, -.10); move(stool(), (-2.16, -1.82, 0), .35); solid(-2.36, -2.02, -1.98, -1.62)
    c = [box((-.055, -.012, 0), (.055, .012, .030), beech, .004, 0)]; at(c, -3.30, -1.75, bh, 1.4)

    # surplus: crates come in from the depot, one of them open
    cx_, cy_ = -2.98, .72; o = move(crate(.66, .46, .40, 1, (.0, .03, .0, .02)), (cx_ + .03, cy_ + .10, 0), rad(90) + .03); o = move(crate(.62, .42, .36, 2), (cx_ + .74, cy_ + .16, 0), rad(90) - .10); ox, oy = cx_ + .74, cy_ + .16; at(straw(.25, .17, .17, 90), ox, oy, 0, rad(90) - .10)
    for i, (x, y, t) in enumerate(((-.08, -.18, .3), (.07, -.19, 1.8), (-.01, -.06, 1.0))): at(canteen((khaki, olive, khaki)[i]), ox + x, oy + y, .19, t, rad(6 + 5 * i), rad(8 * (i - 1)))
    at(mess_tins(5), ox + .02, oy + .14, .20, rad(-60)); b = [box((-.16, -.13, 0), (.16, .13, .04), (wool, wool2, blue_)[i], .016, 0) for i in range(3)]; [at([q], cx_ + .02, cy_ - .03, .440 + i * .040, .06 * i) for i, q in enumerate(b)]; [q.__setitem__('fine', .08) for q in b]; at(helmet(olive), cx_ + .04, cy_ + .30, .428, 1.9); at(helmet(olive), cx_ + .05, cy_ + .30, .462, 1.6, .06, .05)
    b = [box((-.31, -.05, 0), (.31, .05, .014), cratewood, .002, 0) for _ in range(3)]; [at([q], ox + .30 + .03 * i, oy - .02 + .02 * i, .004 + .013 * i, rad(84) + .1 * i) for i, q in enumerate(b[:2])]; [q.__setitem__('fine', .1) for q in b]; bpy.data.objects.remove(b[2])
    for x, t in ((cx_ - .22, .05), (cx_ + .20, -.12)): at(jerrycan(), x, .20, 0, t)
    solid(-H, .06, -1.80, 1.28)

    # wash day by the stove
    for a, c_ in (((2.56, .02, .43), (3.36, .58, .47)),): box(a, c_, pine2, .004, 1)
    for x in (2.64, 3.28): box((x - .02, .05, 0), (x + .02, .55, .43), pine2, .004, 2)
    move(washtub(), (2.94, .30, .47), .4); at(washboard(), 3.05, .36, .70, rad(-106 + 0), rad(58)); at([box((-.045, -.028, 0), (.045, .028, .026), keycap, .009, 0)], 2.63, .10, .471, .3); lathe([(0, 0), (.12, 0), (.125, .004), (.145, .225), (.150, .232), (.147, .236), (.140, .228), (.118, .02), (0, .02)], galv, (3.28, -.32, 0), 24); tube([(3.28 - .147, -.32, .225), (3.28 - .13, -.32 + .05, .10), (3.28, -.32 + .165, .04), (3.28 + .13, -.32 + .05, .10), (3.28 + .147, -.32, .225)], .003, zinc, 5)
    move(airer(), (2.62, 1.14, 0), rad(4)); solid(2.10, .86, 3.16, 1.42); solid(2.54, -.02, H, .62)
    # shelves and what hangs from them
    for s, us in (('L', (1.30, 3.90)), ('R', (3.90,))):
        for j, u in enumerate(us):
            shelf(s, u - .60, u + .60); q = random.Random(int(u * 10) + (s == 'R'))
            for i in range(0 if (s, j) == ('L', 0) else q.choice((2, 2, 3))): b = [box((-.14, -.17, 0), (.14, .17, .028), (khaki, linen, wool2, denim)[q.randrange(4)], .013) for _ in range(2)]; move(b[1], (.004, -.006, .027), .04); c = W(s, u - .42 + i * .32, .235, 1.803); move(b, tuple(c), q.uniform(-.08, .08))
            p = W(s, u + .42, .23, 1.803); [shut_book(m, p.x, p.y, 1.803 + k * .028, .13, .19, .027, q.uniform(-.2, .2), q.randrange(4)) for k in range(2)]
            x_ = u - .50
            for i in range((3, 4)[j % 2] if s == 'L' else 3): x_ += q.uniform(.12, .30); hung(s, x_, 1.708, (khaki, denim, wool2, khaki, linen, dark_)[(i * 2 + int(u * 3)) % 6], long=q.uniform(.60, .80), seed=q.randrange(999))
    # study tables where bunks were cleared, right
    def table(cx, cy, w, d, h=.755):
        for i in range(4): b = box((-w / 2 + R.uniform(-.004, .004), -d / 2 + i * d / 4 + .0015, h - .026), (w / 2 + R.uniform(-.004, .004), -d / 2 + (i + 1) * d / 4 - .0015, h), pine, .003, 0); b['fine'] = .15; move(b, (cx, cy, 0))
        for a in (-1, 1):
            x = cx + a * (w / 2 - .16); beam((x, cy - d / 2 + .04, h - .07), (x, cy + d / 2 - .04, h - .07), .035, .085, pine)
            for b in (-1, 1): beam((x + a * .02, cy + b * (d / 2 - .07), 0), (x, cy + b * (d / 2 - .09), h - .03), .045, .085, pine, up=(0, 1, 0))
            beam((x + a * .012, cy - d / 2 + .08, .22), (x + a * .012, cy + d / 2 - .08, .22), .03, .07, pine)
        beam((cx - w / 2 + .16, cy, .24), (cx + w / 2 - .16, cy, .24), .03, .07, pine); solid(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2); return h
    X = 2.10
    for y in (-5.05, -3.72): table(X, y, 2.05, .72)
    for x, y, t in ((1.62, -5.62, .06), (2.62, -5.66, -.10), (1.50, -4.36, -.16), (2.05, -4.24, .10), (2.72, -4.30, .04)): chair(x, y, rad(180) + t if False else t)
    h = .755; page = m['page']; ink = rubber; wood_ = pine2
    open_book(m, 1.62, -5.08, h, .07, 1, cover=2); open_book(m, 2.60, -3.76, h, -.12, 1, cover=0); open_book(m, 2.14, -4.92, h, .20, .9, cover=1)
    paper(page, 1.98, -5.12, h, turn=-.10, ink=ink, lines=7); paper(page, 2.02, -3.80, h, turn=.08, ink=ink, lines=5); paper(page, 2.10, -3.74, h + .002, turn=.35); paper(page, 2.72, -5.08, h, turn=.16, ink=ink, lines=9)
    for x, y, t in ((1.99, -5.02, .7), (2.08, -3.86, 2.2), (2.80, -5.16, 1.1)): pencil(yel, ink, wood_, x, y, h + .003, t)
    for i, (w_, d_, hh, t, c) in enumerate(((.17, .24, .034, .1, 1), (.155, .22, .028, -.12, 3), (.14, .20, .03, .22, 0))): shut_book(m, 2.42, -4.92, h + (0, .034, .062)[i], w_, d_, hh, t, c)
    for i, c in enumerate((2, 0, 3)): shut_book(m, 2.36 + .012 * i, -3.52, h + i * .031, .15, .215, .031, .5 + i * .13, c)
    mug(white, 1.28, -5.22, h, turn=.8, rim=rubber); mug(white, 2.98, -3.60, h, turn=2.2, rim=rubber)
    for a, b in ((0, 0), (.9, .4), (2.4, -.3)): o = pencil(yel, ink, wood_, 0, 0, 0, 0); [setattr(q, 'matrix_basis', Matrix.Translation((2.98 + .012 * math.cos(a), -3.60 + .012 * math.sin(a), h + .006)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(rad(-80), 4, 'Y') @ q.matrix_basis) for q in o]
    at(typewriter(page), 1.52, -3.74, h, -.10); at([box((-.110, -.145, 0), (.110, .145, .022), page, .002, 1)], 1.22, -4.0 + .02, h, .12) if False else None
    # blackboard on an easel, facing the tables
    bx, by = 2.50, -2.36; board = mat('blackboard', files=lesson(), size=1, rough=.62); tl = Matrix.Translation((bx, by, .92)) @ Matrix.Rotation(rad(-3), 4, 'Z') @ Matrix.Rotation(rad(-9), 4, 'X'); w, hh = .60, .84; eas = [face('board', [(-w, -.012, 0), (w, -.012, 0), (w, -.012, hh), (-w, -.012, hh)], board, 'lm'), box((-w, -.010, 0), (w, .008, hh), pine, 0)]; eas[0]['fine'] = .09
    eas += [box((-w - .05, -.022, -.05), (w + .05, .012, 0), pine, .004, 0), box((-w - .05, -.022, hh), (w + .05, .012, hh + .05), pine, .004, 0), box((-w - .05, -.022, 0), (-w, .012, hh), pine, .004, 2), box((w, -.022, 0), (w + .05, .012, hh), pine, .004, 2), box((-w - .05, -.085, -.065), (w + .05, -.018, -.050), pine, .003, 0)]
    for x, l_ in ((-.2, .07), (.1, .05), (.16, .03)): c = lathe([(0, 0), (.0055, 0), (.0055, l_), (0, l_)], china, seg=8); c.matrix_basis = Matrix.Translation((x, -.055, -.044)) @ Matrix.Rotation(rad(90), 4, 'Y'); eas.append(c)
    eas.append(box((.32, -.075, -.050), (.45, -.030, -.015), wool2, .004, 0))
    for s in (-1, 1): eas.append(box((s * .52 - .02, .012, -.93), (s * .52 + .02, .042, hh + .02), pine, .003, 2))
    for q in eas: q.matrix_basis = tl @ q.matrix_basis
    beam((bx - .05, by + .19, 1.62), (bx + .02, by + .70, 0), .035, .03, pine, up=(1, 0, 0)); solid(bx - .66, by - .15, bx + .66, by + .62)
    # far wall: the sewing machines in a plain dark frame, fire buckets, a broom; beside the entry the notice board, kept for the aerial view
    dark_f = mat('dark frame', 'plywood', .8, (.115, .070, .045), .6, grain='u', nscale=.5); flat_f = [(0, 0), (0, .024), (.004, .028), (.026, .028), (.030, .024), (.030, 0)]
    framed('trade', 'sewing', 'B', -2.02, 1.68, dark_f, dial, w=1.06, off=.092, border=.075, profile=flat_f)
    framed('machines', 'airbaseMachines', 'B', 2.02, 1.70, dark_f, dial, w=1.02, off=.092, border=.075, profile=flat_f)
    framed('classes', 'airbaseElectric', 'R', -3.90, 1.74, pine, dial, w=1.06, off=.092, border=.07, profile=flat_f)
    framed('flight', 'airbaseFlight', 'L', -3.90, 1.78, dark_f, dial, w=1.06, off=.092, border=.07, profile=flat_f)
    framed('aerial', 'airbaseThen', 'F', -2.02, 1.66, pine, china, w=.80, off=.092, border=.10, profile=flat_f)
    for k, f, t in (('classes', (1.58, -4.25, 1.62), (H, -3.90, 1.70)), ('flight', (-1.62, -4.15, 1.64), (-H, -3.90, 1.74)), ('machines', (1.94, L - 1.66, 1.62), (2.02, L, 1.68)), ('trade', (-1.96, L - 1.74, 1.62), (-2.02, L, 1.64))):
        if k in room['anchors']: room['anchors'][k]['view'] = {'from': three(f), 'to': three(t)}
    anchor('bench', (-3.05, -1.28, 1.25), (1, 0, 0), 1.9, 1.3, view=(-1.36, -1.02, 1.62), to=(-3.2, -1.30, 1.20), hit=(.6, 1.2, 2.2)); anchor('living', (2.1, 3.05, .55), (-1, 0, 0), 2, .8, view=(.10, 1.72, 1.62), to=(2.25, 3.25, .55), hit=(2.2, .8, 2.3))
    # notice board beside the entry, fire buckets under it on their rail
    fib = mat('fibreboard', 'painted_plaster_wall', .7, (.50, .37, .235), 1, nscale=.5); bu, bz, bw, bh_ = 2.20, 1.72, 1.24, .84; o = obj('board', [W('F', bu - bw / 2, .098, bz - bh_ / 2), W('F', bu + bw / 2, .098, bz - bh_ / 2), W('F', bu + bw / 2, .098, bz + bh_ / 2), W('F', bu - bw / 2, .098, bz + bh_ / 2)], [(0, 1, 2, 3)], fib); boxuv(o, 0); moulding('F', bu - bw / 2, bu + bw / 2, bz - bh_ / 2, bz + bh_ / 2, [(0, 0), (0, .022), (.004, .026), (.040, .026), (.044, .022), (.044, 0)], pine, off=.090, outside=True)
    card = mat('recognition card', files=silhouettes(), size=1, rough=.8); nts = mat('notices', files=notices(), size=1, rough=.92, res=1024)
    def pinned(x, z, w, hh, t, mm, q=None, curlup=.010):   # a sheet that hangs from one or two tacks and lifts a little at the bottom
        c_, s_ = math.cos(t), math.sin(t); u0, v0, u1, v1 = q or (0, 0, 1, 1); n = 5; P = [(a, b) for b in range(n + 1) for a in (0, 1)]; vv = [W('F', bu - (x + (a - .5) * w * c_ - (.5 - b / n) * hh * s_), .0992 + curlup * (b / n) ** 3 * (1 - .4 * a), bz + z + (a - .5) * w * s_ + (.5 - b / n) * hh * c_) for a, b in P]; f = [(2 * b, 2 * b + 2, 2 * b + 3, 2 * b + 1) for b in range(n)]; g = lambda i: (u0 + (u1 - u0) * P[i][0], v1 + (v0 - v1) * P[i][1] / n); k_ = obj('sheet', vv, f, mm, True, [g(i) for p_ in f for i in p_], 'vx'); k_['fine'] = .1
        for a in ((-.42, .42) if w > .25 else (0,)): standing(lathe([(.0055, 0), (.005, .002), (0, .0032)], brass_, seg=8), W('F', bu - (x + a * w * c_ - (hh / 2 - .012) * s_), .0992, bz + z + a * w * s_ + (hh / 2 - .012) * c_), (0, 1, 0))
    pinned(-.38, .01, .38, .535, .012, card); pinned(.03, .17, .34, .30, -.02, nts, (0, .5, .5, 1)); pinned(.38, .12, .24, .31, .035, nts, (.5, .5, 1, 1)); pinned(.02, -.20, .23, .23, .03, nts, (0, 0, .5, .5)); pinned(.34, -.24, .22, .20, -.04, nts, (.5, 0, 1, .5))
    slabw('F', 1.62, 2.86, .09, .115, 1.06, 1.15, pine2, .003, 0)
    for i in range(3):
        x = 1.82 + i * .42; o = [lathe([(.085, 0), (.09, .004), (.125, .225), (.130, .232), (.127, .236), (.120, .225), (.106, .15), (0, .15)], redp, seg=24), tube([(-.125, 0, .225), (-.09, 0, .33), (0, 0, .375), (.09, 0, .33), (.125, 0, .225)], .0032, zinc, 6)]; move(o, tuple(W('F', x, .245, .715)), R.uniform(-.1, .1)); tube([W('F', x, .115, 1.11), W('F', x, .20, 1.095), W('F', x, .245, 1.082), W('F', x, .265, 1.11)], .005, zinc, 6)
    # the radio on the shelf over the crates
    r_ = radio(); [q.__setitem__('fine', .06) for q in r_]; at(r_, *W('L', 1.06, .215, 1.803), rad(90) + .06)
    scan('wooden_broom', (2.98, L - .26, 0), rad(8), 1, 1500)
    # by the entry: coats on nails, a bench
    room['stand'] = {'p': [.15, 5.55], 'yaw': 0}
    finish({'enter': ((.15, -5.75, 1.62), (-.05, 1, 1.72), 76), 'bomber': ((-.72, -2.45, 1.60), (.18, 0, 2.74), 72), 'model': ((tx + 1.55, ty - 1.05, 1.62), (tx + .05, ty + .05, th), 55), 'study': ((.55, -5.55, 1.6), (2.3, -3.2, .95), 62), 'cots': ((.2, -.6, 1.5), (-2.6, 2.4, .7), 66), 'aerial': ((-2.02, -L + 1.3, 1.66), (-2.02, -L, 1.66), 60), 'trade': ((-1.96, L - 1.74, 1.6), (-2.02, L, 1.5), 66), 'machines': ((1.94, L - 1.66, 1.62), (2.02, L, 1.68), 60), 'classes': ((1.58, -4.25, 1.62), (H, -3.9, 1.7), 60), 'flight': ((-1.62, -4.15, 1.64), (-H, -3.9, 1.74), 60), 'bench': ((-1.36, -1.02, 1.62), (-3.2, -1.3, 1.15), 66), 'living': ((.1, 1.72, 1.62), (2.25, 3.25, .55), 64), 'surplus': ((-1.3, -.2, 1.5), (-2.8, .85, .6), 60), 'wash': ((1.2, .5, 1.5), (2.8, .6, .6), 60), 'sew': ((-1.9, 4.9, 1.25), (-2.1, 6.1, .75), 60), 'typing': ((1.05, -4.45, 1.3), (1.55, -3.74, .85), 48), 'left': ((-.1, 1.5, 1.5), (-2.2, 2.7, .5), 60), 'locker': ((-.3, 1.5, 1.0), (-1.15, 2.0, .35), 44), 'radio': ((-2.1, .5, 1.75), (-3.3, 1.0, 1.85), 44), 'cap': ((.55, 3.3, 1.1), (1.6, 3.8, .45), 50), 'board': ((2.1, -5.1, 1.6), (2.2, -L, 1.5), 62), 'trunk': ((-.35, 3.2, 1.2), (-1.2, 3.5, .3), 50), 'back': ((-.2, 5.4, 1.6), (.3, -5, 1.5), 74), 'plane': ((-1.9, -2.3, 2.3), (.1, -.05, 2.86), 48), 'camp': ((tx + .7, ty - .9, 1.25), (tx, ty + .05, th), 50)}, light=2048)
if __name__ == '__main__': build()
