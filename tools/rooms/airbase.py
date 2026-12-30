"""1947: a wartime barracks at the former Columbia Army Air Base, turned over to the opportunity school. Bare studs and trusses, iron cots, late sun
over the old runway, study tables where bunks were cleared, and a scale model of a B-25 hanging under the roof."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament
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
def skin():
    """Doped aluminium plate for the aircraft: plates of slightly different shade, lapped seams, rows of rivets. One tile is 36 cm of the model."""
    p = {k: f'{ART}/b25skin2_{k}.png' for k in 'dnr'}
    if all(os.path.exists(q) for q in p.values()): return p
    S = 1024; g = np.random.default_rng(3); c = np.full((S, S), 186., np.float32); r = np.full((S, S), .36, np.float32); h = np.zeros((S, S), np.float32); xs = [0, 190, 330, 540, 700, 860, S]; ys = [0, 150, 330, 480, 700, 850, S]
    for i in range(6):
        for j in range(6): t = g.normal(0, 1); c[ys[j]:ys[j + 1], xs[i]:xs[i + 1]] *= 1 + t * .035; r[ys[j]:ys[j + 1], xs[i]:xs[i + 1]] += t * .022
    for q in xs[:-1]: c[:, q:q + 2] *= .62; h[:, q:q + 2] -= 1
    for q in ys[:-1]: c[q:q + 2] *= .62; h[q:q + 2] -= 1
    for q in xs[:-1]:
        for y in range(6, S, 12): c[y:y + 2, (q + 8) % S:(q + 8) % S + 2] *= .80; h[y:y + 2, (q + 8) % S:(q + 8) % S + 2] += .8
    for q in ys[:-1]:
        for x in range(6, S, 12): c[(q + 8) % S:(q + 8) % S + 2, x:x + 2] *= .80; h[(q + 8) % S:(q + 8) % S + 2, x:x + 2] += .8
    a, b = ornament.noise(S, S, 4, g, 6), np.asarray(Image.fromarray(g.random((S, 40), np.float32)).resize((S, S), Image.BICUBIC)) - .5; c *= 1 + a * .035 + b * .012; r += a * .10 + b * .03
    Image.fromarray(np.dstack([c, c * 1.0, c * .985]).clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(h, .22).save(p['n']); Image.fromarray(np.dstack([np.full((S, S), 255.), r.clip(.16, .8) * 255, np.full((S, S), 255.)]).astype(np.uint8)).save(p['r']); return p
def roundel():
    """The national marking of 1947: white star on a blue disc between white bars with a red stripe."""
    def draw(im, d):
        W_, H_ = im.size; blue, white, red = (24, 32, 58), (206, 203, 192), (128, 30, 28); im.paste(blue, (0, 0, W_, H_)); c = (W_ / 2, H_ / 2); u = H_ / 2 / 1.125; d.rectangle((c[0] - 2 * u, c[1] - .25 * u, c[0] + 2 * u, c[1] + .25 * u), fill=white); d.rectangle((c[0] - 2 * u, c[1] - u / 12, c[0] + 2 * u, c[1] + u / 12), fill=red)
        d.ellipse((c[0] - u, c[1] - u, c[0] + u, c[1] + u), fill=blue); d.polygon([(c[0] + (u if k % 2 == 0 else u * .382) * math.sin(k * math.pi / 5), c[1] - (u if k % 2 == 0 else u * .382) * math.cos(k * math.pi / 5)) for k in range(10)], fill=white)
        a = np.asarray(im, np.float32) * (1 + ornament.noise(H_, W_, 4, np.random.default_rng(5), 5)[..., None] * .20); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return sheet('roundel47', 768, 408, draw)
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
def cot(x, y, turn, made=True, seed=0, extra=None):
    """Folding steel cot, 76 x 193 cm. made: taut wool over a white sheet, a spare blanket at the foot. Otherwise stripped: springs, mattress folded back."""
    q = random.Random(seed); o = []; w, l, z = .38, .965, .40
    for s, h in ((1, .98), (-1, .74)):
        yy = s * l; o.append(tube([(-w, yy, .012), (-w, yy, h * .55), (-w, yy, h - .09), (-w + .025, yy, h - .025), (-w + .09, yy, h), (0, yy, h), (w - .09, yy, h), (w - .025, yy, h - .025), (w, yy, h - .09), (w, yy, h * .55), (w, yy, .012)], .0135, steel, 7, k=1)); o.append(tube([(-w, yy, z + .10), (w, yy, z + .10)], .008, steel, 6)); o += [tube([(k * w * .5, yy, z + .10), (k * w * .5, yy, h - .004)], .006, steel, 6) for k in (-1, 0, 1)]
        for k in (-1, 1): o.append(lathe([(.021, 0), (.020, .014), (.013, .022)], rubber, (k * w, yy, 0), 8))
    for k in (-1, 1): e = k * (w - .018); o += [box((e - .002, -l, z - .036), (e + .002, l, z), steel, 0, 1), box((min(e, e - k * .03), -l, z - .004), (max(e, e - k * .03), l, z), steel, 0, 1)]
    if made:
        o += bedding(0, .75, .77, .38, z + .125, .10, linen, .35, folds=.005, nu=14, nv=4, seed=seed, foot=False, ragged=.004, thick=.045)
        o += bedding(0, -.19, .785, 1.50, z + .137, .185, wool, .42, folds=.0095, nu=18, nv=17, seed=seed + 1, ragged=.012, thick=.05); o += bedding(0, .615, .842, .17, z + .152, .16, linen, .35, folds=.003, nu=20, nv=3, seed=seed + 2, foot=False, ragged=.01, thick=.05)
        o += pillow(q.uniform(-.02, .02), .775, z + .128, .60, .36, .12, linen, q.uniform(-.05, .05), rad(4), seed)
        t = q.uniform(-.05, .05); zz = z + .142
        for i in range(3): b = box((-.27 + q.uniform(-.006, .006), -.17 + q.uniform(-.006, .006), 0), (.27 + q.uniform(-.006, .006), .17 + q.uniform(-.006, .006), .026), wool if seed % 2 else wool2, .0125, 0); b['fine'] = .3; o += [move(b, (0, -.68, zz + i * .025), t)]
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
def locker(x, y, turn, tone=0):
    """Plywood foot locker with pressed-steel corners, lid on top."""
    m_ = (olive, olive2)[tone]; w, d, h = .39, .20, .33; o = [box((-w, -d, .022), (w, d, .235), m_, .004, 0), box((-w - .002, -d - .002, .239), (w + .002, d + .002, h), m_, .005, 0)]; o[0]['fine'] = o[1]['fine'] = .11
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
    o = []; alu, od, per, frame_, black, red_ = bm_['alu'], bm_['olive'], bm_['glass'], bm_['frame'], bm_['black'], bm_['yellow']; S = MATS[alu.name][0] / k * 1.0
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
        return 0
    loft([[P(x, a) for a in A] for x in xs], xs, [alu, per, od], fm); r_ = .020 / 1
    def rib(pts, r=.022, m_=None, cl=False): o.append(tube(pts, r, m_ or frame_, 6, closed=cl, k=1))
    for x in (.20, .52, 1.0, 1.34): rib([P(x, a) for a in A], cl=True)
    for d in (0, 45, 90, 135, 180, 225, 315): rib([P(x, rad(d)) for x in xs[1:9]])
    for d in (28, 62, 90, 118, 152): rib([P(x, rad(d)) for x in (2.35, 2.55, 2.8, 3.05)] + ([P(x, rad(d)) for x in (3.3, 3.62)] if d != 90 else []))
    for x in (2.35, 3.05, 3.62): rib([P(x, rad(a)) for a in range(28, 153, 8)])
    for x in (15.2, 15.6, 15.95): rib([P(x, rad(a)) for a in range(15, 166, 10)])
    for d in (15, 50, 90, 130, 165): rib([P(x, rad(d)) for x in (15.2, 15.5, 15.75, 15.95)])
    # turret, waist windows, guns, aerial
    o.append(standing(lathe([(.50, 0), (.50, .06), (.47, .20), (.40, .36), (.28, .48), (.14, .545), (0, .56)], per, seg=24), (5.05, 0, 1.13), (0, 0, 1))); o.append(standing(lathe([(.53, -.06), (.53, .04), (.505, .05)], alu, seg=24), (5.05, 0, 1.13), (0, 0, 1))); rib([(5.05 + .50 * math.cos(a), 0, 1.13 + .56 * math.sin(a)) for a in [rad(q) for q in range(0, 181, 15)]], .02)
    for s in (-1, 1): rib([(4.75, s * .15, 1.40), (3.55, s * .15, 1.47)], .028, black); rib([(15.9, s * .09, .50), (16.75, s * .09, .48)], .025, black)
    rib([(.12, 0, -.40), (-.55, 0, -.43)], .026, black); rib([(.35, -.22, -.05), (-.25, -.22, -.05)], .022, black)
    for s in (-1, 1):
        for z in (-.38, -.62): rib([(2.0, s * .72, z), (1.05, s * .76, z)], .03, black); o.append(standing(lathe([(.02, .75), (.085, .65), (.095, .3), (.08, 0), (0, 0)], alu, seg=10), (2.35, s * .70, z), (-1, 0, 0)))
        a0, a1 = 8, 40; c = [(10.0, a0), (10.0, a1), (11.15, a1 + 2), (11.15, a0 + 2)]; pr = lambda x, d, off=.012: V(P(x, rad(d if s > 0 else 180 - d))) + V((0, s * off, 0)); q = [pr(*c_) for c_ in c]; w_ = obj('waist', q, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], per, coll='vx'); boxuv(w_); o.append(w_); rib(q, .022, cl=True); g = pr(10.5, 25, .0); rib([g, g + V((-.55, s * .75, -.05))], .025, black)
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
        loft([foil(le, c_, s * y, z, t, lift=.05) for y, le, c_, z, t in G], [g[0] for g in G], alu, smooth=50)
        for y0, y1 in ((4.1, 6.6), (6.7, 9.6)):   # hinge line of flap and aileron
            q = []; 
            for y in (y0, (y0 + y1) / 2, y1): le, c_, z, t = (pchip([g[0] for g in G], [g[i] for g in G], y) for i in (1, 2, 3, 4)); q.append((le + .76 * c_, s * y, z + .040 * c_ + .012 - .76 * c_ * .05 + (.02 * .73 * c_)))
            rib(q, .012, black)
        # nacelle, running back past the trailing edge
        yc = s * 2.95; zc = .20; prof = [(4.95, .655, zc), (5.3, .665, zc), (6.2, .66, zc - .02), (7.2, .60, zc - .03), (8.2, .50, zc + .02), (9.2, .36, zc + .08), (10.0, .20, zc + .13), (10.45, .08, zc + .15), (10.55, .01, zc + .15)]; X_ = [4.95, 5.3, 5.8, 6.4, 7.0, 7.6, 8.2, 8.8, 9.4, 10.0, 10.3, 10.45, 10.55]
        loft([[(x, yc + pchip([p[0] for p in prof], [p[1] for p in prof], x) * math.cos(a) * .94, pchip([p[0] for p in prof], [p[2] for p in prof], x) + pchip([p[0] for p in prof], [p[1] for p in prof], x) * math.sin(a)) for a in [math.tau * j / 18 for j in range(18)]] for x in X_], X_, alu)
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
    tz = .86; T_ = [(0, 13.55, 1.95), (.5, 13.60, 1.90), (3.32, 13.85, 1.62)]; tf = [foil(le, c_, y, tz, .10, 8, 0) for y, le, c_ in [(-y, a, b) for y, a, b in T_[::-1]] + T_[1:]]; loft(tf, [g[0][1] for g in tf], alu, smooth=50); rib([(14.90, -3.2, tz + .065), (14.90, 3.2, tz + .065)], .012, black)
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
    o = []; q = random.Random(4); w, l = .60, 1.05; cream, roofm, dark, road, turf, tarmac = cm_['wall'], cm_['roof'], cm_['pane'], cm_['road'], cm_['turf'], cm_['tarmac']
    o.append(box((-w, -l, -.045), (w, l, 0), pine2, .003, 1)); [o.append(box(a, b, pine, .003)) for a, b in (((-w - .022, -l - .022, -.06), (-w, l + .022, .014)), ((w, -l - .022, -.06), (w + .022, l + .022, .014)), ((-w, -l - .022, -.06), (w, -l, .014)), ((-w, l, -.06), (w, l + .022, .014)))]
    def flat(x0, y0, x1, y1, h, m_): a = obj('ground', [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [(0, 1, 2, 3)], m_, coll='vx'); a['fine'] = .11; o.append(boxuv(a, 1)); return a
    flat(-w, -l, w, l, .0010, turf); flat(-.055, -l, .055, .40, .0020, road); flat(-w, .40, w, .47, .0021, road); flat(-w, .60, w, .98, .0020, tarmac); flat(-w, .70, w, .705, .0026, cream)
    for y in (-.72, -.36, 0): flat(-w + .06, y - .012, w - .06, y + .012, .0024, road)
    def house(x, y, a, b, h, rise, t=0, win=9, m_=None, stack=True):
        """Long side along y before turning."""
        p = [box((-a, -b, 0), (a, b, h), m_ or cream, 0, 1)]; e = .006; ov = .008; v = [(-a - ov, -b - ov, h - .003), (0, -b - ov, h + rise), (a + ov, -b - ov, h - .003), (-a - ov, b + ov, h - .003), (0, b + ov, h + rise), (a + ov, b + ov, h - .003)]; g = obj('roof', v + [(x_, y_, z_ + .004) for x_, y_, z_ in v], [(0, 1, 4, 3), (1, 2, 5, 4), (6, 9, 10, 7), (7, 10, 11, 8), (0, 6, 7, 1), (1, 7, 8, 2), (3, 4, 10, 9), (4, 5, 11, 10), (0, 3, 9, 6), (2, 8, 11, 5)], roofm, coll='vx'); bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(g.data); bm.free(); p.append(boxuv(g, 1))
        for s in (-1, 1):
            g = obj('gable', [(-a, s * b, h - .001), (a, s * b, h - .001), (0, s * b, h + rise - .002)], [(0, 1, 2) if s < 0 else (2, 1, 0)], m_ or cream, coll='vx'); p.append(boxuv(g, 0)); d = obj('door', [(-.007, s * (b + .0006), .001), (.007, s * (b + .0006), .001), (.007, s * (b + .0006), .026), (-.007, s * (b + .0006), .026)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], dark, coll='vx'); p.append(boxuv(d))
            vv, ff = [], []
            for i in range(win): y_ = -b + (i + .5) * 2 * b / win; k_ = len(vv); xx = s * (a + .0006); vv += [(xx, y_ - .0045, h * .38), (xx, y_ + .0045, h * .38), (xx, y_ + .0045, h * .74), (xx, y_ - .0045, h * .74)]; ff.append((k_, k_ + 1, k_ + 2, k_ + 3) if s > 0 else (k_ + 3, k_ + 2, k_ + 1, k_))
            p.append(boxuv(obj('panes', vv, ff, dark, coll='vx')))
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
    # flagpole and pines of lichen on wire
    o.append(tube([(0.085, .33, 0), (.085, .33, .16)], .0014, cm_['white'], 5)); vs, fs, tv, tf = [], [], [], []
    def pine_(x, y, h):
        for lv in range(7):
            r = h * (.21 - .022 * lv) * q.uniform(.85, 1.15); zz = h * (.34 + .088 * lv)
            for _ in range(9): a = q.random() * math.tau; d = V((math.cos(a), math.sin(a), q.uniform(-.15, .5))); c = V((x, y, zz)) + d * r * q.uniform(.25, .8); e = V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(); g_ = d.cross(e).normalized() * r * .36; k_ = len(vs); vs.extend([c - g_, c + g_ * .9, c + d * r * .45 + V((0, 0, r * .25))]); fs.append((k_, k_ + 1, k_ + 2))
        o.append(tube([(x, y, 0), (x + h * .02, y, h * .9)], h * .014, cm_['trunk'], 4))
    for i in range(46):
        s = q.choice((-1, 1)); 
        if i < 30: x, y = s * q.uniform(.555, .59), q.uniform(-1.02, .38)
        elif i < 40: x, y = q.uniform(-.56, .56), q.uniform(-1.035, -1.02) + .01
        else: x, y = q.choice(((.10, .34), (-.15, .36), (.27, .36), (.52, .30), (-.55, .54), (.36, .55))); x += q.uniform(-.015, .015); y += q.uniform(-.015, .015)
        pine_(x, y, q.uniform(.075, .125))
    t = obj('needles', vs, fs, cm_['pine'], False, coll='vx'); t['fine'] = 1; o.append(boxuv(t)); return move(o, (cx, cy, z), turn)

def build():
    global H, L, EAVE, RIDGE, steel, zinc, rubber, linen, wool, wool2, tick, hard, olive, olive2, leather, enamel, white, bulb, china, pine, pine2, black_, bm_, cm_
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
    bm_ = {'alu': mat('aircraft skin', files=skin(), size=.36, metal=1.0, color=(1.15, 1.15, 1.15)), 'olive': olive, 'glass': mat('perspex', color=(.035, .045, .05), rough=.05), 'frame': zinc, 'black': rubber, 'yellow': yel, 'case': hard, 'burnt': hard, 'star': mat('insignia', files=roundel(), size=1, rough=.5, res=1024)}
    cm_ = {'wall': mat('card cream', color=(.60, .54, .40), rough=.85), 'white': china, 'roof': mat('card roof', color=(.085, .092, .085), rough=.9), 'pane': bm_['glass'], 'road': mat('model road', files=ground('modelroad', (152, 132, 100), .12, .10, 3), size=.5, res=512), 'turf': mat('model turf', files=ground('modelturf', (92, 98, 52), .30, .30, 4), size=.5, res=512), 'tarmac': mat('model tarmac', color=(.10, .10, .098), rough=.9), 'pine': mat('lichen', color=(.050, .080, .030), rough=1, double=True), 'trunk': leather}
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
    sc = [lathe([(0, .0), (.10, 0), (.105, .02), (.135, .20), (.15, .27), (.144, .27), (.128, .20), (.09, .16), (0, .16)], black_, seg=24)]; sc.append(tube([(-.145, 0, .26), (-.10, 0, .38), (0, 0, .43), (.10, 0, .38), (.145, 0, .26)], .004, zinc, 6)); move(sc, (sx + .30, sy - .30, .066) if False else (sx + .78, sy + .22, 0), .4)
    for i in range(26):
        r = R.uniform(.018, .036); a, d = R.random() * math.tau, R.random() ** .5 * .10; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r); o = bpy.context.object; o.scale = (1, R.uniform(.7, 1.2), R.uniform(.6, .9)); bpy.context.view_layer.update(); o.matrix_basis = Matrix.Translation((sx + .78 + d * math.cos(a), sy + .22 + d * math.sin(a), .185 + (.12 - d) * .4 + R.uniform(0, .03))) @ Matrix.Rotation(R.random() * 6, 4, (.3, .5, .8)) @ o.matrix_basis; o.data.materials.append(coal); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o['bake'] = 'vx'; o['fine'] = 1; boxuv(o)
    # cots, heads to the walls, lockers at their feet
    for i, y in enumerate((-1.75, -.10, 1.55, 3.10, 4.65)): cot(-H + 1.10, y, rad(90) + R.uniform(-.012, .012), i != 1, 10 + i); locker(-1.12, y + R.uniform(-.05, .05), rad(90) + R.uniform(-.05, .05), i % 2); solid(-H, y - .42, -.90, y + .42)
    for i, y in enumerate((.62, 2.15, 3.70, 5.20)): cot(H - 1.10, y, rad(-90) + R.uniform(-.012, .012), i != 2, 20 + i); locker(1.12, y + R.uniform(-.05, .05), rad(-90) + R.uniform(-.05, .05), (i + 1) % 2); solid(.90, y - .42, H, y + .42)
    brown_ = leather
    for x, y, t in ((-1.86, -1.56, .3), (-1.90, 1.74, -.2), (-1.72, 4.42, .15), (1.84, .84, math.pi - .2), (1.78, 5.02, math.pi + .25)): shoes(x, y, rad(-90) + t, brown_ if y > 1 else leather, rubber)
    for x, y, t, mm in ((-H + .135, 1.42, rad(90), linen), (H - .135, .74, rad(90), khaki), (-H + .135, 4.78, rad(90), khaki)): towel(x, y, .982, t, mm)
    open_book(m, -1.98, 1.44, .540, rad(-70), 1, cover=0); paper(m['page'], -2.02, 1.78, .541, turn=rad(-55), ink=rubber, lines=8); pencil(yel, rubber, pine2, -1.90, 1.70, .546, rad(40))
    shut_book(m, 1.10, 2.10, .332, .14, .20, .03, .5, 1); shut_book(m, 1.11, 2.11, .362, .13, .185, .026, .2, 3); mug(white, -1.10, 3.22, .332, turn=1.9, rim=rubber)
    # shelves and what hangs from them
    for s, us in (('L', (-1.30, 1.30, 3.90)), ('R', (1.30, 3.90))):
        for j, u in enumerate(us):
            shelf(s, u - .60, u + .60); q = random.Random(int(u * 10) + (s == 'R'))
            for i in range(q.choice((2, 2, 3))): b = [box((-.14, -.17, 0), (.14, .17, .028), (khaki, linen, wool2, denim)[q.randrange(4)], .013) for _ in range(2)]; move(b[1], (.004, -.006, .027), .04); c = W(s, u - .42 + i * .32, .235, 1.803); move(b, tuple(c), q.uniform(-.08, .08))
            p = W(s, u + .42, .23, 1.803); [shut_book(m, p.x, p.y, 1.803 + k * .028, .13, .19, .027, q.uniform(-.2, .2), q.randrange(4)) for k in range(2)]
            x_ = u - .50
            for i in range(q.choice((3, 4, 5))): x_ += q.uniform(.11, .23); hung(s, x_, 1.708, (khaki, denim, wool2, khaki, linen, dark_)[(i * 2 + int(u * 3)) % 6], long=q.uniform(.60, .80), seed=q.randrange(999))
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
    for x, y, t in ((1.62, -5.62, .06), (2.62, -5.66, -.10), (1.50, -4.33, -.16), (2.05, -4.24, .10), (2.72, -4.30, .04)): chair(x, y, rad(180) + t if False else t)
    h = .755; page = m['page']; ink = rubber; wood_ = pine2
    open_book(m, 1.62, -5.08, h, .07, 1, cover=2); open_book(m, 2.60, -3.76, h, -.12, 1, cover=0); open_book(m, 1.55, -3.80, h, .20, .9, cover=1)
    paper(page, 1.98, -5.12, h, turn=-.10, ink=ink, lines=7); paper(page, 2.02, -3.80, h, turn=.08, ink=ink, lines=5); paper(page, 2.10, -3.74, h + .002, turn=.35); paper(page, 2.72, -5.08, h, turn=.16, ink=ink, lines=9)
    for x, y, t in ((1.99, -5.02, .7), (2.08, -3.86, 2.2), (2.80, -5.16, 1.1)): pencil(yel, ink, wood_, x, y, h + .003, t)
    for i, (w_, d_, hh, t, c) in enumerate(((.17, .24, .034, .1, 1), (.155, .22, .028, -.12, 3), (.14, .20, .03, .22, 0))): shut_book(m, 2.42, -4.92, h + (0, .034, .062)[i], w_, d_, hh, t, c)
    for i, c in enumerate((2, 0, 3)): shut_book(m, 1.24 + .012 * i, -3.52, h + i * .031, .15, .215, .031, .5 + i * .13, c)
    mug(white, 1.28, -5.22, h, turn=.8, rim=rubber); mug(white, 2.98, -3.60, h, turn=2.2, rim=rubber)
    for a, b in ((0, 0), (.9, .4), (2.4, -.3)): o = pencil(yel, ink, wood_, 0, 0, 0, 0); [setattr(q, 'matrix_basis', Matrix.Translation((2.98 + .012 * math.cos(a), -3.60 + .012 * math.sin(a), h + .006)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(rad(-80), 4, 'Y') @ q.matrix_basis) for q in o]
    # blackboard on an easel, facing the tables
    bx, by = 2.50, -2.36; board = mat('blackboard', files=lesson(), size=1, rough=.62); tl = Matrix.Translation((bx, by, .92)) @ Matrix.Rotation(rad(-3), 4, 'Z') @ Matrix.Rotation(rad(-9), 4, 'X'); w, hh = .60, .84; eas = [face('board', [(-w, -.012, 0), (w, -.012, 0), (w, -.012, hh), (-w, -.012, hh)], board, 'lm'), box((-w, -.010, 0), (w, .008, hh), pine, 0)]; eas[0]['fine'] = .09
    eas += [box((-w - .05, -.022, -.05), (w + .05, .012, 0), pine, .004, 0), box((-w - .05, -.022, hh), (w + .05, .012, hh + .05), pine, .004, 0), box((-w - .05, -.022, 0), (-w, .012, hh), pine, .004, 2), box((w, -.022, 0), (w + .05, .012, hh), pine, .004, 2), box((-w - .05, -.085, -.065), (w + .05, -.018, -.050), pine, .003, 0)]
    for x, l_ in ((-.2, .07), (.1, .05), (.16, .03)): c = lathe([(0, 0), (.0055, 0), (.0055, l_), (0, l_)], china, seg=8); c.matrix_basis = Matrix.Translation((x, -.055, -.044)) @ Matrix.Rotation(rad(90), 4, 'Y'); eas.append(c)
    eas.append(box((.32, -.075, -.050), (.45, -.030, -.015), wool2, .004, 0))
    for s in (-1, 1): eas.append(box((s * .52 - .02, .012, -.93), (s * .52 + .02, .042, hh + .02), pine, .003, 2))
    for q in eas: q.matrix_basis = tl @ q.matrix_basis
    beam((bx - .05, by + .19, 1.62), (bx + .02, by + .70, 0), .035, .03, pine, up=(1, 0, 0)); solid(bx - .66, by - .15, bx + .66, by + .62)
    # far wall: the sewing machines in a plain dark frame, fire buckets, a broom; beside the entry the notice board, kept for the aerial view
    framed('trade', 'sewing', 'B', -2.02, 1.68, mat('dark frame', 'plywood', .8, (.115, .070, .045), .6, grain='u', nscale=.5), mat('mount card', color=(.60, .555, .45), rough=.95), w=1.06, off=.092, border=.075, profile=[(0, 0), (0, .024), (.004, .028), (.026, .028), (.030, .024), (.030, 0)])
    if not framed('aerial', 'baseThen', 'F', -2.02, 1.74, pine, china, h=.86, off=.092, border=.05, profile=[(0, 0), (0, .022), (.004, .026), (.040, .026), (.044, .022), (.044, 0)]):
        fib = mat('fibreboard', 'painted_plaster_wall', .7, (.50, .37, .235), 1, nscale=.5); bu, bz, bw, bh = -2.02, 1.74, 1.16, .86; o = obj('board', [W('F', bu - bw / 2, .098, bz - bh / 2), W('F', bu + bw / 2, .098, bz - bh / 2), W('F', bu + bw / 2, .098, bz + bh / 2), W('F', bu - bw / 2, .098, bz + bh / 2)], [(0, 1, 2, 3)], fib); boxuv(o, 0); moulding('F', bu - bw / 2, bu + bw / 2, bz - bh / 2, bz + bh / 2, [(0, 0), (0, .022), (.004, .026), (.040, .026), (.044, .022), (.044, 0)], pine, off=.090, outside=True)
        anchor('aerial', tuple(W('F', bu, .100, bz)), (0, 1, 0), bw, bh, view=(bu + .15, -L + 1.3, 1.66), to=(bu, -L, bz))
        card = mat('recognition card', files=silhouettes(), size=1, rough=.8); note = page; pin = rubber
        def pinned(x, z, w, hh, t, mm):
            c, q = math.cos(t), math.sin(t); face('sheet', [W('F', bu - (x + a * c - b * q), .0990, bz + z + a * q + b * c) for a, b in ((-w / 2, -hh / 2), (w / 2, -hh / 2), (w / 2, hh / 2), (-w / 2, hh / 2))], mm, 'vx'); face('tack', [W('F', bu - (x + .004 * math.cos(a) - (hh / 2 - .012) * q), .0994, bz + z + .004 * math.sin(a) + (hh / 2 - .012) * c) for a in (0, math.pi / 2, math.pi, -math.pi / 2)], pin, 'vx')
        pinned(-.32, .03, .42, .59, .012, card); pinned(.10, .16, .19, .26, -.03, note); pinned(.35, .11, .20, .27, .045, note); pinned(.22, -.19, .21, .14, .02, note)
    room['anchors']['aerial']['view']['from'] = three((-1.87, -L + 1.3, 1.66))   # between the wall and the camp model
    slabw('B', 1.25, 2.75, .09, .115, 1.50, 1.60, pine2, .003, 0)
    for i in range(4):
        x = 1.42 + i * .37; o = [lathe([(.085, 0), (.09, .004), (.125, .225), (.130, .232), (.127, .236), (.120, .225), (.106, .15), (0, .15)], redp, seg=24), tube([(-.125, 0, .225), (-.09, 0, .33), (0, 0, .375), (.09, 0, .33), (.125, 0, .225)], .0032, zinc, 6)]; move(o, tuple(W('B', x, .245, 1.165)), R.uniform(-.1, .1)); tube([W('B', x, .115, 1.56), W('B', x, .20, 1.545), W('B', x, .245, 1.532), W('B', x, .265, 1.56)], .005, zinc, 6)
    scan('wooden_broom', (2.98, L - .26, 0), rad(8), 1, 1500)
    # by the entry: coats on nails, a bench
    room['stand'] = {'p': [.15, 5.55], 'yaw': 0}
    finish({'enter': ((.15, -5.75, 1.62), (-.05, 1, 1.72), 76), 'bomber': ((-.72, -2.45, 1.60), (.18, 0, 2.74), 72), 'model': ((tx + 1.55, ty - 1.05, 1.62), (tx + .05, ty + .05, th), 55), 'study': ((.55, -5.55, 1.6), (2.3, -3.2, .95), 62), 'cots': ((.2, -.6, 1.5), (-2.6, 2.4, .7), 66), 'aerial': ((-1.87, -L + 1.3, 1.66), (-2.02, -L, 1.74), 60), 'trade': ((-1.87, L - 1.3, 1.6), (-2.02, L, 1.68), 60), 'back': ((-.2, 5.4, 1.6), (.3, -5, 1.5), 74), 'plane': ((-1.9, -2.3, 2.3), (.1, -.05, 2.86), 48), 'camp': ((tx + .7, ty - .9, 1.25), (tx, ty + .05, th), 50)}, light=2048)
if __name__ == '__main__': build()
