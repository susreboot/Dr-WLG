"""1957: the lounge of a public school building. Terrazzo, sea-green plaster, a long steel window with venetian blinds, a sofa, a television set, and one hundred pencils."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament, century_maps as cm
start('century', 7, 8, 3.3, ambience='lounge', exposure=1.9); H, L, T = 3.5, 4, 3.3; art = f'{CACHE}/art'; os.makedirs(art, exist_ok=True)
sky('eilenriede_park', 5, turn=math.radians(180), view_exposure=1.0, tint=(1, .97, .92)); sun((.80, -.24, -.335), 80, (1, .82, .58), .3)
MARKS = [(0, 'Born', '1883'), (9, 'Loses her mother', ''), (19, 'College graduate', '1903'), (32, 'First night school', '1915'), (37, 'Tamassee', '1921'), (47, 'Clemson', '1931'), (63, 'The air base', '1947'), (73, 'Retires', '1957'), (90, 'Hall of Fame', '1974'), (100, 'Dies', '1984')]   # as in js/content.js

# ---------- drawn surfaces ----------
def noise(n, cells, r, o=4): return ornament.noise(n, n, cells, r, o)
def tube(pts, r, material, seg=10, coll='vx', closed=False, k=5):
    """Round bar along a smooth curve through pts. Same as the kit's, built straight as a mesh because this room has hundreds."""
    P = [V(p) for p in pts]; n = len(P); C = []; k = 1 if n == 2 else k; seg = max(5, seg)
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
    if MATS[material.name][1] == 'v': uv = [(b, a) for a, b in uv]
    o = obj('tube', v, f, material, True, uv, coll); o.data.set_sharp_from_angle(angle=math.radians(50)); return o

def page_maps(S=512):
    """Good book paper gone a little warm: faint fibres and foxing, nothing that looks like plaster."""
    p = f'{art}/bookpaper_d.png'
    if not os.path.exists(p): r = np.random.default_rng(6); a = np.array((226, 212, 180))[None, None] * (1 + noise(S, 3, r, 4) * .07 + r.normal(0, .008, (S, S)))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p)
    return {'d': p}
def terrazzo(S=2048):
    """Marble chips ground flush in a pale cement: three sizes, five colours, edges broken, a waxed polish."""
    from PIL import ImageDraw
    out = {m: f'{art}/terrazzo2_{m}.png' for m in 'dr'}
    if all(os.path.exists(p) for p in out.values()): return out
    pr = random.Random(5); r = np.random.default_rng(5); im = Image.new('RGB', (S, S), '#b9b2a0'); m = Image.new('L', (S, S), 0); d, e = ImageDraw.Draw(im), ImageDraw.Draw(m); pal = ['#e4decf'] * 5 + ['#8d948a'] * 3 + ['#4a4a45'] * 2 + ['#a5846a'] * 2 + ['#6f8374'] * 2 + ['#d2c4a6'] * 3
    for size, count in ((17, 2600), (10, 7500), (5, 16000)):
        for i in range(count):
            x, y, s, a = pr.random() * S, pr.random() * S, size * pr.uniform(.5, 1.25), pr.random() * 6.28; k = pr.randint(5, 7); q = [(s * pr.uniform(.65, 1.1) * math.cos(j * math.tau / k), s * pr.uniform(.45, .85) * math.sin(j * math.tau / k)) for j in range(k)]; c = tuple(int(v * pr.uniform(.88, 1.08)) for v in ornament.rgb(pr.choice(pal))); c = tuple(min(255, v) for v in c)
            for ox in ((0, S) if x < 30 else (0, -S) if x > S - 30 else (0,)):
                for oy in ((0, S) if y < 30 else (0, -S) if y > S - 30 else (0,)): p = [(x + ox + u * math.cos(a) - v * math.sin(a), y + oy + u * math.sin(a) + v * math.cos(a)) for u, v in q]; d.polygon(p, fill=c); e.polygon(p, fill=255)
    for _ in range(5):   # hairline cracks, darkened by years of mopping
        x, y, t = pr.random() * S, pr.random() * S, pr.random() * 6.28; q = [(x, y)]
        for _ in range(pr.randint(14, 34)): t += pr.uniform(-.5, .5); x += 13 * math.cos(t); y += 13 * math.sin(t); q.append((x, y))
        d.line(q, fill='#6e6656', width=2)
    sc = Image.new('L', (S, S), 0); g = ImageDraw.Draw(sc)
    for _ in range(46): x, y, t, l = pr.random() * S, pr.random() * S, pr.gauss(1.57, .7), pr.uniform(12, 90); c = pr.uniform(-.25, .25); g.line([(x + l * k / 6 * math.cos(t + c * k / 6), y + l * k / 6 * math.sin(t + c * k / 6)) for k in range(7)], fill=pr.randint(40, 130), width=pr.randint(2, 6))   # heel marks
    from PIL import ImageFilter
    scuff = np.asarray(sc.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255; wear = noise(S, 3, r, 6); a = np.asarray(im, np.float32) * (1 - .55 * scuff[..., None]) * (1 + wear * .16 + r.normal(0, .015, (S, S)))[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out['d']); Image.fromarray(np.dstack([np.full((S, S), 255.), (.30 - np.asarray(m, np.float32) / 255 * .05 + wear * .26 + scuff * .3).clip(.15, .8) * 255, np.zeros((S, S))]).astype(np.uint8)).save(out['r']); return out
def acoustic(S=1024):
    """Two by two 12-inch fibre tiles with drilled holes and bevelled joints."""
    from PIL import ImageDraw
    out = {m: f'{art}/acoustic_{m}.png' for m in 'dn'}
    if all(os.path.exists(p) for p in out.values()): return out
    pr = random.Random(3); r = np.random.default_rng(3); h = Image.new('L', (S, S), 200); d = ImageDraw.Draw(h); t = S // 2
    for i in range(2):
        for j in range(2):
            for a in range(13):
                for b in range(13): x, y = i * t + (a + 1) * t / 14, j * t + (b + 1) * t / 14; q = 3.4; d.ellipse((x - q, y - q, x + q, y + q), fill=20)
    for i in range(2):
        for w, c in ((5, 120), (2, 40)): d.rectangle((i * t - w, 0, i * t + w - 1, S), fill=c); d.rectangle((0, i * t - w, S, i * t + w - 1), fill=c); d.rectangle((S - w, 0, S, S), fill=c); d.rectangle((0, S - w, S, S), fill=c)
    g = np.asarray(h, np.float32) / 255; tone = np.repeat(np.repeat(np.array([[1, .97], [.98, 1.01]]), t, 0), t, 1); a = np.array((214, 208, 190))[None, None] * (.35 + .65 * (g / .784)[..., None]) * tone[..., None] * (1 + noise(S, 4, r, 5) * .05)[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out['d']); ornament.relief(g, 1.6).save(out['n']); return out
def cloth_maps(name, a, b, S=512, seed=1):
    """Coarse two-tone upholstery weave of the fifties."""
    p = {m: f'{art}/{name}_{m}.png' for m in 'dn'}
    if not all(os.path.exists(q) for q in p.values()):
        r = np.random.default_rng(seed); yy, xx = np.mgrid[0:S, 0:S]; k = 8; over = ((xx // k + yy // k) % 2).astype(np.float32); u = np.where(over > 0, np.sin((yy % k + .5) / k * math.pi), np.sin((xx % k + .5) / k * math.pi)); slub = np.where(over > 0, np.repeat(r.normal(0, 1, (S // k, 1)), k, 0), np.repeat(r.normal(0, 1, (1, S // k)), k, 1)); nub = np.repeat(np.repeat(r.random((S // k, S // k)), k, 0), k, 1); t = np.where(nub > .86, 1.0, .12 + .14 * over); c = ornament.rgb(a) * (1 - t[..., None]) + ornament.rgb(b) * t[..., None]; c = c * (.62 + .42 * u + .06 * slub)[..., None]; Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(p['d']); ornament.relief(u, 1.1).save(p['n'])
    return p

# ---------- materials ----------
terr = mat('terrazzo 1957', files=terrazzo(), size=1.6, res=2048); wallg = mat('sea green plaster', 'beige_wall_001', 1.8, (1.05, 1.64, 1.72), .8, nscale=.6); wallc = mat('cream wall', 'beige_wall_001', 1.8, (1.95, 2.25, 2.55), .8, nscale=.6); tiles = mat('drilled tile 1957', files=acoustic(), size=.61, rough=.95); birch = mat('birch', 'cherry_veneer', 1.3, (.60, .60, .54), .75, grain='u', nscale=.5); teak = mat('teak', 'walnut_veneer', 1.2, (.72, .50, .34), .62, grain='v', nscale=.6)
steel = mat('window steel', color=(.33, .36, .33), rough=.45); alu = mat('blind slat', color=(.80, .77, .68), rough=.38, double=True); tape = mat('blind tape', 'rough_linen', .3, (1.5, 1.2, .85), 1); glass = mat('window glass', color=(.97, .985, .97), rough=.02, glass=True);  brass = mat('brass', color=(.78, .50, .20), rough=.28, metal=1.0); chrome = mat('chrome', color=(.62, .62, .60), rough=.14, metal=1.0)
china = mat('white china', color=(.74, .73, .68), rough=.12); opal = mat('opal glass', color=(.86, .84, .78), rough=.16, emissive=(1.3, 1.12, .84), thin=.6); black = mat('black enamel', color=(.020, .019, .018), rough=.24); leafm = mat('book paper', files=page_maps(), size=.5, rough=.9, res=512)
teal = mat('sofa weave', files=cloth_maps('sofaweave', '#2f5a5c', '#a9b39a', seed=1), size=.16, rough=.95, res=512); mustard = mat('mustard weave', files=cloth_maps('mustardweave', '#a8781f', '#d9c08a', seed=2), size=.16, rough=.95, res=512); rugm = mat('flecked rug', files=cloth_maps('flecked', '#6c675c', '#cfc6ae', seed=3), size=.30, rough=1, res=512)
covers = [mat(n, 'brown_leather', .3, c, .9) for n, c in (('book cloth', (.6, .42, .35)), ('book cloth red', (1.1, .28, .20)), ('book cloth green', (.30, .62, .42)), ('book cloth blue', (.30, .50, .95)))]

# ---------- helpers ----------
INV = {k: V(v) for k, v in INTO.items()}
def W(side, u, d, z):
    """Point at u along the wall, d metres into the room, z up."""
    return {'L': V((-H + d, u, z)), 'R': V((H - d, u, z)), 'B': V((u, L - d, z)), 'F': V((u, -L + d, z))}[side]
def slabw(side, u0, u1, d0, d1, z0, z1, m, b=.004, along=None, coll='vx', shift=None):
    p, q = W(side, u0, d0, z0), W(side, u1, d1, z1); return box([min(p[k], q[k]) for k in range(3)], [max(p[k], q[k]) for k in range(3)], m, b, along, coll, shift)
def topped(lo, hi, m, b, along, fine=.22):
    """A board whose flat top takes the light map and whose thin edges take vertex light: a sliver of light map is only grain."""
    o = box(lo, hi, m, b, along); o['fine'] = fine; return slab(hi[2] + .0008, m, along=along, x=(lo[0] + b, hi[0] - b), y=(lo[1] + b, hi[1] - b))
def standing(o, at, n=(0, -1, 0)):
    """Turns a lathed piece so that its axis points along n."""
    M = Matrix.Translation(at) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for x in (o if isinstance(o, list) else [o]): x.matrix_basis = M @ x.matrix_basis
    return o
def taper(p, q, r0, r1, m, foot=True):
    """A turned leg from p (top) to q (floor), with a brass ferrule."""
    p, q = V(p), V(q); d = p - q; n = d.length; R_ = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); a = lathe([(0, .045 if foot else 0), (r1 + (r0 - r1) * .06, .045 if foot else 0), (r0, n), (0, n)], m, seg=16); a.matrix_basis = Matrix.Translation(q) @ R_; o = [a]
    if foot: b = lathe([(0, 0), (r1 * .9, 0), (r1 * 1.02, .006), (r1 * 1.12, .048), (0, .048)], brass, seg=16); b.matrix_basis = Matrix.Translation(q) @ R_; o.append(b)
    return o
def cushion(lo, hi, m, r=.05, puff=.02):
    """An upholstered block: rounded edges, swelling faces, a corded seam."""
    (x, y, z), (X, Y, Z) = lo, hi; n = 7; c = V(((x + X) / 2, (y + Y) / 2, (z + Z) / 2)); h = V(((X - x) / 2, (Y - y) / 2, (Z - z) / 2)); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=n, use_grid_fill=True)
    for v in bm.verts:
        a = V([math.copysign(abs(q) ** .72, q) for q in v.co]); p = V([a[k] * h[k] for k in range(3)]); i = V([max(-(h[k] - r), min(h[k] - r, p[k])) for k in range(3)]); d = p - i; p = i + (d.normalized() * r if d.length > 1e-6 else d)
        for k in range(3):
            if abs(abs(v.co[k]) - 1) < 1e-6: u, w = [v.co[j] for j in range(3) if j != k]; p[k] += math.copysign(puff * (1 - u * u) * (1 - w * w), v.co[k])
        v.co = p + c
    me = bpy.data.meshes.new('cushion'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('cushion', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); me.shade_smooth(); o['bake'] = 'vx'; return boxuv(o)

# ---------- shell ----------
door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H); wu, ww, z0, z1 = -.15, 4.60, .98, 2.72
hole = window('L', wu, ww, z0, z1, steel, glass, cols=4, rows=2, sash=False, casing=False, deep=.24); slab(0, terr, along=1); slab(T, tiles, up=False)
wall('L', wallg, 0, None, [hole]); wall('R', wallc); wall('F', wallg, 0, None, [door]); wall('B', wallg, 0, None, [door]); slabw('L', wu - ww / 2 - .06, wu + ww / 2 + .06, -.22, .085, z0 - .035, z0 + .004, birch, .006, 1)
for a, b, c, d_ in ((wu - ww / 2 - .014, wu - ww / 2 + .003, z0, z1 + .014), (wu + ww / 2 - .003, wu + ww / 2 + .014, z0, z1 + .014), (wu - ww / 2, wu + ww / 2, z1 - .003, z1 + .014)): slabw('L', a, b, .0005, .004, c, d_, steel, 0)   # steel angle: covers the hairline between plaster and reveal
slabw('L', wu - ww / 2, wu + ww / 2, -.150, -.096, z0 - .004, z0 + .016, steel, .002, 1)
for i in (1, 2, 3): u = wu - ww / 2 + ww * i / 4; slabw('L', u - .024, u + .024, -.155, -.075, z0, z1, steel, .003, 2)
trim([(0, 0), (.030, 0), (.016, .008), (.008, .02), (.006, .10), (0, .102)], black, 0); trim([(0, -.045), (.016, -.045), (.022, -.03), (.022, 0)], birch, T, doors=False)
doorway('F', birch, floor=terr); doorway('B', birch, floor=terr); beyond('F'); beyond('B', (.6, .56, .46), .3)
for k in range(-3, 4): q = slab(.0006, brass, x=(k * 1.0 - .002, k * 1.0 + .002), y=(-L, L)); q['bake'] = 'vx'; q['fine'] = .4
for k in range(-3, 4): q = slab(.0006, brass, x=(-H, H), y=(k * 1.0 - .002, k * 1.0 + .002)); q['bake'] = 'vx'; q['fine'] = .4

# ---------- venetian blinds with cloth tapes: one down, one drawn up a little ----------
def blind(u0, u1, z_low, tilt, pitch=.044, w=.050):
    v, f = [], []; d = .058; top = z1 - .055; n = int((top - z_low) / pitch); slabw('L', u0, u1, .012, .092, z1 - .055, z1 + .015, alu, .006, 1); m = 4
    for i in range(n + 1):
        z = top - .02 - i * pitch; j_ = R.uniform(-.0015, .0015); t = tilt + R.uniform(-.03, .03); b = len(v)
        for u in (u0 + .006, u1 - .006):
            for k in range(m + 1): a = k / m * 2 - 1; q = a * w / 2; r_ = .0045 * (1 - a * a); v.append(W('L', u, d + q * math.cos(t) - r_ * math.sin(t), z + j_ + q * math.sin(t) + r_ * math.cos(t)))
        f += [(b + k, b + k + 1, b + m + 1 + k + 1, b + m + 1 + k) for k in range(m)]
    z = top - .02 - n * pitch; o = obj('slats', v, f, alu, True, coll='vx'); o['fine'] = .12; k = max(2, round((u1 - u0) / .75)); left = min(int((top - z0) / pitch) - n, 24); hs = left * .0028; zb = z - .012 - hs
    slabw('L', u0 + .004, u1 - .004, d - .026, d + .026, zb - .014, zb, alu, .004, 1)
    if left > 3:
        slabw('L', u0 + .008, u1 - .008, d - .021, d + .021, zb - .001, zb + hs, alu, 0, 1)
        for i in range(left // 2): slabw('L', u0 + .006, u1 - .006, d - .025, d + .025, zb + .0010 + i * .0056, zb + .0046 + i * .0056, alu, 0, 1)
    for i in range(k):
        u = u0 + .16 + (u1 - u0 - .32) * i / (k - 1)
        for s in (-1, 1): slabw('L', u - .019, u + .019, d + s * .0275 - .0006, d + s * .0275 + .0006, zb - .01, top + .01, tape, 0, 2)
    c = u1 - .10; tube([W('L', c, d + .04, top), W('L', c + .004, d + .042, top - .5), W('L', c, d + .04, z0 + .12)], .0018, leafm, 5); lathe([(0, 0), (.007, .004), (.009, .02), (.004, .035), (0, .036)], birch, W('L', c, d + .04, z0 + .09), 10)
mid = wu + .02; blind(wu - ww / 2 + .02, wu - ww / 6 - .01, z0 + .03, .10); blind(wu - ww / 6 + .01, wu + ww / 6 - .01, z0 + .03, .16); blind(wu + ww / 6 + .01, wu + ww / 2 - .02, z0 + .62, .12)

# ---------- ceiling lights ----------
for x, y in ((-1.6, -2.1), (1.6, -2.1), (-1.6, 2.1), (1.6, 2.1)):
    lathe([(0, 0), (.205, 0), (.21, -.006), (.21, -.030), (.200, -.036), (0, -.036)], brass, (x, y, T), 48); lathe([(.196, -.030), (.200, -.055), (.188, -.090), (.150, -.120), (.09, -.138), (0, -.144)], opal, (x, y, T), 48); lathe([(0, 0), (.012, 0), (.014, -.008), (.006, -.018), (0, -.019)], brass, (x, y, T - .143), 16); lamp((x, y, T - .24), 24, (1, .84, .62), .14)

# ---------- one hundred pencils on the long table by the right-hand wall ----------
cy, tl, th = .12, 3.96, .78; cx = H - .30; pitch = .0365; n = 100; W0 = pitch * n; rx = cx + .05
topped((cx - .24, cy - tl / 2, th - .032), (cx + .24, cy + tl / 2, th), teak, .006, 1); box((cx - .20, cy - tl / 2 + .05, th - .125), (cx + .22, cy + tl / 2 - .05, th - .032), teak, .004, 1)
for i in range(3): y = cy - tl / 2 + .05 + (tl - .1) * (i + .5) / 3; box((cx - .214, y - .60, th - .118), (cx - .199, y + .60, th - .040), teak, .003, 1); q = lathe([(0, 0), (.007, 0), (.006, .012), (.013, .02), (.012, .026), (0, .028)], brass, seg=16); standing(q, (cx - .214, y, th - .079), (-1, 0, 0))
for y in (-1, 1): 
    for s in (-1, 1): taper((cx + s * .15, cy + y * (tl / 2 - .20), th - .12), (cx + s * .185, cy + y * (tl / 2 - .10), 0), .021, .011, teak)
for s in (-1, 1): taper((cx + s * .15, cy, th - .12), (cx + s * .17, cy, 0), .021, .011, teak)
marked = [m[0] for m in MARKS]; Y = lambda age: cy + W0 / 2 - (max(0, age - 1) + .5) * pitch   # her first year on the left of someone facing the table
lac = mat('pencil lacquer', files=cm.lacquer(art), size=1, rough=.30); cedar = mat('pencil cedar', files=cm.cedar(art), size=.03, rough=.85, res=256); lead = mat('pencil lead', color=(.045, .045, .048), rough=.35); ferr = mat('pencil ferrule', color=(.66, .54, .30), rough=.30, metal=1.0); rubber = mat('eraser rubber', color=(.56, .22, .185), rough=.95)
paint = mat('pencil paint', color=(.66, .36, .045), rough=.28); red = mat('pencil red', color=(.48, .028, .020), rough=.28); pw = cedar
def extrude(prof, y0, y1, m, axis=1):
    """A drawn-metal section [(x, z), ...] run along y, with closed ends."""
    k = len(prof); v = [(x, y, z) for y in (y0, y1) for x, z in prof]; o = obj('section', v, [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)] + [tuple(range(k))[::-1], tuple(range(k, 2 * k))], m, False, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return boxuv(o, axis)
PB = {k: ([], [], []) for k in ('lac', 'cedar', 'lead', 'ferr', 'rubber')}; HR = .0041
def rings(key, M, rows, uv, cap0=False, cap1=False):
    """rows: list of rings, each [(x, y, z), ...] with the same count; uv(row, i) gives the texture place."""
    v, f, t = PB[key]; b = len(v); k = len(rows[0]); v += [M @ V(q) for r_ in rows for q in r_]
    for j in range(len(rows) - 1):
        for i in range(k): f.append((b + j * k + i, b + j * k + (i + 1) % k, b + (j + 1) * k + (i + 1) % k, b + (j + 1) * k + i)); t.extend([uv(j, i), uv(j, i + 1), uv(j + 1, i + 1), uv(j + 1, i)])
    for on, j in ((cap0, 0), (cap1, len(rows) - 1)):
        if on: q = [b + j * k + i for i in range(k)]; f.append(tuple(q if j else q[::-1])); t.extend([uv(j, i) for i in range(k)])
def pencil(M, L_, col, seg=12, bitten=False, blunt=.0003, used=0):
    """A wooden pencil L_ metres long with the eraser at the origin and the point along +z: worn rubber, crimped ferrule, hexagonal cedar body, knife-edged scallops where the lacquer meets the cone."""
    c_, s_ = [math.cos(i / seg * math.tau) for i in range(seg)], [math.sin(i / seg * math.tau) for i in range(seg)]; circ = lambda r_, z, dx=0: [(r_ * c_[i] + dx, r_ * s_[i], z) for i in range(seg)]; plain = lambda j, i: (0, 0)
    e = used * .004; rings('rubber', M, [circ(.0018, e + .0002, .0006), circ(.0030, e), circ(.0036, e + .0014), circ(.0037, .0085)], plain, cap0=True)
    rings('ferr', M, [circ(r_, z) for r_, z in ((.0037, .0073), (.0041, .0074), (.0041, .0098), (.0038, .0104), (.0041, .0112), (.0041, .0160), (.0038, .0168), (.0041, .0176), (.0040, .0207))], plain)
    def hexr(i): a = (i / seg * math.tau) % (math.tau / 6) - math.tau / 12; return HR * math.cos(math.tau / 12) / math.cos(a)
    hr = [hexr(i) for i in range(seg)]; slope = HR / .0235; top = [L_ - hr[i] / slope for i in range(seg)]; z0_ = .0200; zs = [z0_ + (L_ - .026 - z0_) * k / 3 for k in range(4)]
    dents = [(R.uniform(.026, .062), R.random() * math.tau, R.uniform(.0005, .0010)) for _ in range(13)] if bitten else []
    if bitten: zs = [z0_ + .046 * k / 15 for k in range(16)] + [z0_ + .046 + (L_ - .026 - z0_ - .046) * k / 2 for k in (1, 2)]
    def rad(i, z): return hr[i] - sum(d_ * math.exp(-((z - q) / .0016) ** 2 - ((((i / seg * math.tau - a + math.pi) % math.tau) - math.pi) / .42) ** 2) for q, a, d_ in dents)
    rows = [[(rad(i, z) * c_[i], rad(i, z) * s_[i], z) for i in range(seg)] for z in zs] + [[(hr[i] * c_[i], hr[i] * s_[i], top[i]) for i in range(seg)]]; Z = [r_[0][2] for r_ in rows]
    rings('lac', M, rows, lambda j, i: ((col + .04 + .92 * i / seg) / 16, .01 + .98 * (Z[j] - z0_) / (L_ - z0_)), cap0=True)
    rl = .0011; zl = L_ - rl / slope; rings('cedar', M, [rows[-1], circ(rl, zl)], lambda j, i: (col * .37 + i / seg * .85, j * .7 + col * .21)); rings('lead', M, [circ(rl, zl), circ(blunt, L_ - blunt / slope)], plain, cap1=True)
def shaving(x, y, z, a, r0, turns, col):
    """A curl from the sharpener: a thin fan of cedar with a scalloped lacquer edge."""
    v, f, t = PB['cedar']; b = len(v); v2, f2, t2 = PB['lac']; n = int(26 * turns); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(R.uniform(-.5, .5), 4, 'X'); w = .0065; b2 = len(v2)
    for i in range(n + 1):
        q = i / 26 * math.tau; r_ = r0 * (1 + .10 * q / math.tau); lift = .0035 * q / math.tau; sc = .0010 * abs(math.sin(q * 3)); P = lambda e: M @ V(((r_ + e) * math.cos(q), (r_ + e) * math.sin(q), .0006 + lift + (e / w) * .0042 + .0008 * math.sin(q * 2.3 + a)))
        v += [P(0), P(w + sc)]; v2 += [P(w + sc), P(w + sc + .0009)]
    for i in range(n): f.append((b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2)); t.extend([(i * .1, 0), (i * .1, .25), (i * .1 + .1, .25), (i * .1 + .1, 0)]); f2.append((b2 + 2 * i, b2 + 2 * i + 1, b2 + 2 * i + 3, b2 + 2 * i + 2)); t2.extend([((col + .5) / 16, .5)] * 4)
# the stand: a grooved foot and a drilled rail on turned pins, so that every pencil shows from rubber to point
foot = .016; box((rx - .050, cy - W0 / 2 - .055, th), (rx + .050, cy + W0 / 2 + .055, th + foot), teak, .004, 1)
rail0, rail1 = th + .078, th + .088; v, f = [], []; hole_r = .0050; ys = [cy - W0 / 2 - .040] + [cy - W0 / 2 + (i + 1) * pitch for i in range(n - 1)] + [cy + W0 / 2 + .040]
for i in range(n):   # the rail is a row of small plates, each with its hole
    c = Y(n - i); a_, b_ = ys[i], ys[i + 1]; k = 16; out_ = []
    for j in range(k): q = j / k * math.tau; X_, Y_ = math.cos(q), math.sin(q); m_ = max(abs(X_), abs(Y_)); out_.append((rx + X_ / m_ * .015, c + Y_ / m_ * ((b_ - c) if Y_ > 0 else (c - a_))))
    for z in (rail1, rail0): v += [(x, y, z) for x, y in out_] + [(rx + hole_r * math.cos(j / k * math.tau), c + hole_r * math.sin(j / k * math.tau), z) for j in range(k)]
    b = i * 4 * k
    for j in range(k): j2 = (j + 1) % k; f += [(b + j, b + j2, b + k + j2, b + k + j), (b + 2 * k + j2, b + 2 * k + j, b + 3 * k + j, b + 3 * k + j2), (b + k + j, b + k + j2, b + 3 * k + j2, b + 3 * k + j)]
o = obj('rail', v, f, teak, coll='vx'); o['fine'] = .2; boxuv(o, 1)
for x in (rx - .0152, rx + .0148): box((x - .0004, ys[0], rail0), (x + .0008, ys[-1], rail1), teak, 0, 1)
for y in (ys[0], ys[-1]): box((rx - .0152, y - .0006, rail0), (rx + .0152, y + .0006, rail1), teak, 0, 0)
for i in range(6): y = [cy - W0 / 2 - .030, *[Y(n - k) + pitch / 2 for k in (20, 40, 60, 80)], cy + W0 / 2 + .030][i]; lathe([(0, 0), (.0045, 0), (.0050, .003), (.0030, .008), (.0030, rail0 - th - foot - .008), (.0050, rail0 - th - foot - .003), (.0048, rail0 - th - foot), (0, rail0 - th - foot)], brass, (rx, y, th + foot), 12); standing(lathe([(0, 0), (.0040, 0), (.0034, .0016), (0, .0020)], brass, seg=12), (rx, y, rail1), (0, 0, 1))
for i in range(n):
    age = i + 1; hot = age in marked; L_ = .186 if hot else R.uniform(.146, .178); d = (R.uniform(-.0008, .0008), R.uniform(-.0008, .0008)); M = Matrix.Translation((rx + d[0], Y(age) + d[1], th + foot + .0002)) @ Matrix.Rotation(-d[0] / .07, 4, 'Y') @ Matrix.Rotation(d[1] / .07, 4, 'X') @ Matrix.Rotation(R.random() * 6.28, 4, 'Z')
    pencil(M, L_, (12 + marked.index(age) % 4) if hot else R.randrange(12), 12, bitten=not hot and R.random() < .24, blunt=R.choice((.0002, .0003, .0006)), used=0 if hot else R.random())
if 0 in marked: pass   # the card for her birth stands by the first pencil
def lying(x, y, z, a, L_, col, bitten=False): pencil(Matrix.Translation((x, y, z + HR * .9)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(math.tau / 12, 4, 'Z'), L_, col, 12, bitten, .0005, .9)
lying(3.045, -.105, th, 1.42, .131, 3, True); lying(3.020, -1.06, th, 1.72, .094, 8, True); lying(3.075, 1.45 + .02, th, -1.35, .142, 5)
for x, y, a, r0, tn, c in ((3.02, .055, .3, .0050, 1.3, 3), (3.045, .078, 2.1, .0042, .9, 3), (3.000, .090, 4.0, .0055, .7, 3), (3.060, .045, 5.2, .0045, 1.1, 14), (3.030, -.145, 1.0, .0040, .6, 3), (3.030, -.93, 3.0, .0048, .9, 8)): shaving(x, y, th + .0008, a, r0, tn, c)
for i in range(26): x, y = 3.03 + R.gauss(0, .022), .06 + R.gauss(0, .035); b = len(PB['lead'][0]); s_ = R.uniform(.0004, .0011); PB['lead'][0].extend([V((x, y, th + .0010)), V((x + s_, y, th + .0010)), V((x, y + s_, th + .0011))]); PB['lead'][1].append((b, b + 1, b + 2)); PB['lead'][2].extend([(0, 0)] * 3)   # graphite crumbs
for k, m in (('lac', lac), ('cedar', cedar), ('lead', lead), ('ferr', ferr), ('rubber', rubber)): v, f, t = PB[k]; o = obj('pencils ' + k, v, f, m, True, t, coll='vx'); o.data.set_sharp_from_angle(angle=math.radians(28)); o['fine'] = .2
def sharpener(x, y, z, a):   # a wedge of brass with a screwed-on blade
    o = [box((-.0075, -.0125, 0), (.0075, .0125, .0105), brass, .0012), standing(lathe([(0, .0002), (.0042, .0002), (.0042, .0001)], black, seg=16), (0, -.0126, .0052), (0, -1, 0))]; q = box((-.0055, -.0118, .0105), (.0065, .0118, .0112), chrome, 0); o += [q, lathe([(0, .0112), (.0026, .0112), (.0024, .0125), (0, .0128)], brass, seg=14), box((-.0022, -.0003, .0127), (.0022, .0003, .0130), black, 0)]; return move(o, (x, y, z), a)
sharpener(3.075, .092, th, .7); rb = box((-.021, -.009, 0), (.021, .009, .0105), rubber, .003); move(rb, (3.045, -1.13, th), .5)
# ten cards on heavy stock in drawn brass slides
card = mat('placard stock', files=cm.placards(art, MARKS, f'{ROOT}/assets/fonts'), size=1, rough=.82); edge = mat('card edge', color=(.78, .72, .58), rough=.9)
UC = {0: Y(1) - .055, 32: Y(32) + .035, 37: Y(37) - .045, 100: Y(100) + .055}
for i, (a, t, y) in enumerate(MARKS):
    u = UC.get(a, Y(a)); hw, hh = .080, .064; x0, z = rx - .115, th + .0045; lean = .022; th_ = .0016; skew = R.uniform(-.0012, .0012); q = [(x0 - skew, u + hw, z), (x0 + skew, u - hw, z), (x0 + skew + lean, u - hw, z + hh), (x0 - skew + lean, u + hw, z + hh)]; U0, V0_ = i % 2 * .5, 1 - (i // 2) * 204 / 1024; dv = 204 / 1024; bk = [(x + th_, y_, z_ + .0004) for x, y_, z_ in q]
    obj('card', q, [(0, 1, 2, 3)], card, uvs=[(U0, V0_ - dv), (U0 + .5, V0_ - dv), (U0 + .5, V0_), (U0, V0_)], coll='vx'); obj('card edge', q + bk, [(3, 2, 6, 7), (1, 0, 4, 5), (0, 3, 7, 4), (2, 1, 5, 6), (5, 4, 7, 6)], edge, coll='vx')
    e0, e1 = u - hw - .005, u + hw + .005; extrude([(x0 - .0100, th), (x0 + .0230, th), (x0 + .0230, th + .0022), (x0 + .0075, th + .0026), (x0 + .0130, th + .0200), (x0 + .0116, th + .0204), (x0 + .0052, th + .0034), (x0 - .0014, th + .0034), (x0 - .0006, th + .0088), (x0 - .0021, th + .0092), (x0 - .0040, th + .0030), (x0 - .0100, th + .0014)], e0, e1, brass)
    for s_ in (-1, 1): c = (x0 + .0180, u + s_ * (hw - .012), th + .0022); lathe([(0, 0), (.0030, 0), (.0026, .0010), (0, .0013)], brass, c, 12); q = box((-.0024, -.0003, .0010), (.0024, .0003, .0014), black, 0); move(q, c, R.random() * 3)
for a, *_ in MARKS: u = UC.get(a, Y(a)); anchor(f'age{a}', (rx - .104, u, th + .038), (-1, 0, 0), .16, .13, view=(rx - .56, u, 1.12), to=(rx - .10, u, .815), hit=(.12, .17, .17))   # every card can be opened
solid(cx - .28, cy - tl / 2 - .03, H, cy + tl / 2 + .03); anchor('pencils', (rx, cy, th + .14), (-1, 0, 0), 3.7, .3, view=(rx - 2.25, cy + .4, 1.45), to=(rx, cy, .84), hit=(.6, .6, 3.9))
framed('statehouse', 'centuryStateHouse', 'R', cy, 1.92, black, leafm, w=1.38, border=.11, profile=[(0, 0), (0, .022), (.004, .026), (.022, .026), (.026, .022), (.026, 0)])
walnutf = mat('walnut frame', 'walnut_veneer', .6, (.62, .46, .36), .7, nscale=.5); thinf = [(0, 0), (0, .016), (.003, .020), (.016, .020), (.019, .016), (.019, 0)]
framed('chamber60', 'centuryChamber', 'R', cy + 1.62, 1.86, walnutf, leafm, w=.80, border=.075, profile=thinf); framed('lobby60', 'centuryLobby', 'R', cy - 1.58, 1.86, walnutf, leafm, w=.66, border=.075, profile=thinf); framed('portrait86', 'centuryPortrait', 'B', -2.06, 1.76, walnutf, leafm, w=.50, border=.07, profile=thinf); framed('gray60', 'centuryGray1960', 'B', -1.28, 1.70, walnutf, leafm, w=.28, border=.065, profile=thinf)
for x_, u_ in ((-.30, 0), (.30, 0)): tube([W('R', cy + x_, .004, 2.60), W('R', cy + x_, .10, 2.66), W('R', cy + x_, .17, 2.655)], .005, brass, 8)   # picture light
q = lathe([(0, -.42), (.019, -.42), (.021, -.41), (.021, .41), (.019, .42), (0, .42)], brass, seg=20); standing(q, W('R', cy, .185, 2.65), (0, 1, 0)); glow = mat('strip bulb', color=(.8, .7, .5), rough=.4, emissive=(5, 3.7, 2.0)); standing(lathe([(0, -.38), (.008, -.38), (.008, .38), (0, .38)], glow, seg=10), W('R', cy, .187, 2.632), (0, 1, 0))
for x_ in (-.30, 0, .30): lamp(tuple(W('R', cy + x_, .20, 2.58)), 7, (1, .78, .50), .03)

# ---------- sofa, table, chairs ----------
sx, sy = -2.86, wu   # stands under the window, facing the room
def sofa(w=2.02, d=.80):
    o = []; h = w / 2
    o += [box((-h, .04, .22), (h, d - .04, .285), teak, .008, 0)]; [o.extend(taper((s * (h - .16), y, .225), (s * (h - .09), y + e, 0), .024, .012, teak)) for s in (-1, 1) for y, e in ((.12, -.03), (d - .12, .04))]
    for i in range(3): a = -h + .10 + i * (w - .20) / 3; b = a + (w - .20) / 3; o.append(cushion((a + .004, .06, .285), (b - .004, d - .02, .435), teal, .045, .022)); q = cushion((a + .004, -.065, -.02), (b - .004, .075, .40), teal, .05, .022); q.matrix_basis = Matrix.Translation((0, .115, .43)) @ Matrix.Rotation(.20, 4, 'X'); o.append(q)
    for s in (-1, 1): x = s * (h - .045); o += [box((x - .032, .03, .53), (x + .032, d - .02, .558), teak, .010, 1), box((x - .018, .10, .25), (x + .018, .145, .535), teak, .006, 2), box((x - .018, d - .16, .25), (x + .018, d - .115, .535), teak, .006, 2)]
    return o
move(sofa(), (-3.36, sy, 0), -math.pi / 2); solid(-H, sy - 1.05, -2.55, sy + 1.05)
q = cushion((-.20, -.055, -.20), (.20, .055, .20), mustard, .05, .035); q.matrix_basis = Matrix.Translation((-2.98, sy + .72, .64)) @ Matrix.Rotation(.35, 4, 'Z') @ Matrix.Rotation(-.30, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(.25, 4, 'Y')
rug = topped((-2.55, -1.62, 0), (.15, 1.32, .010), rugm, .003, 1, .5)
tx, ty = -1.62, -.18   # a low oval table
oval = lambda a, b, z: [(tx + a * math.copysign(abs(math.cos(i / 48 * math.tau)) ** .8, math.cos(i / 48 * math.tau)), ty + b * math.copysign(abs(math.sin(i / 48 * math.tau)) ** .8, math.sin(i / 48 * math.tau)), z) for i in range(48)]
v = sum([oval(.30 - e, .62 - e, z) for e, z in ((.03, .372), (.008, .378), (0, .388), (.004, .398), (.010, .400))], []); f = [(k * 48 + i, k * 48 + (i + 1) % 48, (k + 1) * 48 + (i + 1) % 48, (k + 1) * 48 + i) for k in range(4) for i in range(48)] + [tuple(range(192, 240)), tuple(range(48))[::-1]]; o = obj('oval', v, f, teak, True, coll='vx'); o.data.set_sharp_from_angle(angle=math.radians(40)); o['fine'] = .07; boxuv(o, 1)
for s in (-1, 1):
    for k in (-1, 1): taper((tx + s * .15, ty + k * .40, .375), (tx + s * .22, ty + k * .50, 0), .017, .009, teak)
solid(tx - .32, ty - .64, tx + .32, ty + .64)
scan('modern_arm_chair_01', (-1.30, 1.72, 0), math.radians(-32), .92, 6000, block=True)
def retint(name, c):
    m = bpy.data.materials[name]; x = next((n for n in m.node_tree.nodes if n.type == 'MIX'), None); room['materials'][name]['color'] = list(c)
    if x: x.inputs[7].default_value = (*c, 1)
    else: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*c, 1)
print('ARMCHAIR', [k for k in room['materials'] if 'arm_chair' in k])
for k in [k for k in room['materials'] if 'modern_arm_chair' in k]: retint(k, (.42, .27, .16) if 'leg' in k else (.62, .30, .06))
scan('mid_century_lounge_chair', (-1.22, -2.12, 0), math.radians(180 + 30), .96, 5800, block=True)
def closed(w, d, h, cover):
    b = .0022; return [box((-w / 2 + .002, -d / 2 + .003, b), (w / 2 - .004, d / 2 - .003, h - b), leafm, 0, 1), box((-w / 2, -d / 2, 0), (w / 2, d / 2, b), cover, .0008), box((-w / 2, -d / 2, h - b), (w / 2, d / 2, h), cover, .0008), box((-w / 2 - .002, -d / 2, 0), (-w / 2 + .001, d / 2, h), cover, .0008)]
def pile(x, y, z, items):
    for w, d, h, c, a in items: move(closed(w, d, h, covers[c]), (x + R.uniform(-.008, .008), y + R.uniform(-.008, .008), z), a); z += h + .0005
pile(tx - .04, ty - .44, .400, ((.20, .27, .016, 3, .10), (.15, .22, .022, 0, .35)))
coffee = black
def cup(x, y, z, a): lathe([(0, .004), (.040, .003), (.045, 0), (.072, .012), (.075, .016), (.045, .008), (0, .008)], china, (x, y, z), 32); lathe([(0, .010), (.022, .010), (.024, .016), (.036, .040), (.040, .064), (.0385, .064), (.034, .040), (.022, .018), (0, .017)], china, (x, y, z), 32); lathe([(.0365, .052), (0, .052)], coffee, (x, y, z), 24); c, s = math.cos(a), math.sin(a); tube([(x + c * .037, y + s * .037, z + .054), (x + c * .060, y + s * .060, z + .050), (x + c * .058, y + s * .058, z + .030), (x + c * .031, y + s * .031, z + .025)], .003, china, 6)
cup(tx + .10, ty - .20, .400, .6)
lx, ly = -3.05, sy - 1.42   # end table with a lamp
lathe([(0, .50), (.23, .50), (.236, .506), (.236, .514), (.23, .52), (0, .52)], teak, (lx, ly, 0), 48)
for i in range(3): a = i * math.tau / 3 + .3; taper((lx + .12 * math.cos(a), ly + .12 * math.sin(a), .505), (lx + .20 * math.cos(a), ly + .20 * math.sin(a), 0), .016, .009, teak)
glaze = china; shade = mat('lamp shade', 'rough_linen', .35, (1.55, 1.25, .88), 1, thin=.7)
lathe([(0, 0), (.055, 0), (.060, .008), (.070, .05), (.086, .11), (.082, .17), (.050, .235), (.022, .275), (.016, .30), (.016, .315), (0, .315)], glaze, (lx, ly, .52), 40); lathe([(.008, .31), (.008, .42), (0, .42)], brass, (lx, ly, .52), 12); lathe([(.195, .36), (.135, .62), (.133, .62), (.193, .36)], shade, (lx, ly, .52), 48); lamp((lx, ly, 1.0), 26, (1, .70, .38), .035); solid(lx - .25, ly - .25, lx + .25, ly + .25)

# ---------- television in the far left corner ----------
def telly():
    o = []; w, d, h, b = .66, .46, .56, .34; screen = mat('picture tube', color=(.045, .055, .050), rough=.36); goldc = mat('grille cloth', files=cloth_maps('grille', '#6b5430', '#c9a964', seed=6), size=.08, rough=.8, res=512)
    o += [box((-w / 2, -d / 2, b), (w / 2, d / 2, b + h), teak, .018, 0), box((-.20, d / 2 - .02, b + .06), (.20, d / 2 + .10, b + h - .10), black, .03)]
    for s in (-1, 1): o += taper((s * .24, -.15, b + .01), (s * .29, -.20, 0), .017, .009, teak) + taper((s * .24, .15, b + .01), (s * .29, .20, 0), .017, .009, teak)
    y = -d / 2; se = lambda a, c, z, k=56, e=.42: [(a * math.copysign(abs(math.cos(i / k * math.tau)) ** e, math.cos(i / k * math.tau)), z, c * math.copysign(abs(math.sin(i / k * math.tau)) ** e, math.sin(i / k * math.tau))) for i in range(k)]; zc = b + .335; rows = [se(.275, .200, y - .001), se(.275, .200, y - .012), se(.262, .188, y - .018), se(.248, .174, y - .010)]; k = 56
    def loft(rows, m, cap=False): v = [(p[0], p[1], p[2] + zc) for r_ in rows for p in r_]; f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(rows) - 1) for i in range(k)] + ([tuple(range((len(rows) - 1) * k, len(rows) * k))] if cap else []); q = obj('tv', v, f, m, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); c = min(q.data.polygons, key=lambda p: p.center.y); q.data.flip_normals() if c.normal.y > 0 else None; q.data.set_sharp_from_angle(angle=math.radians(40)); return boxuv(q)
    o += [loft(rows, brass), loft([se(.250 * s, .176 * s, y - .009 - .030 * (1 - s * s), e=.42 + .5 * (1 - s)) for s in (1, .92, .8, .62, .4, .15)], screen, True)]
    o += [box((-.275, y - .006, b + .03), (.10, y + .01, b + .105), goldc, .003, 0), box((-.281, y - .009, b + .024), (.281, y + .002, b + .030), brass, .001, 0)]
    for x in (.155, .235): q = lathe([(0, 0), (.028, 0), (.029, .004), (.022, .008), (.019, .026), (.016, .029), (0, .029)], brass, seg=28); o.append(standing(q, (x, y, b + .068), (0, -1, 0)))
    o += [lathe([(0, 0), (.055, 0), (.058, .01), (.045, .03), (.02, .042), (0, .045)], black, (0, .05, b + h), 28)] + [tube([(s * .01, .05, b + h + .035), (s * .26, .06, b + h + .47)], .0025, chrome, 6) for s in (-1, 1)] + [lathe([(0, -.005), (.005, 0), (0, .005)], chrome, (s * .26, .06, b + h + .47), 8) for s in (-1, 1)]
    return o
vx_, vy_ = -2.78, 3.32; move(telly(), (vx_, vy_, 0), math.radians(40)); solid(vx_ - .42, vy_ - .42, vx_ + .42, vy_ + .42)

# ---------- low bookcase, cups, a sunburst clock ----------
qx, qw, qd, qh = 2.12, 1.86, .34, .80
A = lambda a, b, d0, d1, c, e, m=teak, bv=.003, al=None: slabw('B', a, b, d0, d1, c, e, m, bv, al)
A(qx - qw / 2 - .01, qx + qw / 2 + .01, 0, qd + .01, qh - .026, qh, bv=.006, al=0); A(qx - qw / 2, qx + qw / 2, 0, qd, .16, .186, al=0); A(qx - qw / 2, qx + qw / 2, 0, .012, .18, qh - .02, bv=0, al=0)
for i in range(4): x = qx - qw / 2 + .012 + (qw - .024) * i / 3; A(x - .012, x + .012, 0, qd, .17, qh - .02, al=2)
for i in range(2): a = qx - qw / 2 + .024 + (qw - .024) * i / 3; A(a, a + (qw - .024) / 3 - .024, .012, qd - .02, .475, .495, al=0)
a = qx + qw / 2 - .02 - (qw - .024) / 3 + .024; A(a - .014, qx + qw / 2 - .024, qd - .02, qd, .19, qh - .03, bv=.003, al=2); standing(lathe([(0, 0), (.007, 0), (.006, .012), (.013, .02), (.012, .026), (0, .028)], brass, seg=16), W('B', a + .03, qd, .50), (0, -1, 0))
for s in (-1, 1):
    for d in (.05, qd - .05): taper(W('B', qx + s * (qw / 2 - .14), d, .165), W('B', qx + s * (qw / 2 - .08), d + (.02 if d > .1 else -.02), 0), .018, .010, teak)
clothb = mat('book backs', files=cm.spines(art), size=1, rough=.85)
def spine(side, x, t, z, bh, y1, bd_, c):
    uv_c = R.randrange(32) / 32; m_ = 6; pr_ = [(x + t * k / m_, y1 + .005 * math.sin(math.pi * k / m_)) for k in range(m_ + 1)] + [(x + t, y1 - bd_), (x, y1 - bd_)]; k = len(pr_); q = obj('spine', [W(side, a, b, c_) for c_ in (z, z + bh) for a, b in pr_], [(j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)] + [tuple(range(k, 2 * k))], c, True, uvs=[(uv_c + (.04 + .92 * min(e, m_) / m_ if e <= m_ else .02) / 32, float(top_)) for j in range(k) for e, top_ in ((j, 0), (j + 1 if j < m_ else (m_ + 1), 0), (j + 1 if j < m_ else (m_ + 1), 1), (j, 1))] + [(uv_c + .5 / 32, .5)] * k, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); q.data.flip_normals() if q.data.polygons[-1].normal.z < 0 else None; q.data.set_sharp_from_angle(angle=math.radians(40)); q['fine'] = .3; pg = slabw(side, x + .0022, x + t - .0022, y1 - bd_ + .001, y1 - .004, z + bh - .0008, z + bh + .0004, leafm, 0)
for i in range(2):
    for z, top in ((.187, .26), (.496, .25)):
        x = qx - qw / 2 + .028 + (qw - .024) * i / 3; stop = x + (qw - .024) / 3 - .07 - R.uniform(0, .22)
        while x < stop: t = R.uniform(.016, .042); spine('B', x, t, z, R.uniform(.18, top - .012), qd - .045 - R.uniform(0, .012), R.uniform(.14, .19), clothb); x += t + .0008
solid(qx - qw / 2, L - qd - .03, qx + qw / 2, L); silverm = chrome
scan('potted_plant_04', (qx + .74, L - .18, qh), .5, .85, 4500); pile(qx + .30, L - .19, qh, ((.18, .25, .030, 2, 1.45), (.17, .24, .024, 0, 1.62)))
kx, kz = 2.12, 1.86; standing(lathe([(0, 0), (.13, 0), (.13, .02), (.118, .032), (0, .034)], teak, seg=48), W('B', kx, .012, kz)); face = lathe([(0, 0), (.074, 0), (.078, .004), (.074, .008), (0, .008)], brass, seg=40); standing(face, W('B', kx, .046, kz))
for i in range(24): a = i * math.tau / 24; r1 = .33 if i % 2 == 0 else .24; s, c = math.sin(a), math.cos(a); tube([W('B', kx + .10 * s, .028, kz + .10 * c), W('B', kx + r1 * s, .028, kz + r1 * c)], .0035, brass if i % 2 else teak, 6); q = lathe([(0, -.012), (.010, -.004), (.011, .004), (0, .012)], brass, seg=14); q.matrix_basis = Matrix.Translation(W('B', kx + r1 * s, .028, kz + r1 * c))
for i in range(12): a = i * math.tau / 12; s, c = math.sin(a), math.cos(a); obj('tick', [W('B', kx + s * q + c * p, .0475, kz + c * q - s * p) for p, q in ((-.003, .094), (.003, .094), (.003, .112), (-.003, .112))], [(0, 1, 2, 3)], brass, coll='vx')
for a, l, w, d in ((math.radians(16.2 * 30), .062, .004, .056), (math.radians(12 * 6), .098, .003, .059)): s, c = math.sin(a), math.cos(a); obj('hand', [W('B', kx + s * q + c * p, d, kz + c * q - s * p) for p, q in ((-w, -.02), (w, -.02), (w * .4, l), (-w * .4, l))], [(0, 1, 2, 3)], black, coll='vx')

# ---------- the desk by the entry ----------
ex, ey, eh = 2.44, -3.49, .788; scan('metal_office_desk', (ex, ey, 0), math.pi, 1.0, 4200, block=True, tint=(.21, .26, .215))
chair = scan('painted_wooden_chair_01', (ex + .22, ey + .80, 0), .38, 1, 4000, tint=(.30, .185, .10)); solid(ex - .06, ey + .45, ex + .5, ey + 1.12)
box((ex - .40, ey + .02, eh), (ex + .26, ey + .44, eh + .004), mat('blotter', 'rough_linen', .4, (.16, .20, .10), 1, nscale=.3), .001, 0)
def sheet(x, y, a, z, w=.216, d=.279, m=leafm): return move(box((-w / 2, -d / 2, .0003), (w / 2, d / 2, .0014), m, 0, 1), (x, y, z), a)
for k, (x, y, a) in enumerate(((-.12, .22, .06), (-.115, .225, .10), (-.11, .218, .02), (.02, .20, -.3))): sheet(ex + x, ey + y, a, eh + .004 + k * .0012)
manila = mat('manila', color=(.55, .39, .20), rough=.85)
for k, a in enumerate((.04, -.02, .07, .0, .1)): sheet(ex + .78, ey + .12, a, eh + k * .0045, .24, .30, manila); sheet(ex + .775, ey + .115, a + .02, eh + k * .0045 + .0018)
def typewriter():
    """A desk machine of the fifties: painted shell, four banks of keys, carriage with platen, a letter rolled in."""
    o = []; shell = mat('typewriter shell', 'painted_plaster_wall', .5, (.36, .44, .40), .6, nscale=.25); key = black
    prof = [(-.185, .012), (-.185, .040), (-.178, .050), (-.170, .050)], [(.0, .098), (.020, .128), (.055, .140), (.115, .142), (.150, .130), (.165, .10), (.165, .012)]
    def loft(pr_, x0_, x1, r_=.012): v = [V((x, y, z)) for x in (x0_, x1) for y, z in pr_]; k = len(pr_); f = [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)] + [tuple(range(k)), tuple(range(k, 2 * k))[::-1]]; q = obj('shell', v, f, shell, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); bevel(q, r_ * .5, 2); apply(q); q.data.shade_smooth(); q['bake'] = 'vx'; q.data.set_sharp_from_angle(angle=math.radians(35)); o.append(boxuv(q)); return q
    loft([(-.150, .014), (-.150, .052), (-.02, .085), (.0, .012)], -.150, .150, .006); loft([(-.002, .012), (-.002, .100), (.020, .128), (.055, .138), (.115, .138), (.150, .126), (.165, .098), (.165, .012)], -.172, .172)
    for s_ in (-1, 1): loft([(-.185, .012), (-.185, .038), (-.170, .050), (.0, .102), (.002, .012)], s_ * .172 - (.022 if s_ > 0 else 0), s_ * .172 + (0 if s_ > 0 else .022), .008)
    loft([(-.186, .012), (-.186, .036), (-.170, .040), (-.150, .034), (-.150, .012)], -.150, .150, .005)
    keym = mat('key tops', files=cm.keytops(art), size=1, rough=.35, res=512); ki = 0; kv, kf, kt = [], [], []
    for r_ in range(4):
        n = (10, 11, 11, 10)[r_]
        for i in range(n):
            x = (i - (n - 1) / 2) * .0243 + (r_ - 1.5) * .006; y = -.132 + r_ * .031; z = .054 + r_ * .0125; o.append(lathe([(.0086, z + .0128), (.0098, z + .0126), (.0102, z + .0105), (.0096, z + .006), (.0040, z + .002), (.0028, z - .02)], chrome if r_ < 9 else key, (x, y, 0), 14)); cx_, cy_ = ki % 8, ki // 8; ki += 1; b = len(kv)
            kv += [(x + .0087 * math.cos(q / 14 * math.tau), y + .0087 * math.sin(q / 14 * math.tau), z + .0126) for q in range(14)]; kf.append(tuple(range(b, b + 14))); kt += [((cx_ + .5 + .42 * math.cos(q / 14 * math.tau)) / 8, 1 - (cy_ + .5 - .42 * math.sin(q / 14 * math.tau)) / 8) for q in range(14)]
    o.append(obj('key tops', kv, kf, keym, uvs=kt, coll='vx'))
    o.append(box((-.095, .010, .1300), (.095, .066, .1415), black, .003, 0))   # the open type basket with its fan of bars and two ribbon spools
    for i in range(26): a = (i - 12.5) / 12.5 * 1.05; o.append(tube([(.012 * math.sin(a), .060, .1435), (.080 * math.sin(a), .060 - .046 * math.cos(a) + .010, .1425)], .0009, chrome, 5))
    for s_ in (-1, 1): o += [lathe([(0, .1410), (.0215, .1410), (.0220, .1425), (.0100, .1430), (.0095, .1500), (.0215, .1505), (.0220, .1518), (.0040, .1522), (0, .1530)], chrome, (s_ * .118, .040, 0), 26), lathe([(.0170, .1430), (.0170, .1503)], black, (s_ * .118, .040, 0), 22)]
    o += [tube([(s_ * .150, .092, .176) for s_ in (-1, 1)], .0022, chrome, 8), *[lathe([(0, -.006), (.0062, -.006), (.0062, .006), (0, .006)], black, (s_ * .07, 0, 0), 14) for s_ in ()], *[box((s_ * .060 - .004, .072, .1700), (s_ * .060 + .004, .080, .1785), chrome, .001) for s_ in (-1, 1)]]
    o.append(box((-.075, -.166, .044), (.075, -.150, .054), key, .004, 0)); o.append(standing(lathe([(0, -.165), (.0165, -.165), (.0165, .165), (0, .165)], black, seg=28), (0, .092, .158), (1, 0, 0)))
    for s_ in (-1, 1): o.append(standing(lathe([(0, 0), (.006, 0), (.006, .018), (.017, .020), (.018, .024), (.018, .038), (.015, .041), (0, .041)], black, seg=24), (s_ * .165, .092, .158), (s_, 0, 0)))
    o += [box((-.182, .105, .136), (.182, .150, .152), chrome, .004, 0), box((-.170, .066, .172), (.170, .070, .178), chrome, .001, 0), tube([(-.180, .10, .165), (-.205, .070, .170), (-.215, .030, .175)], .0035, chrome, 6)]
    v, f = [], []; path = [(.071, .150), (.074, .172), (.088, .184), (.104, .200), (.122, .235), (.142, .290), (.158, .345)]
    for i, (y, z) in enumerate(path): v += [(-.108, y, z), (.108, y, z)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)]; q = obj('letter', v, f, leafm, True, coll='vx'); o.append(q)
    v, f = [], []
    for i in range(7):
        t = i / 8; y, z = .1235 + .033 * t, .240 + .092 * t; w_ = (.16, .165, .15, .162, .09, .158, .14)[i]; b = len(v); v += [(-.082, y - .0012, z), (-.082 + w_, y - .0012, z), (-.082 + w_, y - .0006, z + .0022), (-.082, y - .0006, z + .0022)]; f.append((b, b + 1, b + 2, b + 3))
    o.append(obj('typing', v, f, black, coll='vx')); return o
move(typewriter(), (ex - .72, ey - .06, eh), math.pi - .10)
def telephone():
    """Black desk set: moulded shell with a sloping face, finger wheel over a numbered ring, cradle, handset and coiled cord."""
    o = []; ph = black; k = 40
    def se(a, b0, b1, z, e=.42): c_ = (b0 + b1) / 2; d_ = (b1 - b0) / 2; return [(a * math.copysign(abs(math.cos(i / k * math.tau)) ** e, math.cos(i / k * math.tau)), c_ + d_ * math.copysign(abs(math.sin(i / k * math.tau)) ** e, math.sin(i / k * math.tau)), z) for i in range(k)]
    rows = [se(.098, -.112, .100, .004), se(.102, -.116, .104, .008), se(.102, -.115, .104, .022), se(.099, -.104, .101, .034), se(.094, -.078, .097, .052), se(.089, -.050, .092, .070), se(.085, -.022, .088, .088), se(.082, .000, .084, .100), se(.077, .010, .079, .106), se(.066, .018, .071, .108)]; q = obj('phone', [p for r_ in rows for p in r_], [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(rows) - 1) for i in range(k)] + [tuple(range((len(rows) - 1) * k, len(rows) * k))], ph, True, coll='vx'); q.data.set_sharp_from_angle(angle=math.radians(60)); o.append(boxuv(q))
    nn = V((0, -.54, .84)).normalized(); c = V((0, -.062, .0640)); t = nn.cross(V((1, 0, 0))).normalized(); P = lambda r_, a, h: c + V((1, 0, 0)) * r_ * math.cos(a) + t * r_ * math.sin(a) + nn * h
    o += [standing(lathe([(0, -.012), (.054, -.012), (.054, .002), (.051, .005), (.049, .003), (0, .003)], ph, seg=48), c, nn), standing(lathe([(.030, .0034), (.0485, .0034)], leafm, seg=48), c, nn)]
    f, v = [], []; m_ = 80; holes = [math.radians(62 + i * 28.5) for i in range(10)]   # the wheel: a disc with ten finger holes
    o.append(standing(lathe([(0, .0075), (.0235, .0075), (.0240, .0095), (.0160, .0100), (.0155, .0108), (0, .0108)], chrome, seg=40), c, nn)); o.append(standing(lathe([(0, .0109), (.0135, .0109), (.0130, .0113), (0, .0113)], leafm, seg=28), c, nn)); o.append(standing(lathe([(.0440, .0068), (.0462, .0072), (.0465, .0088), (.0440, .0094)], chrome, seg=48), c, nn))
    for i in range(11):   # bars of the wheel between the holes
        a = math.radians(62 + (i - .5) * 28.5); w_ = .10 if i < 10 else .55; a += 0 if i < 10 else .45; w0_ = .20 if i < 10 else .55; q = [P(.0235, a - w0_, .0086), P(.0235, a + w0_, .0086), P(.0445, a + w_ * .9, .0086), P(.0340, a + w_ * .62, .0086), P(.0340, a - w_ * .62, .0086), P(.0445, a - w_ * .9, .0086)]; o.append(obj('bar', q, [(0, 1, 3, 4), (4, 3, 2, 5)], chrome, coll='vx'))
    for a in holes: o.append(standing(lathe([(.0066, .0070), (.0078, .0070), (.0082, .0086), (.0074, .0094), (.0066, .0088)], chrome, seg=18), P(.0342, a, 0), nn)); o.append(standing(lathe([(0, .0036), (.0014, .0036)], black, seg=6), P(.0342, a, 0), nn))
    o.append(tube([P(.036, math.radians(-14), .009), P(.044, math.radians(-16), .012), P(.052, math.radians(-15), .006)], .0016, chrome, 6))
    for s_ in (-1, 1):
        for y_ in (.018, .066): o.append(box((s_ * .062 - .013, y_ - .005, .102), (s_ * .062 + .013, y_ + .005, .128), ph, .004))
        o.append(lathe([(0, .104), (.0045, .104), (.0045, .114), (0, .115)], chrome, (s_ * .040, .042, 0), 12))
        o.append(standing(lathe([(0, -.020), (.0275, -.020), (.0300, -.016), (.0305, -.004), (.0280, .008), (.0200, .016), (0, .020)], ph, seg=32), (s_ * .088, .042, .128), (s_ * .16, 0, 1)))
    v, f = [], []; m_ = 14; g = 16   # handle: arched, flat underneath
    for i in range(m_ + 1):
        q = i / m_ * 2 - 1; x = q * .092; z = .149 - .012 * q * q; rw, rh = .0150 + .004 * q * q, .0105 + .003 * q * q
        v += [(x, .042 + rw * math.cos(j / g * math.tau), z + rh * math.sin(j / g * math.tau) * (1 if math.sin(j / g * math.tau) > 0 else .6)) for j in range(g)]
    f = [(i * g + j, (i + 1) * g + j, (i + 1) * g + (j + 1) % g, i * g + (j + 1) % g) for i in range(m_) for j in range(g)] + [tuple(range(g)), tuple(range(m_ * g, m_ * g + g))[::-1]]; q = obj('handle', v, f, ph, True, coll='vx'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); bm.free(); q.data.set_sharp_from_angle(angle=math.radians(50)); o.append(boxuv(q))
    path = [V(p) for p in ((-.100, .044, .112), (-.128, .040, .060), (-.140, .020, .016), (-.150, -.040, .010), (-.150, -.085, .010), (-.120, -.120, .010), (-.108, -.075, .010))]; co = []; turns = 46; per = 6   # coiled cord
    for i in range(turns * per + 1):
        q = i / (turns * per) * (len(path) - 1); a = min(int(q), len(path) - 2); e = q - a; p0, p1 = path[max(a - 1, 0)], path[min(a + 2, len(path) - 1)]; A_, B_ = path[a], path[a + 1]; c_ = .5 * (2 * A_ + (B_ - p0) * e + (2 * p0 - 5 * A_ + 4 * B_ - p1) * e * e + (3 * A_ - p0 - 3 * B_ + p1) * e ** 3); d_ = (B_ - A_).normalized(); u_ = d_.orthogonal().normalized(); w_ = d_.cross(u_); th_ = i / per * math.tau; co.append(c_ + (u_ * math.cos(th_) + w_ * math.sin(th_)) * .0052)
    o.append(tube(co, .0016, ph, 5, k=1)); o.append(tube([(.05, .100, .012), (.06, .150, .004), (.14, .175, .004)], .0026, ph, 6)); return o
move(telephone(), (ex + .46, ey - .20, eh), math.pi - .22); solid(ex - 1, ey - .47, ex + 1, ey + .47)
scan('desk_lamp_arm_01', (ex + .80, ey - .22, eh), math.radians(200), .82, 3600, tint=(.10, .13, .11)); cup(ex - .34, ey - .04, eh, 2.2)
lathe([(0, 0), (.036, 0), (.038, .004), (.038, .095), (.0355, .095), (.035, .006), (0, .006)], covers[0], (ex - .20, ey - .22, eh), 28)
for i in range(5): a = i * 1.3; tube([(ex - .20 + .018 * math.cos(a), ey - .22 + .018 * math.sin(a), eh + .010), (ex - .20 + .036 * math.cos(a), ey - .22 + .036 * math.sin(a), eh + .165 + .012 * (i % 3))], .0036, (paint, red, paint, black, pw)[i], 6)

# ---------- the post, spectacles and shelf at the desk ----------
kraft = mat('kraft paper', color=(.52, .36, .19), rough=.9); wool = mat('grey herringbone', 'poly_wool_herringbone', .12, (.62, .60, .56), 1, double=True); plaid = mat('blanket wool', files=cloth_maps('blanket', '#8a3b22', '#d8b878', seed=9), size=.12, rough=1, res=512, double=True)
def envelope(w=.238, d=.104, m=leafm, stamp=True, flap=False):
    o = [box((-w / 2, -d / 2, 0), (w / 2, d / 2, .0016), m, .0004, 0)]
    if flap: o.append(obj('flap', [(-w / 2, d / 2, .0010), (w / 2, d / 2, .0010), (w * .06, d / 2 + .050, .009), (-w * .06, d / 2 + .050, .009)], [(0, 1, 2, 3), (3, 2, 1, 0)], m, coll='vx'))
    if stamp: o += [box((w / 2 - .030, d / 2 - .034, .0016), (w / 2 - .009, d / 2 - .009, .0018), leafm, 0), box((w / 2 - .0285, d / 2 - .0325, .0018), (w / 2 - .0105, d / 2 - .0105, .0019), covers[R.choice((1, 3))], 0), *[box((-.030, -.006 - k * .012, .0016), (-.030 + (.075, .060, .068)[k], -.0048 - k * .012, .00168), black, 0) for k in range(3)]]
    return o
z = eh
for k in range(9): move(envelope(m=(leafm, leafm, kraft)[k % 3], stamp=k == 8), (ex + .36 + R.uniform(-.004, .004), ey + .32 + R.uniform(-.003, .003), z), .18 + R.uniform(-.05, .05)); z += .0021
move(envelope(flap=True, stamp=False), (ex + .03, ey + .385, eh + .009), 2.85)
o = [box((-.115, -.0045, .0004), (-.02, .0045, .0016), chrome, .0004, 0), box((-.022, -.0065, 0), (.045, .0065, .006), teak, .002, 0)]; move(o, (ex + .30, ey + .20, eh), -.55)   # paper knife
scan('round_spectacles', (ex - .07, ey + .24, eh + .0088), 2.7, 1, 2600); scan('vintage_stapler', (ex + .13, ey - .16, eh), 1.9, 1, 2200, tag='grey', tint=(.10, .10, .095))
sz = 1.62; slabw('F', ex - .62, ex + .62, 0, .215, sz - .022, sz, teak, .004, 0)   # a shelf on iron brackets
for u in (ex - .45, ex + .45): slabw('F', u - .012, u + .012, 0, .003, sz - .20, sz - .022, black, .001); slabw('F', u - .012, u + .012, .003, .18, sz - .026, sz - .022, black, .001); tube([W('F', u, .004, sz - .18), W('F', u, .09, sz - .10), W('F', u, .165, sz - .027)], .004, black, 6)
x = ex - .54
while x < ex - .06: t = R.uniform(.018, .040); spine('F', x, t, sz, R.uniform(.19, .255), .185 - R.uniform(0, .012), R.uniform(.14, .165), clothb); x += t + .0008
o = [box((-.012, -.075, 0), (.012, .075, .15), teak, .004), box((-.085, -.060, 0), (-.012, .060, .012), teak, .003)]; move(o, tuple(W('F', x + .016, .10, sz)), math.pi)
def radio():
    """A small table set in a walnut case: cloth over the speaker, a brass dial without station names, two knobs."""
    gold = bpy.data.materials['grille cloth']; o = [box((-.155, -.075, .008), (.155, .075, .185), teak, .014, 0), box((-.140, -.0775, .026), (.030, -.0745, .168), gold, .003), box((.045, -.0785, .078), (.140, -.0745, .168), brass, .004)]
    for s_ in (-1, 1): o += [box((s_ * .12 - .012, -.06, 0), (s_ * .12 + .012, .06, .009), black, .002), standing(lathe([(0, 0), (.0145, 0), (.0150, .003), (.0120, .014), (.0105, .0165), (0, .0165)], black, seg=24), (.092 + s_ * .026, -.0755, .046), (0, -1, 0))]
    for i in range(4): z = .046 + i * .034; o.append(box((-.140, -.0805, z), (.030, -.0770, z + .004), teak, .001, 0))
    o.append(standing(lathe([(0, 0), (.036, 0), (.036, .002), (0, .002)], leafm, seg=36), (.0925, -.0785, .123), (0, -1, 0)))
    for i in range(20): a = math.radians(-130 + i * 13.7); o.append(box((-.0004, -.0812, .026 if i % 5 else .022), (.0004, -.0806, .033), black, 0)); o[-1].matrix_basis = Matrix.Translation((.0925, 0, .123)) @ Matrix.Rotation(a, 4, 'Y')
    q = box((-.0006, -.0822, -.004), (.0006, -.0815, .030), red, 0); q.matrix_basis = Matrix.Translation((.0925, 0, .123)) @ Matrix.Rotation(.6, 4, 'Y'); return o + [q]
move(radio(), tuple(W('F', ex + .34, .105, sz)), math.pi - .06)
def basket(x, y):
    """A sheet-steel waste basket with a rolled rim and some crumpled paper."""
    lathe([(0, .004), (.108, .004), (.112, .010), (.142, .300), (.146, .304), (.146, .310), (.140, .311), (.137, .300), (.106, .016), (0, .014)], mat('basket enamel', 'painted_plaster_wall', .5, (.20, .30, .24), .6, nscale=.2), (x, y, 0), 40)
    def ball(p, r_): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); s_ = R.random() * 9; [setattr(v, 'co', v.co * r_ * (1 + .22 * math.sin(v.co.x * 5 + s_) * math.sin(v.co.y * 6 + s_ * 2) + .16 * abs(math.sin(v.co.z * 9 + v.co.x * 7 + s_)) - R.uniform(0, .13))) for v in bm.verts]; me = bpy.data.meshes.new('paper'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('paper', me); bpy.context.scene.collection.objects.link(o); me.materials.append(leafm); me.shade_flat(); o['bake'] = 'vx'; o.location = p; bpy.context.view_layer.update(); boxuv(o)
    for q, r_ in (((.03, .02, .16), .045), ((-.05, .03, .19), .042), ((.02, -.05, .215), .044), ((-.02, .06, .235), .036)): ball((x + q[0], y + q[1], q[2]), r_)
    ball((x + .02, y + .27, .030), .033); solid(x - .15, y - .15, x + .15, y + .15)
basket(1.20, -3.74)

# ---------- curtains, floor lamp, ashtray, magazines, blanket, newspaper ----------
drape = mat('curtain weave', 'rough_linen', .4, (1.75, 1.18, .52), 1, thin=.35); tube([W('L', -2.98, .125, 2.955), W('L', 2.70, .125, 2.955)], .011, brass, 12)
for u in (-2.98, 2.70): q = lathe([(0, -.014), (.012, -.012), (.020, 0), (.012, .014), (0, .017)], brass, seg=18); standing(q, W('L', u, .125, 2.955), (0, -1 if u < 0 else 1, 0))
for u in (-2.86, -.14, 2.58): slabw('L', u - .012, u + .012, 0, .128, 2.935, 2.948, brass, .002); slabw('L', u - .016, u + .016, 0, .004, 2.90, 2.985, brass, .001)
for u, w_ in ((-2.70, .46), (2.42, .46)):
    q = cloth('L', u, w_, .33, 2.94, drape, folds=6, depth=.036, off=.125, gather=.93); q['fine'] = .2
    for i in range(7): c = W('L', u - w_ / 2 + .02 + i * (w_ - .04) / 6, .125, 2.955); o = lathe([(.0125, -.002), (.0155, -.002), (.0155, .002), (.0125, .002), (.0125, -.002)], brass, seg=16); standing(o, c, (0, 1, 0))
flx, fly = -2.02, -2.86; lathe([(0, 0), (.135, 0), (.138, .006), (.130, .014), (.060, .022), (.018, .030), (.012, .045), (.0095, .06), (.0095, .78), (.014, .785), (.014, .80), (.0095, .805), (.0095, 1.36), (.016, 1.365), (.016, 1.40), (0, 1.40)], brass, (flx, fly, 0), 36)
lathe([(.205, 1.28), (.206, 1.284), (.122, 1.568), (.120, 1.568), (.202, 1.282)], shade, (flx, fly, 0), 48); [tube([(flx + .012 * math.cos(a), fly + .012 * math.sin(a), 1.395), (flx + .124 * math.cos(a), fly + .124 * math.sin(a), 1.560)], .0016, brass, 5) for a in (0, 2.09, 4.19)]; tube([(flx + .035, fly + .02, 1.37), (flx + .036, fly + .02, 1.22)], .0011, brass, 5); lamp((flx, fly, 1.45), 22, (1, .70, .38), .035); solid(flx - .15, fly - .15, flx + .15, fly + .15)
tube([(flx - .12, fly - .02, .006), (flx - .34, fly - .22, .005), (-2.45, -3.30, .005), (-3.05, -3.72, .005), (-3.40, -3.965, .006), (-3.42, -3.985, .10)], .0032, black, 6)
asx, asy = -2.10, 1.62; lathe([(0, 0), (.112, 0), (.116, .008), (.105, .018), (.030, .028), (.010, .045), (.0085, .06), (.0085, .50), (.014, .51), (.014, .53), (.045, .545), (.082, .550), (.090, .562), (.088, .572), (.078, .562), (.050, .556), (0, .556)], brass, (asx, asy, 0), 36); lathe([(0, .558), (.062, .558), (.076, .576), (.079, .576), (.080, .570), (.064, .552)], mat('amber glass', color=(.30, .12, .025), rough=.08), (asx, asy, 0), 32); solid(asx - .11, asy - .11, asx + .11, asy + .11)
def magazines(x, y, a):
    """A bent-wire rack with a few folded papers and magazines standing in it."""
    o = []; w = .38
    for s_ in (-1, 1):
        o.append(tube([(s_ * w / 2, -.13, .006), (s_ * w / 2, -.02, .11), (s_ * w / 2, -.115, .34)], .0042, black, 8, k=6)); o.append(tube([(s_ * w / 2, .13, .006), (s_ * w / 2, .02, .11), (s_ * w / 2, .115, .34)], .0042, black, 8, k=6))
    for y_ in (-1, 1): o += [tube([(-w / 2, y_ * .115, .34), (w / 2, y_ * .115, .34)], .0042, black, 8), tube([(-w / 2, y_ * .072, .215), (w / 2, y_ * .072, .215)], .0030, black, 6), tube([(-w / 2, y_ * .020, .11), (w / 2, y_ * .020, .11)], .0034, black, 6)]
    for i, (d_, t_, h_, w_, m) in enumerate(((-.045, -.30, .30, .22, sleevem), (-.026, -.20, .285, .215, covers[1]), (-.010, -.10, .33, .29, news), (.012, .06, .29, .21, sleevem), (.030, .20, .275, .205, covers[3]), (.045, .27, .32, .28, news))):
        q = box((-w_ / 2, -.003, 0), (w_ / 2, .003, h_), m, .001, 2)
        if m in (sleevem, news):   # one picture from the sheet on the front
            l = q.data.uv_layers['uv'].data; u0_, v0_, us, vs = (i % 2 * .5, .5 if i < 2 else 0, .5, .5) if m is sleevem else (.02, .5, .9, .42)
            for f_ in q.data.polygons:
                for li in f_.loop_indices: c_ = q.data.vertices[q.data.loops[li].vertex_index].co; l[li].uv = (u0_ + us * (c_.x / w_ + .5), v0_ + vs * c_.z / h_)
        q.matrix_basis = Matrix.Translation((R.uniform(-.03, .03), d_ * .55, .112)) @ Matrix.Rotation(-t_, 4, 'X'); o.append(q)
    move(o, (x, y, 0), a); solid(x - .22, y - .22, x + .22, y + .22)
news = mat('newsprint', files=cm.newsprint(art), size=1, color=(.62, .62, .60), rough=.95); sleevem = mat('record sleeves', files=cm.sleeves(art), size=1, rough=.6)
magazines(-2.92, 1.66, math.pi / 2 + .25)
def folded_paper(x, y, z, a, w=.29, d=.375):
    """A newspaper folded in half and read: the sheets have slid a little and the fold has a belly."""
    o = []
    for k in range(5):
        nx, ny = 14, 18; v, f, t = [], [], []; sx_, sy_, ra = R.uniform(-.004, .004), R.uniform(-.005, .005), R.uniform(-.012, .012)
        for j in range(ny + 1):
            for i in range(nx + 1): u_, w_ = i / nx, j / ny; h_ = .0018 + k * .0021 + .0055 * math.exp(-(u_ / .10) ** 2) * (k / 4) + (.010 * max(0, u_ - .72) * max(0, w_ - .6) * 8 * (k == 4)) + .0007 * math.sin(u_ * 7 + w_ * 4 + k); v.append((-w / 2 + u_ * w + sx_, -d / 2 + w_ * d + sy_, h_)); t.append((.03 + .94 * u_, .02 + .96 * w_))
        f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)] if k == 4 else [(0, nx, ny * (nx + 1) + nx, ny * (nx + 1))]; q = obj('paper', v, f, news, True, [t[i] for q_ in f for i in q_], 'vx'); q.data.materials[0] = news if k == 4 else leafm; q.matrix_basis = Matrix.Rotation(ra, 4, 'Z'); q['fine'] = .06; o.append(q)
    o.append(tube([(-w / 2 + .002, -d / 2 + .004, .0065), (-w / 2 + .002, d / 2 - .004, .0065)], .0062, leafm, 10)); move(o, (x, y, z), a)
folded_paper(tx - .01, ty + .31, .4004, .12)
def blanket():
    """A wool throw left over the back of the sofa, in the sofa's own coordinates."""
    P = [V((0, y, z)) for y, z in ((.60, .474), (.47, .478), (.34, .478), (.262, .490), (.236, .540), (.214, .64), (.182, .745), (.140, .830), (.080, .872), (.010, .866), (-.050, .820), (-.074, .740), (-.080, .640))]; C = []
    for i in range(len(P) - 1):
        a, b, p0, p1 = P[i], P[i + 1], P[max(0, i - 1)], P[min(len(P) - 1, i + 2)]
        for j in range(4): t = j / 4; C.append(.5 * (2 * a + (b - p0) * t + (2 * p0 - 5 * a + 4 * b - p1) * t * t + (3 * a - p0 - 3 * b + p1) * t ** 3))
    C.append(P[-1]); nx = 26; v, f, t = [], [], []; run = 0
    for j, c in enumerate(C):
        run += (c - C[j - 1]).length if j else 0; T_ = (C[min(j + 1, len(C) - 1)] - C[max(0, j - 1)]).normalized(); N_ = V((0, T_.z, -T_.y)); N_ = N_ if N_.z > 0 or (abs(N_.z) < .5 and N_.y > 0) else -N_
        for i in range(nx + 1): u_ = i / nx; x = .30 + (u_ - .5) * .52 + .020 * math.sin(run * 6) + .012 * math.sin(run * 13 + u_ * 5); h_ = .006 + .006 * (1 + math.sin(u_ * 19 + 1.5 * math.sin(run * 4))) * (.5 + .5 * math.sin(run * 5 + 1) ** 2); v.append(c + V((x, 0, 0)) + N_ * h_); t.append((u_ * .52 / .12, run / .12))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(len(C) - 1) for i in range(nx)]; q = obj('blanket', v, f, plaid, True, [t[i] for q_ in f for i in q_], 'vx'); q['fine'] = .06; o = [q]
    for i in range(0, 46): a = v[int(i / 45 * nx)]; b_ = v[int(i / 45 * nx) + nx + 1]; x = .30 + (i / 45 - .5) * .52; y_ = V((x, a.y, a.z)); o.append(tube([y_, y_ + V((R.uniform(-.006, .006), .022, -.003)), y_ + V((R.uniform(-.010, .010), .042, -.007))], .0011, plaid, 5, k=2))
    return o
move(blanket(), (-3.36, sy, 0), -math.pi / 2)

# ---------- record player and sleeves on the bookcase ----------
def player():
    case = mat('player leatherette', 'brown_leather', .25, (.62, .86, .86), .95, nscale=.6); o = [box((-.19, -.145, .008), (.19, .145, .112), case, .010, 0), box((-.178, -.133, .1125), (.178, .133, .1145), leafm, .001, 0)]
    for sx_ in (-1, 1): o += [box((sx_ * .172 - .016, -.1475, .080), (sx_ * .172 + .002 * sx_, -.1435, .110), chrome, .001) if False else box((sx_ * .13 - .014, -.1485, .078), (sx_ * .13 + .014, -.1445, .118), brass, .0015), *[lathe([(0, 0), (.010, 0), (.010, .008), (0, .008)], black, (sx_ * .16, k * .115, 0), 12) for k in (-1, 1)]]
    o.append(tube([(-.05, -.147, .064), (-.045, -.166, .060), (.045, -.166, .060), (.05, -.147, .064)], .0055, case, 8)); c = (-.040, .004); vin = mat('record vinyl', color=(.012, .012, .013), rough=.22)
    pr_ = [(0, .1165), (.128, .1165), (.130, .120), (.130, .123), (.126, .1238)] + [(r_, .1238 + (.00025 if i % 2 else 0)) for i, r_ in enumerate([.1245 - k * .0021 for k in range(35)])] + [(.050, .1238), (.0495, .1241), (.0035, .1241)]; o.append(lathe([p for p in pr_ if p[0] >= .0495] + [(.0495, .1240)], vin, (*c, 0), 56)); o.append(lathe([(.0500, .1239), (.0498, .1243), (.004, .1243)], covers[1], (*c, 0), 40)); o.append(lathe([(0, .124), (.0035, .124), (.0035, .131), (0, .133)], chrome, (*c, 0), 12)); o.append(lathe([(0, .1146), (.134, .1146), (.136, .1160), (.134, .1172), (0, .1172)], chrome, (*c, 0), 56))
    px, py = .142, .085; o += [lathe([(0, .1146), (.021, .1146), (.021, .124), (.014, .128), (.014, .141), (0, .143)], black, (px, py, 0), 24), tube([(px, py + .030, .137), (px, py, .139), (px - .010, py - .09, .138), (px - .040, py - .160, .1335)], .0048, leafm, 10), box((px - .052, py - .186, .1265), (px - .030, py - .152, .1375), leafm, .003)]
    for i in range(2): o.append(lathe([(0, .1146), (.0115, .1146), (.0110, .127), (0, .128)], brass, (.150 - i * .034, -.112, 0), 18))
    L_ = [box((-.19, 0, 0), (.19, .042, .29), case, .010, 0), box((-.176, -.0012, .012), (.176, .001, .278), leafm, .001, 0)]
    for q in L_: q.matrix_basis = Matrix.Translation((0, .140, .114)) @ Matrix.Rotation(-.10, 4, 'X')
    return o + L_
move(player(), (qx - .60, L - .215, qh), 0)
def sleeve(i, w=.315, t=.0035):
    q = box((-w / 2, 0, 0), (w / 2, t, w), sleevem, .0006, 0); l = q.data.uv_layers['uv'].data
    for f_ in q.data.polygons:
        for li in f_.loop_indices: c_ = q.data.vertices[q.data.loops[li].vertex_index].co; l[li].uv = (i % 2 * .5 + .003 + .494 * (c_.x / w + .5), (0 if i > 1 else .5) + .003 + .494 * c_.z / w)
    return q
for k, (i, x, d_, r_) in enumerate(((3, 1.965, .048, 0), (1, 1.950, .058, 0), (0, 1.935, .068, 0), (2, 1.990, .080, 0))): q = sleeve(i); q.matrix_basis = Matrix.Translation((x, L - d_ - .062, qh + .0005)) @ Matrix.Rotation(-.19, 4, 'X')

# ---------- coat stand with a hat, a coat and an umbrella ----------
def stand(x, y):
    o = [lathe([(0, .16), (.020, .16), (.026, .18), (.018, .21), (.0165, .30), (.0165, 1.60), (.022, 1.62), (.024, 1.66), (.017, 1.70), (.020, 1.74), (.012, 1.775), (.016, 1.80), (.010, 1.825), (0, 1.832)], teak, seg=24)]
    for i in range(4): a = i * math.tau / 4 + .5; c_, s_ = math.cos(a), math.sin(a); o.append(tube([(.012 * c_, .012 * s_, .26), (.09 * c_, .09 * s_, .17), (.19 * c_, .19 * s_, .035), (.235 * c_, .235 * s_, .016)], .0125, teak, 10))
    for i in range(6): a = i * math.tau / 6 + .2; c_, s_ = math.cos(a), math.sin(a); o.append(tube([(.014 * c_, .014 * s_, 1.64), (.075 * c_, .075 * s_, 1.655), (.118 * c_, .118 * s_, 1.71), (.110 * c_, .110 * s_, 1.755)], .0085, teak, 8)); o.append(lathe([(0, 0), (.011, .004), (.013, .012), (.009, .020), (0, .023)], teak, (.110 * c_, .110 * s_, 1.748), 14))
    move(o, (x, y, 0)); solid(x - .28, y - .28, x + .24, y + .24)
def scarf(x, y, z, a):
    """A wool scarf thrown over a peg: gathered at the top, the two tails falling to different lengths in loose folds."""
    o = []; k = 26
    for s_, ln in ((-1, .62), (1, .78)):
        m_ = 30; v, uv = [], []
        for j in range(m_ + 1):
            q = j / m_; w = .030 + .062 * min(1, q * 2.6) ** .7; out_ = s_ * (.022 * math.sin(min(1, q * 7) * 1.57) + .012 * q)
            for i in range(k + 1): u_ = i / k * 2 - 1; fold = (.012 - .003 * q) * math.sin(u_ * 8.5 + s_ + .9 * math.sin(q * 3)) + .004 * math.sin(u_ * 17 + q * 5); v.append((u_ * w + .010 * math.sin(q * 4 + s_), out_ + fold * min(1, .25 + q * 4), z + .012 * math.cos(min(1, q * 7) * 1.57) - q * ln - .010 * u_ * u_ * (1 - q))); uv.append((i / k * .20 / .12, q * ln / .12))
        f = [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(m_) for i in range(k)]; q = obj('scarf', v, f, wool, True, [uv[i] for q_ in f for i in q_], 'vx'); q['fine'] = .07; o.append(q)
        for i in range(0, k + 1): e = V(v[m_ * (k + 1) + i]); o.append(tube([e, e + V((R.uniform(-.004, .004), R.uniform(-.004, .004), -.045))], .0012, wool, 5))
    move(o, (x, y, 0), a)
def umbrella(x, y, z, a):
    """A furled umbrella hung by its crook, the cloth wound round the ribs and held by a strap."""
    k, m_ = 48, 26; v = []
    for j in range(m_ + 1):
        q = j / m_; r_ = .0085 + .0165 * math.sin(min(1, q * 1.15) ** .8 * 2.75) + .002
        for i in range(k): b = i / k * math.tau + q * 2.2; v.append((r_ * (1 + .22 * (abs(math.sin(b * 4)) ** .6 - .5)) * math.cos(i / k * math.tau), r_ * (1 + .22 * (abs(math.sin(b * 4)) ** .6 - .5)) * math.sin(i / k * math.tau), -.17 - q * .58))
    o = [boxuv(obj('umbrella', v, [(j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k) for j in range(m_) for i in range(k)], mat('umbrella cloth', color=(.022, .024, .032), rough=.75), True, coll='vx'))]
    o += [tube([(0, 0, -.18), (0, 0, -.03), (0, .006, .012), (0, .030, .034), (0, .056, .018), (0, .062, -.012)], .0072, teak, 12), lathe([(.0078, -.176), (.0095, -.174), (.0095, -.160), (.0078, -.158)], brass, seg=18), lathe([(0, -.815), (.0028, -.812), (.0040, -.752), (.0070, -.748), (0, -.746)], chrome, seg=12), lathe([(.0250, -.470), (.0262, -.468), (.0262, -.456), (.0250, -.454)], black, seg=24)]
    move(o, (x, y, z), a)
def hat(x, y, z, a):
    """A felt hat with a creased crown, a ribbon and a snapped brim."""
    k = 48; prof = [(.148, .010), (.140, .004), (.118, .000), (.100, .002), (.0935, .008), (.092, .030), (.090, .062), (.084, .090), (.070, .104), (.045, .106), (.020, .102), (.002, .100)]; v = []
    for r_, h_ in prof:
        for i in range(k): b = i / k * math.tau; X_, Y_ = r_ * math.cos(b) * .90, r_ * math.sin(b) * 1.10; cr = max(0, h_ - .06) / .046; dent = .030 * cr * math.exp(-(X_ / .022) ** 2) * (1 if abs(Y_) < .09 else .4); pin = .012 * cr * max(0, -math.sin(b)) ** 2 * abs(math.cos(b)); v.append((X_ - math.copysign(pin, X_), Y_, h_ - dent + (.020 * abs(math.cos(b)) ** 3 - .012 * max(0, -math.sin(b))) * max(0, (r_ - .10) / .048)))
    f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(prof) - 1) for i in range(k)] + [tuple(range((len(prof) - 1) * k, len(prof) * k))]; felt = mat('hat felt', color=(.085, .070, .055), rough=.95, double=True); o = [obj('hat', v, f, felt, True, coll='vx')]; boxuv(o[0]); bd = [(.0945, .009), (.0936, .032)]; vb = [(r_ * math.cos(i / k * math.tau) * .90, r_ * math.sin(i / k * math.tau) * 1.10, h_) for r_, h_ in bd for i in range(k)]; o.append(boxuv(obj('ribbon', vb, [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], black, True, coll='vx')))
    for q in o: q.matrix_basis = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(.16, 4, 'X')
cox, coy = 3.17, 2.62; stand(cox, coy); pg_ = lambda i, r_: (cox + r_ * math.cos(i * math.tau / 6 + .2), coy + r_ * math.sin(i * math.tau / 6 + .2)); scarf(*pg_(3, .075), 1.672, 3 * math.tau / 6 + .2 + math.pi / 2 - .25); umbrella(cox - .030, coy - .108, 1.685, -2.0); hat(cox + .012, coy + .004, 1.752, .7)

# ---------- wall fittings ----------
slabw('B', -.16, .16, 0, .115, 2.66, 2.90, teak, .008, 0); slabw('B', -.135, .135, .114, .118, 2.685, 2.875, bpy.data.materials['grille cloth'], .002)   # the loudspeaker over the door
for i in range(5): z = 2.71 + i * .035; slabw('B', -.135, .135, .117, .121, z, z + .005, teak, .001, 0)
slabw('R', 3.02, 3.10, 0, .022, 1.44, 1.56, mat('thermostat', color=(.42, .34, .20), rough=.35, metal=.6), .006); slabw('R', 3.03, 3.09, .022, .024, 1.52, 1.535, leafm, 0)
tube([W('L', 3.05, .10, .10), W('L', 2.90, .22, .006), W('L', 2.72, .06, .006), W('L', 2.55, .012, .06), W('L', 2.55, .010, .30)], .0032, black, 6); slabw('L', 2.514, 2.586, 0, .006, .28, .395, china, .002)   # flex of the television set
# ---------- two objects to open ----------
nt = V((math.sin(math.radians(40)), -math.cos(math.radians(40)), 0)); tvp = V((vx_, vy_, .66)) + nt * .24; anchor('tv59', tvp, nt, .66, .56, view=tuple(tvp + nt * 1.35 + V((0, 0, .50))), to=tuple(tvp), hit=(.70, .62, .30))
anchor('desk57', (ex, ey + .1, eh + .10), (0, 1, 0), 1.9, .30, view=(ex - .42, ey + 1.75, 1.66), to=(ex + .02, ey + .05, .98), hit=(1.95, .36, .9))

# ---------- plants, notice board, switches ----------
for s_, u in (('B', .98), ('F', .98)): slabw(s_, u - .036, u + .036, 0, .006, 1.16, 1.275, china, .002); slabw(s_, u - .005, u + .005, .005, .016, 1.205, 1.232, china, .001)
for s_, u in (('B', -1.9), ('R', 3.1), ('F', 1.35)): slabw(s_, u - .036, u + .036, 0, .006, .28, .395, china, .002)
scan('potted_plant_02', (-2.88, -3.36, 0), 1.0, 1.25, 4600, block=True); scan('potted_plant_02', (-1.16, 3.58, 0), 2.6, 1.0, 4600, block=True)
cork = mat('cork', 'linoleum_brown', .5, (.62, .62, .58), 1); obj('cork', [W('F', x, .012, z) for x, z in ((-2.55, 1.18), (-1.05, 1.18), (-1.05, 2.08), (-2.55, 2.08))], [(0, 1, 2, 3)], cork); o = bpy.data.objects['cork']; o.data.flip_normals() if o.data.polygons[0].normal.y < 0 else None; boxuv(o); moulding('F', -2.55, -1.05, 1.18, 2.08, [(0, .010), (0, .024), (.034, .024), (.034, 0)], birch, outside=True)
for x, z, w, h, a, m in ((-2.25, 1.72, .216, .279, .03, leafm), (-1.93, 1.78, .216, .279, -.04, leafm), (-1.62, 1.66, .28, .216, .02, manila), (-1.32, 1.80, .15, .20, -.05, leafm), (-1.95, 1.42, .13, .18, .06, manila), (-1.36, 1.44, .216, .14, .0, leafm)):
    q = box((-w / 2, -h / 2, 0), (w / 2, h / 2, .0015), m, 0, 1); q.matrix_basis = Matrix.Translation(W('F', x, .0135, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(a, 4, 'Z'); standing(lathe([(0, 0), (.003, 0), (.005, .006), (.0045, .009), (0, .010)], red if x < -1.7 else brass, seg=10), W('F', x, .015, z + h / 2 - .015), (0, 1, 0))

for o in bpy.data.objects:
    if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine') and o.data.materials: o['fine'] = {'window steel': .30, 'teak': .22, 'birch': .28, 'metal_office_desk': .20, 'potted_plant_02_pot': .3, 'modern_arm_chair_01_legs': .26, 'mid_century_lounge_chair': .055, 'blind slat': .4, 'cove base': .3, 'blind tape': .25}.get(o.data.materials[0].name, .14)
room['stand'] = {'p': [.1, 3.0], 'yaw': 0}
V0 = {'enter': ((.1, -3.7, 1.62), (.0, 1, 1.25), 76), 'pencils': ((rx - 2.35, cy + .5, 1.55), (rx, cy, 1.0), 58), 'sofa': ((1.3, 2.3, 1.55), (-3.0, -.6, .95), 66), 'desk': ((.75, -1.75, 1.6), (2.55, -3.6, .85), 58), 'type': ((1.55, -2.95, 1.35), (1.72, -3.55, .86), 50), 'player': ((1.45, 3.0, 1.35), (1.62, 3.8, .92), 52), 'table': ((-1.15, .55, .85), (-1.63, .02, .40), 60), 'coat': ((2.0, 1.7, 1.5), (3.15, 2.62, 1.3), 56), 'corner': ((1.0, 1.6, 1.55), (2.6, 4, 1.05), 66), 'desk2': ((2.35, -2.75, 1.35), (2.45, -3.6, .82), 60), 'lounge': ((-.9, .3, 1.35), (-2.6, .2, .55), 66), 'left': ((.2, -1.0, 1.55), (-3.2, -3.2, 1.0), 66), 'wall': ((-.6, .3, 1.6), (3.5, .12, 1.35), 74), 'pics': ((-1.5, 1.9, 1.6), (-1.7, 4, 1.65), 60), 'near': ((rx - .56, .02, 1.02), (rx - .08, .0, .84), 50), 'one': ((rx - .56, Y(19), 1.12), (rx - .10, Y(19), .815), 40), 'cards': ((rx - .8, cy + .9, 1.25), (rx - .1, cy + 1.05, .84), 42), 'tv': ((-.6, .9, 1.5), (-2.9, 4, .9), 58), 'back': ((-.8, 3.4, 1.62), (.8, -4, 1.2), 74)}
finish(V0, light=2048)
