"""The way in: the vestibule of a civic building of the 1920s on a bright morning. Chequered marble, fluted pilasters, a coffered ceiling, a school bell on its frame."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, ornament
start('entrance', 8, 8, 4.2, ambience='vestibule', exposure=1.9, first=True); H, L, T = 4, 4, 4.2; art = f'{CACHE}/art'; os.makedirs(art, exist_ok=True)
sky('ballawley_park', 5, turn=math.radians(301.5), view_exposure=1.0, tint=(1, .96, .90)); sun((.74, .30, -.232), 70, (1, .83, .60), 1.0)

# ---------- drawn surfaces ----------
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
def slab_marble(name, base, dark, light, seed, S=1024):
    """Pale veined marble: long slanting veins that split and heal, soft clouds, no blotches."""
    p = {m: f'{art}/{name}_{m}.png' for m in 'dr'}
    if not all(os.path.exists(q) for q in p.values()):
        r = np.random.default_rng(seed); yy, xx = np.mgrid[0:S, 0:S] / S; a, b, c = noise(S, 2, r, 6), noise(S, 3, r, 6), noise(S, 14, r, 4); u = (xx * 2 + yy * 3) + a * 1.5
        def lines(q, sharp): return np.exp(-np.abs(np.sin(q * math.pi)) * sharp)
        v = lines(u + b * .5, 26) * (.25 + 1.2 * (b + .15).clip(0, 1)) + .5 * lines(u * 2 + c * .25 + .3, 44) * (a + .3).clip(0, 1) + .35 * lines((xx * 3 - yy) + b * 1.4, 60) * (c + .3).clip(0, 1); soft = lines(u + b * .5, 5) * .30; g = ornament.rgb(base)[None, None] * (1 + b * .10 + c * .05)[..., None]
        g += (ornament.rgb(light) - g) * (a * .8).clip(0, .5)[..., None]; g += (ornament.rgb(dark) - g) * (v * .8 + soft).clip(0, .85)[..., None]; Image.fromarray(g.clip(0, 255).astype(np.uint8)).save(p['d']); Image.fromarray(np.dstack([np.full((S, S), 255.), 255 * (.85 + c * .2), np.zeros((S, S))]).clip(0, 255).astype(np.uint8)).save(p['r'])
    return p
def noise(n, cells, r, o=4): return ornament.noise(n, n, cells, r, o)
def chequer(S=2048, k=6):
    """k x k marble squares, every one cut from another part of the block, with hair joints and a worn polish."""
    out = {m: f'{art}/chequer_{m}.png' for m in 'dnr'}
    if all(os.path.exists(p) for p in out.values()): return out
    a = np.asarray(Image.open(ornament.marble(art, 'pale', '#cdc3b0', '#8d8375', .75, 21, 2048)['d']), np.float32); b = np.asarray(Image.open(ornament.marble(art, 'black', '#1d1e1f', '#a9a396', .55, 33, 2048)['d']), np.float32)
    r = np.random.default_rng(4); e = np.linspace(0, S, k + 1).round().astype(int); d = np.zeros((S, S, 3), np.float32); n = np.zeros((S, S, 3), np.float32); n[..., 2] = 1; ro = np.zeros((S, S), np.float32)
    for i in range(k):
        for j in range(k):
            h, w = e[i + 1] - e[i], e[j + 1] - e[j]; src = a if (i + j) % 2 else b; y, x = r.integers(0, 2048 - 400, 2); q = np.rot90(src[y:y + 400, x:x + 400], r.integers(4)); d[e[i]:e[i + 1], e[j]:e[j + 1]] = q[:h, :w] * r.uniform(.90, 1.06) * (1, r.uniform(.985, 1.01), r.uniform(.95, 1.01)); n[e[i]:e[i + 1], e[j]:e[j + 1], :2] = r.integers(-1, 2, 2) / 127; ro[e[i]:e[i + 1], e[j]:e[j + 1]] = r.uniform(-.03, .03) + (0 if (i + j) % 2 else -.02)
    g = np.zeros((S, S), bool)
    for q in e[:-1]: g[q:q + 2] = g[:, q:q + 2] = True
    wear = noise(S, 3, r, 5); fine = noise(S, 40, r, 3); d[g] = d[g] * .25 + np.array((58, 52, 44)) * .75; d *= (1 + wear * .10)[..., None]
    Image.fromarray(d.clip(0, 255).astype(np.uint8)).save(out['d']); Image.fromarray(((n * .5 + .5) * 255).round().astype(np.uint8)).save(out['n'])
    z = (.25 + ro + wear * .16 + fine * .05).clip(.12, .6); z[g] = .8; Image.fromarray(np.dstack([np.full((S, S), 255.), z * 255, np.zeros((S, S))]).astype(np.uint8)).save(out['r']); return out
def bronze_maps(S=1024):
    """Old bell metal: brown skin, brighter where hands and weather rubbed it, a breath of green in the hollows."""
    out = {m: f'{art}/bellmetal_{m}.png' for m in 'dr'}
    if all(os.path.exists(p) for p in out.values()): return out
    r = np.random.default_rng(8); a, b, c, st = noise(S, 3, r, 7), noise(S, 5, r, 7), noise(S, 90, r, 3), np.repeat(r.normal(0, 1, (S, 1)), S, 1); t = (.45 + a * .55 + c * .22 + st * .03).clip(0, 1)[..., None]; col = np.array((98, 71, 44)) * (1 - t) + np.array((158, 118, 70)) * t; g = ((b - .34) * 2.0 + c * .2).clip(0, .18)[..., None]; col = col * (1 - g) + np.array((82, 94, 74)) * g
    Image.fromarray(col.clip(0, 255).astype(np.uint8)).save(out['d']); Image.fromarray(np.dstack([np.full((S, S), 255.), (.36 - a * .14 + c * .14 + st * .02 + g[..., 0] * .5).clip(.2, .9) * 255, np.full((S, S), 255.)]).astype(np.uint8)).save(out['r']); return out
def leaf_maps(S=512):
    p = f'{art}/palmleaf_d.png'
    if not os.path.exists(p):
        r = np.random.default_rng(2); v = np.repeat(noise(S, 40, r, 3)[:1], S, 0) if False else np.repeat(r.normal(0, 1, (1, S // 4)), 4, 1).repeat(S, 0); n = noise(S, 3, r, 5); c = np.array((52, 78, 30))[None, None] * (1 + .07 * v + n * .5)[..., None]; c[..., 0] += n.clip(0, 1) * 40; Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(p)
    return {'d': p}
def dial(S=512):
    p = f'{art}/civicdial_d.png'
    from PIL import ImageDraw, ImageFont
    s = S * 2; im = Image.new('RGB', (s, s), '#e6dcc4'); d = ImageDraw.Draw(im); c = s / 2; f = ImageFont.load_default(size=int(s * .085))
    for k, w in ((.93, 6), (.86, 3)): d.ellipse((c - c * k, c - c * k, c + c * k, c + c * k), outline='#1b1712', width=w)
    for i in range(60): a = i * math.tau / 60; q, e = .86, .93; d.line([c + c * q * math.sin(a), c - c * q * math.cos(a), c + c * e * math.sin(a), c - c * e * math.cos(a)], fill='#1b1712', width=10 if i % 5 == 0 else 4)
    for i, t in enumerate('XII I II III IIII V VI VII VIII IX X XI'.split()):
        a = i * 30; g = Image.new('L', (260, 130), 0); q = ImageDraw.Draw(g); q.text((130, 65), t, 255, font=f, anchor='mm', stroke_width=3); g = g.resize((200, 150)).rotate(-a if True else 0, expand=True, resample=Image.BICUBIC); x, y = c + c * .70 * math.sin(math.radians(a)), c - c * .70 * math.cos(math.radians(a)); im.paste('#1b1712', (int(x - g.width / 2), int(y - g.height / 2)), g)
    r = np.random.default_rng(1); a = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32) * (1 + noise(S, 3, r, 5) * .12)[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p); return {'d': p}

# ---------- materials ----------
chq = mat('chequer marble', files=chequer(), size=2.64, res=2048); pale = mat('pale marble', files=slab_marble('dado marble', '#cfc8ba', '#7f7a70', '#e2ddd2', 14), size=1.5, rough=.40); black = mat('hearth marble', files=ornament.marble(art, amount=.35, vein='#9a9588'), size=.9, rough=.3)
wallp = mat('buff plaster', 'painted_plaster_wall', 3.2, (.94, .93, .80), 1, nscale=.4); cream = mat('cream plaster', 'painted_plaster_wall', 2.6, (1.30, 1.22, 1.06), .9, nscale=.4); ceil = mat('ceiling plaster', 'painted_plaster_wall', 2.6, (1.30, 1.23, 1.10), 1, nscale=.5)
oak = mat('dark oak', 'dark_wood', 1.5, (.24, .36, .35), .60, grain='u', nscale=.7); glass = mat('window glass', color=(.97, .985, .97), rough=.02, glass=True)
brass = mat('brass', color=(.78, .50, .20), rough=.28, metal=1.0); bronze = mat('dark bronze', color=(.23, .145, .075), rough=.38, metal=1.0); bellm = mat('bell metal', files=bronze_maps(), size=.8, metal=1.0, color=(.86, .80, .76)); iron = mat('cast iron', color=(.006, .0057, .0054), rough=.62, metal=0)
gilt = mat('gilt', color=(.60, .39, .15), rough=.36, metal=1.0); mount = mat('mount board', 'white_plaster_02', .8, (1.25, 1.2, 1.05), 1, nscale=.15); opal = mat('opal glass', color=(.86, .82, .74), rough=.18, emissive=(1.9, 1.45, .92), thin=.7); silver = mat('radiator paint', 'painted_plaster_wall', 1.0, (.88, .82, .70), .55, nscale=.25)
leaf = mat('palm leaf', files=leaf_maps(), size=.3, rough=.42, thin=.45, res=512); stem = mat('palm stem', color=(.13, .15, .05), rough=.6); soil = mat('soil', 'burned_ground_01', .5, (.6, .5, .42), 1); mat_ = mat('coir', 'hessian_230', .35, (.42, .30, .17), 1); leafm = mat('old paper', 'rough_plaster_03', .6, (1.5, 1.32, 1.0), 1, nscale=.12)

# ---------- helpers that work on a wall ----------
INV = {k: V(v) for k, v in INTO.items()}
def W(side, u, d, z):
    """Point at u along the wall, d metres into the room, z up."""
    return {'L': V((-H + d, u, z)), 'R': V((H - d, u, z)), 'B': V((u, L - d, z)), 'F': V((u, -L + d, z))}[side]
def slabw(side, u0, u1, d0, d1, z0, z1, m, b=.004, along=None, coll='vx', shift=None):
    p, q = W(side, u0, d0, z0), W(side, u1, d1, z1); return box([min(p[k], q[k]) for k in range(3)], [max(p[k], q[k]) for k in range(3)], m, b, along, coll, shift)
def round3(side, u, w, d, profile, m, z=0):
    """A moulding returned round the three free sides of a pilaster or plinth."""
    p = [W(side, u - w / 2, 0, z), W(side, u - w / 2, d, z), W(side, u + w / 2, d, z), W(side, u + w / 2, 0, z)]; t = (p[2] - p[1]).normalized(); return sweep(p, profile, m, side=1 if V((0, 0, 1)).cross(INV[side]).dot(-t) > 0 else -1)
def panel(side, u0, u1, z0, z1, m=None, off=0): moulding(side, u0, u1, z0, z1, [(q[0] * 1.25, q[1] * 1.35) for q in PANEL], m or cream, off=off)
def fluted(side, u, z0, z1, w, d, m, n=5):
    """Shaft of a pilaster with n hollow flutes."""
    pts = [(-w / 2, 0), (-w / 2, d)]; e = .030; g = (w - 2 * e) / n; f = g * .74
    for i in range(n):
        c = -w / 2 + e + g * (i + .5); pts += [(c + f / 2 * math.cos(a), d - f * .42 * math.sin(a)) for a in [math.pi * (1 - k / 5) for k in range(6)]]
    pts += [(w / 2, d), (w / 2, 0)]; v = [W(side, u + a, b, z) for z in (z0, z1) for a, b in pts]; k = len(pts); fs = [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)]; o = obj('flutes', v, fs, m, True, coll='vx'); c = o.data.polygons[0]
    t = W(side, u - 1, 0, 0) - W(side, u, 0, 0)
    if c.normal.dot(t) < 0: o.data.flip_normals()
    o.data.set_sharp_from_angle(angle=math.radians(35)); return boxuv(o, 2)
def pilaster(side, u, w=.36, d=.075, top=3.36):
    slabw(side, u - w / 2 - .035, u + w / 2 + .035, 0, d + .035, 0, .17, black, .004, coll='vx')
    round3(side, u, w, d, [(.032, .17), (.034, .19), (.030, .205), (.016, .215), (.012, .225), (.016, .24), (.024, .25), (.024, .265), (.014, .278), (.006, .285), (.004, .30), (0, .32)], pale)
    slabw(side, u - w / 2, u + w / 2, 0, d, .17, .40, cream, .002, 2); fluted(side, u, .40, top - .30, w, d, cream); slabw(side, u - w / 2, u + w / 2, 0, d, top - .30, top, cream, .002, 2)
    round3(side, u, w, d, [(0, top - .185), (.010, top - .18), (.012, top - .168), (.004, top - .162), (.004, top - .115), (.010, top - .108), (.020, top - .098), (.034, top - .078), (.040, top - .062), (.044, top - .06), (.044, top - .012), (.050, top - .008), (.050, top)], cream)

# ---------- shell ----------
bay = 2.53; ww, z0, z1 = 1.18, .82, 3.06; WH = 1.12; pil = (-1.27, 1.27)
holesL = [window('L', y, ww, z0, z1, oak, glass, cols=2, rows=2, deep=.26) for y in (-bay, 0, bay)]; door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H)
AR, AZ = .80, 2.35; street = (-AR, AR, 0, AZ + AR)
o = slab(0, chq); l = o.data.uv_layers['uv'].data   # laid on the diagonal inside a border
def setuv(o, turn, size, sh=(0, 0)):
    c, s = math.cos(turn), math.sin(turn); l = o.data.uv_layers['uv'].data
    for lo in o.data.loops: p = o.matrix_basis @ o.data.vertices[lo.vertex_index].co; l[lo.index].uv = ((p.x * c - p.y * s) / size + sh[0], (p.x * s + p.y * c) / size + sh[1])
bpy.data.objects.remove(o); bd = .52; bl = .16; tile = .44; X = H - bd - bl; o = slab(0, chq, x=(-X, X), y=(-X, X)); setuv(o, math.pi / 4, 2.64)
for a, b, m in ((H - bd, H, pale), (X, H - bd, black)):
    for s in (-1, 1): slab(0, m, along=0, x=(-b, b), y=tuple(sorted((s * a, s * b)))); slab(0, m, along=1, x=tuple(sorted((s * a, s * b))), y=(-a, a))
slab(T, ceil, up=False)
wall('L', wallp, 0, None, holesL); wall('R', wallp); wall('F', wallp, 0, None, [street]); wall('B', wallp, 0, None, [door]); beyond('B', (.55, .47, .36), .22)
# marble dado in slabs, with its cap and a black skirting
def dado(side, a, b, z=WH):
    n = max(1, round((b - a) / .82)); w = (b - a) / n
    for i in range(n): slabw(side, a + i * w, a + (i + 1) * w, 0, .028, .17, z, pale, .0025, 2, 'lm')
    slabw(side, a, b, 0, .042, 0, .17, black, .006, None, 'lm')
cap = [(.02, -.05), (.036, -.05), (.040, -.036), (.052, -.026), (.058, -.012), (.058, .004), (.046, .014), (.0, .018)]
def cap_run(side, a, b): p = [W(side, a, 0, WH), W(side, b, 0, WH)]; sweep(p, cap, pale, side=1 if V((0, 0, 1)).cross((p[1] - p[0]).normalized()).dot(INV[side]) > 0 else -1)
e = ww / 2 + .13; xs = [-H] + [q for y in (-bay, 0, bay) for q in (y - e, y + e)] + [H]
for a, b in zip(xs[::2], xs[1::2]): dado('L', a, b); cap_run('L', a, b)
for y in (-bay, 0, bay): dado('L', y - e, y + e, z0 - .14)
DR = 2.53   # a pair of closed office doors in the right-hand wall
dw = .86
for a, b in ((-L, -DR - dw - .13), (-DR + dw + .13, L)): dado('R', a, b); cap_run('R', a, b)
for a, b in ((-H, -.735), (.735, H)): dado('B', a, b); cap_run('B', a, b)
for a, b in ((-H, -AR - .13), (AR + .13, H)): dado('F', a, b); cap_run('F', a, b)
# pilasters, entablature with dentils
for s in 'LR':
    for y in pil: pilaster(s, y)
for s in 'BF':
    for x in (-1.27, 1.27): pilaster(s, x)
for s in 'LRBF':
    for y in (-3.76, 3.76): pilaster(s, y, .30)
for x in (-1, 1):   # the slot between the two corner pilasters
    for y in (-1, 1): box((min(x * 3.90, x * H), min(y * 3.90, y * L), .17), (max(x * 3.90, x * H), max(y * 3.90, y * L), 3.36), cream, 0, 2)
E0 = 3.36; ent = [(0, 0), (.088, 0), (.088, .05), (.096, .054), (.096, .115), (.104, .12), (.112, .135), (.090, .142), (.086, .15), (.086, .335), (.096, .345), (.104, .36), (.104, .43), (.135, .44), (.150, .455), (.168, .462), (.190, .465), (.190, .52), (.200, .53), (.222, .56), (.238, .585), (.240, .60), (0, .60)]
trim(ent, cream, E0, doors=False)
def dentils(z0, z1, d0, d1, pitch=.105, w=.062):
    v, f = [], []
    for s, h in (('L', L), ('R', L), ('F', H), ('B', H)):
        n = round((2 * h - 2 * d1) / pitch)
        for i in range(n):
            u = -h + d1 + (i + .5) * (2 * h - 2 * d1) / n; k = len(v); q = [W(s, u + a * w / 2, d, z) for z in (z0, z1) for a, d in ((-1, d0), (1, d0), (1, d1), (-1, d1))]; v += q; c = sum(q, V()) / 8
            for g in ((0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                if g == (0, 1, 5, 4): continue
                p = [q[x] for x in g]; nn = (p[1] - p[0]).cross(p[2] - p[0]); g = g if nn.dot(sum(p, V()) / 4 - c) > 0 else g[::-1]; f.append([k + x for x in g])
    boxuv(obj('dentils', v, f, cream, coll='vx'))
dentils(E0 + .365, E0 + .432, .10, .128)
# coffers: two beams each way over the pilasters
Z = 3.96; bw = .30; cuts = [(-H + .20, -1.27 - bw / 2), (-1.27 + bw / 2, 1.27 - bw / 2), (1.27 + bw / 2, H - .20)]
for c in (-1.27, 1.27): box((-H, c - bw / 2, Z), (H, c + bw / 2, T), ceil, 0, 0, 'lm', (0, 0))
for c in (-1.27, 1.27):
    for a, b in ((-L, -1.27 - bw / 2), (-1.27 + bw / 2, 1.27 - bw / 2), (1.27 + bw / 2, L)): box((c - bw / 2, a, Z), (c + bw / 2, b, T), ceil, 0, 1, 'lm', (0, 0))
cof = [(0, -.24), (.014, -.24), (.016, -.225), (.008, -.215), (.008, -.15), (.018, -.145), (.030, -.125), (.052, -.105), (.060, -.085), (.060, -.05), (.075, -.045), (.095, -.022), (.115, -.012), (.120, 0)]
for a, b in cuts:
    for c, d in cuts:
        sweep([(a, c, T), (b, c, T), (b, d, T), (a, d, T)], cof, cream, closed=True); k = .26; sweep([(a + k, c + k, T), (b - k, c + k, T), (b - k, d - k, T), (a + k, d - k, T)], [(0, 0), (.004, -.012), (.014, -.018), (.024, -.010), (.034, -.014), (.040, 0)], cream, closed=True)
for x in (-1.27, 1.27):   # sunk panels on the undersides of the beams
    for c, d in cuts: sweep([(x - .09, c + .1, Z), (x + .09, c + .1, Z), (x + .09, d - .1, Z), (x - .09, d - .1, Z)], [(0, 0), (.004, -.007), (.012, -.009), (.02, 0)], cream, closed=True); sweep([(c + .1, x - .09, Z), (d - .1, x - .09, Z), (d - .1, x + .09, Z), (c + .1, x + .09, Z)], [(0, 0), (.004, -.007), (.012, -.009), (.02, 0)], cream, closed=True)
# plaster panels above the dado
P0, P1 = WH + .16, 3.20
for y in (0, bay): panel('R', y - 1.27 + .32 if y == 0 else y - .95, y + .95, P0, P1)
for s in (-1, 1): panel('B', *sorted((s * 1.58, s * 3.48)), P0, P1); panel('F', *sorted((s * 1.58, s * 3.48)), P0, P1)

# ---------- the way on: oak casing with a bracketed cornice, and the clock ----------
doorway('B', oak, floor=black); slabw('B', -.74, .74, 0, .035, 2.43, 2.62, oak, .003, 0)
round3('B', 0, 1.48, .035, [(0, 2.60), (.010, 2.605), (.014, 2.62), (.03, 2.635), (.055, 2.65), (.075, 2.655), (.075, 2.69), (.085, 2.70), (.098, 2.725), (.098, 2.735), (0, 2.75)], oak); slabw('B', -.83, .83, 0, .125, 2.733, 2.752, oak, .003, 0)
for s in (-1, 1):
    x = s * .66; pf = [(0, 0), (.03, .0), (.045, .02), (.038, .05), (.042, .10), (.075, .155), (.085, .17), (.085, .19), (0, .19)]; v = [W('B', x + a * .035, .035 + p[0], 2.42 + p[1]) for a in (-1, 1) for p in pf]; k = len(pf); f = [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)] + [list(range(k)), list(range(k, 2 * k))[::-1]]; o = obj('bracket', v, f, oak, coll='vx'); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); boxuv(o)
face = mat('civic dial', files=dial(), size=1, rough=.45, res=512); cz = 3.04
def standing(o, at, n=(0, -1, 0)):
    """Turns a lathed piece so that its axis points along n."""
    M = Matrix.Translation(at) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for x in (o if isinstance(o, list) else [o]): x.matrix_basis = M @ x.matrix_basis
    return o
standing(lathe([(0, 0), (.235, 0), (.240, .01), (.240, .045), (.228, .062), (.212, .066), (.204, .058), (.200, .045)], bronze, seg=56), W('B', 0, 0, cz)); r_ = .203; n = 48
obj('dial', [W('B', 0, .046, cz)] + [W('B', r_ * math.sin(i / n * math.tau), .046, cz + r_ * math.cos(i / n * math.tau)) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], face, uvs=[q for i in range(n) for q in ((.5, .5), (.5 + .5 * math.sin(i / n * math.tau), .5 + .5 * math.cos(i / n * math.tau)), (.5 + .5 * math.sin((i + 1) / n * math.tau), .5 + .5 * math.cos((i + 1) / n * math.tau)))], coll='vx')
def hand(a, l, w, d): s, c = math.sin(a), math.cos(a); return obj('hand', [W('B', s * q + c * p, d, cz + c * q - s * p) for p, q in ((-w, -.03), (w, -.03), (w * .5, l), (-w * .5, l))], [(0, 1, 2, 3)], iron, coll='vx')
hand(math.radians(8.7 * 30), .105, .007, .050); hand(math.radians(42 * 6), .160, .005, .053)

# ---------- street doors with a fanlight, office doors ----------
def leafdoor(side, u0, u1, d, z1, glazed, hinge):
    """One door leaf, its face d metres in from the wall: stiles, rails, raised panels, brass."""
    t = .05; st = .115; A = lambda a, b, c, e, k=0, m=oak, bv=.003, al=None: slabw(side, a, b, d - t, d + k, c, e, m, bv, al)
    A(u0, u0 + st, .012, z1, al=2); A(u1 - st, u1, .012, z1, al=2); ax = 1 if side in 'LR' else 0; mids = (.24, .86, .98, z1 - .12) if glazed else (.24, .84, .98, 1.62, 1.74, z1 - .12)
    A(u0 + st, u1 - st, .012, mids[0], al=ax); A(u0 + st, u1 - st, mids[-1], z1, al=ax)
    for i in range(1, len(mids) - 1, 2): A(u0 + st, u1 - st, mids[i], mids[i + 1], al=ax)
    for i in range(0, len(mids), 2):
        a, b = mids[i], mids[i + 1]; q = rect(side, u0 + st, u1 - st, a, b, d); up = INV[side]; dd = (V(q[1]) - V(q[0])).normalized(); c = (V(q[0]) + V(q[2])) / 2 - V(q[0]); sweep(q, [(0, 0), (.004, .003), (.014, -.004), (.02, -.018)], oak, up=up, closed=True, side=1 if up.cross(dd).dot(c) > 0 else -1)
        if glazed and i == 2: g = obj('pane', [W(side, x, d - .025, z) for x, z in ((u0 + st, a), (u1 - st, a), (u1 - st, b), (u0 + st, b))], [(0, 1, 2, 3)], glass, coll='glass'); boxuv(g); g.data.flip_normals() if g.data.polygons[0].normal.dot(INV[side]) < 0 else None
        else: slabw(side, u0 + st - .005, u1 - st + .005, d - t, d - .018, a - .005, b + .005, oak, 0, 2); slabw(side, u0 + st + .05, u1 - st - .05, d - .02, d - .006, a + .05, b - .05, oak, .009, 2)
    k = u1 - .058 if hinge < 0 else u0 + .058; slabw(side, k - .032, k + .032, d, d + .004, .98, 1.26, brass, .0015); slabw(side, u0 + .02, u1 - .02, d, d + .003, .03, .22, brass, .001)
    return k
fd = -.10
for a, b, h in ((-AR + .01, -.004, -1), (.004, AR - .01, 1)):
    k = leafdoor('F', a, b, fd, 2.25, True, h); tube([W('F', k, fd, 1.02), W('F', k, fd + .045, 1.04), W('F', k, fd + .05, 1.12), W('F', k, fd + .045, 1.20), W('F', k, fd, 1.22)], .009, brass)
slabw('F', -AR, AR, fd - .08, fd + .03, 2.25, AZ, oak, .006, 0); D1 = -.26
for s in (-1, 1): slabw('F', *sorted((s * AR, s * (AR + .02))), D1, 0, 0, AZ, oak, 0, 2)
slabw('F', -AR, AR, D1, 0, -.02, .002, black, 0, 0); arc = lambda r, k=32: [(r * math.cos(math.pi * i / k), AZ + r * math.sin(math.pi * i / k)) for i in range(k + 1)]
q = arc(AR); v = [W('F', a, d, b) for d in (0, D1) for a, b in q]; n = len(q); o = obj('soffit', v, [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], oak, True, coll='vx'); o.data.flip_normals() if o.data.polygons[n // 2].normal.z > 0 else None; boxuv(o)
v = [W('F', a, 0, b) for a, b in q] + [W('F', a, 0, AZ + AR) for a, b in q]; o = obj('spandrel', v, [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], wallp); o.data.flip_normals() if o.data.polygons[3].normal.y < 0 else None; boxuv(o, 2, (0, 0))
pth = [W('F', AR + .005, 0, 0)] + [W('F', a * 1.006, 0, b + .003) for a, b in q] + [W('F', -AR - .005, 0, 0)]; sweep(pth, [(a, b) for b, a in CASE], oak, up=(0, 1, 0), side=1 if V((0, 1, 0)).cross(V((0, 0, 1))).x > 0 else -1)
for r, w in ((AR - .02, .045), (.24, .03)): c = [W('F', a, fd - .02, b) for a, b in arc(r - w / 2)]; sweep(c, [(-w / 2, -.02), (-w / 2, .02), (w / 2, .02), (w / 2, -.02), (-w / 2, -.02)], oak, up=(0, 1, 0))
for i in range(1, 6): a = math.pi * i / 6; c, s = math.cos(a), math.sin(a); p, r_ = W('F', .23 * c, fd - .02, AZ + .23 * s), W('F', (AR - .03) * c, fd - .02, AZ + (AR - .03) * s); sweep([p, r_], [(-.011, -.014), (-.008, .016), (.008, .016), (.011, -.014), (-.011, -.014)], oak, up=(0, 1, 0))
g = obj('pane', [W('F', 0, fd - .02, AZ)] + [W('F', a, fd - .02, b) for a, b in arc(AR - .03)], [(0, i + 1, i + 2) for i in range(32)], glass, coll='glass'); g.data.flip_normals() if g.data.polygons[0].normal.y < 0 else None; boxuv(g)
for z, h in ((1.60, 1.3), (2.75, .75)):
    a = bpy.data.lights.new('portal', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = 1.6, h; a.cycles.is_portal = True; q = bpy.data.objects.new('portal', a); q.location = W('F', 0, D1 - .02, z); q.rotation_euler = V((0, -1, 0)).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(q); room['windows'].append({'p': three(W('F', 0, 0, z)), 'n': three((0, 1, 0)), 'w': 1.5, 'h': h, 'cols': 2, 'rows': 1})
for a, b, h in ((-DR - dw, -DR - .003, -1), (-DR + .003, -DR + dw, 1)):
    k = leafdoor('R', a, b, .022, 2.3, False, h); standing(lathe([(0, 0), (.024, 0), (.024, .004), (.010, .010), (.010, .032), (.022, .040), (.029, .054), (.026, .068), (.012, .076), (0, .077)], brass, seg=24), W('R', k, .026, 1.06), INTO['R'])
moulding('R', -DR - dw - .006, -DR + dw + .006, -.3, 2.306, [(a, b * 1.3) for b, a in CASE], oak, outside=True); slabw('R', -DR - dw - .12, -DR + dw + .12, 0, .04, 2.42, 2.58, oak, .003, 1); round3('R', -DR, 2 * dw + .24, .04, [(0, 2.57), (.012, 2.58), (.03, 2.60), (.05, 2.605), (.05, 2.63), (.065, 2.65), (.065, 2.66), (0, 2.67)], oak)

# ---------- light fittings ----------
def chain(a, b, m, k=.030, r=.0032):
    """Oval links between two points, every other one turned."""
    a, b = V(a), V(b); d = b - a; n = max(1, round(d.length / (k * 1.45))); q = d.to_track_quat('Z', 'Y').to_matrix()
    for i in range(n):
        c = a + d * ((i + .5) / n); s = d.length / n / (k * 1.45); w = V((1, 0, 0)) if i % 2 else V((0, 1, 0)); tube([c + q @ (w * (k * .36 * math.cos(t)) + V((0, 0, k * s * math.sin(t)))) for t in [j * math.tau / 6 for j in range(6)]], r, m, 5, closed=True, k=2)
bz = 2.78; lathe([(0, 0), (.10, 0), (.105, -.012), (.09, -.024), (.07, -.030), (.055, -.05), (.03, -.075), (.016, -.085), (0, -.09)], bronze, (0, 0, T), 40); lathe([(.60, 0), (.56, -.01), (.52, -.03), (.40, -.02), (.36, -.034), (.20, -.03), (.12, -.04), (0, -.03)], cream, (0, 0, T), 56)
chain((0, 0, T - .09), (0, 0, bz + .42), bronze, .036, .004); lathe([(0, .46), (.012, .455), (.018, .44), (.034, .425), (.040, .41), (.030, .39), (.014, .375), (.012, .35), (0, .34)], bronze, (0, 0, bz), 28)
for i in range(3): a = i * math.tau / 3 + .4; chain((.028 * math.cos(a), .028 * math.sin(a), bz + .40), (.315 * math.cos(a), .315 * math.sin(a), bz + .055), bronze, .026, .003); lathe([(0, .055), (.010, .05), (.014, .035), (.010, .02), (.016, .0), (0, -.002)], bronze, (.318 * math.cos(a), .318 * math.sin(a), bz + .005), 14)
lathe([(.296, -.022), (.312, -.026), (.322, -.014), (.326, 0), (.322, .014), (.312, .024), (.298, .02), (.296, -.022)], bronze, (0, 0, bz), 72)
lathe([(.296, .0), (.292, -.03), (.274, -.075), (.240, -.118), (.190, -.152), (.13, -.175), (.06, -.188), (0, -.190)], opal, (0, 0, bz), 56); lathe([(0, 0), (.028, 0), (.034, -.008), (.028, -.018), (.014, -.026), (.018, -.040), (.012, -.056), (0, -.066)], bronze, (0, 0, bz - .186), 24)
lamp((0, 0, bz + .06), 46, (1, .74, .44), .07); lamp((0, 0, bz - .30), 16, (1, .74, .44), .12)
def sconce(side, u, z):
    c = W(side, u, .075, z); n = INV[side]; standing(lathe([(0, 0), (.055, 0), (.058, .006), (.046, .014), (.030, .02), (.018, .03), (0, .034)], bronze, seg=32), c, n); t = V((0, 0, 1)); tube([c + n * .02, c + n * .07 - t * .035, c + n * .12 - t * .02, c + n * .13 + t * .035], .0085, bronze, 10); b = c + n * .13
    lathe([(0, .03), (.012, .03), (.030, .045), (.040, .06), (.042, .075), (.034, .08), (0, .08)], bronze, b, 28); lathe([(.034, .075), (.050, .095), (.072, .13), (.080, .165), (.074, .20), (.062, .225), (.066, .24)], opal, b, 32); lamp(b + V((0, 0, .17)), 9, (1, .72, .42), .04)
for s in (-1, 1): sconce('B', s * 1.27, 2.02)

# ---------- the portrait, with its picture light ----------
WIDE = [(0, 0), (0, .014), (.008, .020), (.014, .018), (.022, .022), (.034, .020), (.050, .034), (.066, .052), (.080, .060), (.094, .058), (.104, .046), (.112, .028), (.116, .012), (.116, 0)]
def picture_light(side, u, z, w, watts):
    """A brass trough on two arms over a frame whose top edge is at z."""
    for s in (-1, 1): tube([W(side, u + s * w * .27, .03, z), W(side, u + s * w * .27, .10, z + .07), W(side, u + s * w * .27, .20, z + .05)], .006, brass, 8)
    tube([W(side, u - w / 2, .215, z + .035), W(side, u + w / 2, .215, z + .035)], .026, brass, 14); a = panel_light(W(side, u, .215, z + .004), w - .04, .03, watts, (1, .78, .50))
    if side in 'LR': a.rotation_euler = (0, 0, math.pi / 2)
def plate(side, u, z, d, w=.17, h=.034): slabw(side, u - w / 2, u + w / 2, d - .004, d + .0025, z - h / 2, z + h / 2, brass, .001)
px, pz = 2.53, 1.98; framed('portrait', 'grayLate', 'B', px, pz, gilt, gilt, w=1.42, border=.012, profile=WIDE); ph = 1.42 / aspect('grayLate') / 2; tz = pz + ph + .12
picture_light('B', px, tz, .60, 5)
# ---------- the photographs: a class, two pupils writing their names, and the young Gray across the corner from the painting ----------
card = mat('photograph mount', color=(.70, .655, .55), rough=.95); aged = mat('old gilt', color=(.40, .27, .12), rough=.46, metal=1.0)
OGEE = [(0, 0), (0, .017), (.006, .023), (.016, .022), (.022, .030), (.040, .046), (.056, .052), (.070, .046), (.078, .034), (.080, .014), (.080, 0)]
FLAT = [(0, 0), (0, .018), (.004, .022), (.010, .023), (.013, .030), (.052, .034), (.058, .031), (.062, .024), (.062, 0)]
SLIP = [(0, .017), (.003, .0235), (.009, .025), (.013, .0235)]   # a thin gilt line inside an oak frame
def hung(id_, key, side, u, z, m, b, profile, slip=True, **size):
    old = set(bpy.data.objects)
    if not framed(id_, key, side, u, z, m, card, border=b, profile=profile, **size): return None
    q = aspect(key); h = size.get('h') or size['w'] / q; w = h * q; e = profile[-1][0]
    if slip: moulding(side, u - w / 2 - b, u + w / 2 + b, z - h / 2 - b, z + h / 2 + b, [(x - .001, d) for x, d in SLIP], aged, outside=True)
    for o in set(bpy.data.objects) - old:   # looked at from close by: the pool of light under the lamp needs more points
        if o.name.startswith('mount'): o['bake'] = 'vx'; o['fine'] = .05
        elif o.get('bake') == 'vx': o['fine'] = .11
    return z + h / 2 + b + e, z - h / 2 - b - e / 2
top = hung('lesson', 'lesson', 'B', -2.53, 2.12, oak, .085, OGEE, w=1.34)
if top: picture_light('B', -2.53, top[0] + .004, .60, 5)
top = hung('names', 'names', 'R', 0, 2.10, oak, .075, FLAT, w=.94)
if top: plate('R', 0, top[1], .034); picture_light('R', 0, top[0] + .004, .48, 4)
top = hung('young', 'gray1903', 'R', bay, 2.12, aged, .075, OGEE, slip=False, h=.92)
if top: picture_light('R', bay, top[0] + .004, .44, 4)
def bx(c, lo, hi, m, b=.004, **k): return box([c[i] + lo[i] for i in range(3)], [c[i] + hi[i] for i in range(3)], m, b, **k)

# ---------- the bell ----------
bx_, by_ = 2.02, .02; PH = .58; c = (bx_, by_, 0); hw = .40
for lo, hi, m in (((-hw - .03, -hw + .05, 0), (hw + .03, hw - .05, .10), oak), ((-hw, -hw + .08, .10), (hw, hw - .08, PH - .04), oak), ((-hw - .035, -hw + .045, PH - .04), (hw + .035, hw - .045, PH), black)): bx(c, lo, hi, m, .008 if m is oak else .006)
for s in (-1, 1):
    y_ = by_ + s * (hw - .08); q = [(bx_ - hw + .07, y_, .16), (bx_ + hw - .07, y_, .16), (bx_ + hw - .07, y_, PH - .10), (bx_ - hw + .07, y_, PH - .10)]; up = V((0, s, 0)); sweep(q, [(a * 1.2, b * 1.3) for a, b in PANEL], oak, up=up, closed=True, side=1 if up.cross(V((1, 0, 0))).z > 0 else -1)
    x_ = bx_ + s * hw; q = [(x_, by_ - hw + .15, .16), (x_, by_ + hw - .15, .16), (x_, by_ + hw - .15, PH - .10), (x_, by_ - hw + .15, PH - .10)]; up = V((s, 0, 0)); sweep(q, [(a * 1.2, b * 1.3) for a, b in PANEL], oak, up=up, closed=True, side=1 if up.cross(V((0, 1, 0))).z > 0 else -1)
pv = PH + .70
for s in (-1, 1):   # cast iron side frames
    x_ = bx_ + s * .345; bx((x_, by_, PH), (-.034, -.25, 0), (.034, .25, .022), iron, .006)
    for k in (-1, 1): sweep([(x_, by_ + k * .225, PH + .02), (x_, by_ + k * .185, PH + .15), (x_, by_ + k * .12, PH + .36), (x_, by_ + k * .055, PH + .56), (x_, by_ + k * .030, pv - .02)], [(-.018, -.013), (-.018, .013), (.018, .013), (.018, -.013), (-.018, -.013)], iron, up=(1, 0, 0)); [standing(lathe([(0, 0), (.013, 0), (.013, .008), (0, .010)], iron, seg=6), (x_, by_ + k * .235, PH + .022), (0, 0, 1))]
    bx((x_, by_, PH + .25), (-.010, -.155, -.013), (.010, .155, .013), iron, .004); standing(lathe([(0, -.022), (.040, -.022), (.044, -.016), (.044, .016), (.040, .022), (0, .022)], iron, seg=28), (x_, by_, pv), (1, 0, 0))
def moving(o, name, p):
    for x in (o if isinstance(o, list) else [o]): x['move'] = name; x['pivot'] = p; x['fine'] = .05
P = (bx_, by_, pv); mz = pv - .555; prof = [(0, .425), (.085, .420), (.118, .395), (.130, .35), (.137, .28), (.148, .20), (.168, .13), (.196, .075), (.222, .03), (.236, .004), (.246, 0), (.256, .006), (.258, .018), (.250, .040), (.238, .056), (.236, .062), (.232, .062), (.229, .069), (.223, .072), (.200, .112), (.181, .160), (.168, .215), (.160, .275), (.1575, .300), (.1605, .304), (.1605, .311), (.1555, .315), (.1545, .322), (.1575, .326), (.1575, .332), (.1525, .336), (.150, .365), (.143, .395), (.126, .420), (.098, .436), (.060, .444), (0, .446)]
moving(lathe(prof, bellm, (bx_, by_, mz), 72), 'bell', P)
yk = [lathe([(0, 0), (.062, 0), (.066, .010), (.060, .022), (.040, .030), (.036, .055), (0, .06)], iron, (bx_, by_, mz + .440), 32), standing(lathe([(0, -.375), (.016, -.375), (.018, -.37), (.018, .37), (.016, .375), (0, .375)], iron, seg=18), P, (1, 0, 0))]
yk.append(sweep([(bx_ - .30, by_, pv - .004), (bx_ - .22, by_, pv + .012), (bx_ - .12, by_, pv + .010), (bx_ - .06, by_, pv - .03), (bx_ + .06, by_, pv - .03), (bx_ + .12, by_, pv + .010), (bx_ + .22, by_, pv + .012), (bx_ + .30, by_, pv - .004)], [(-.026, -.030), (.026, -.030), (.032, 0), (.026, .030), (-.026, .030), (-.032, 0), (-.026, -.030)], iron)); yk.append(box((bx_ - .05, by_ - .045, mz + .488), (bx_ + .05, by_ + .045, pv + .01), iron, .012))
yk.append(tube([(bx_ + .375, by_, pv), (bx_ + .40, by_ - .03, pv + .01), (bx_ + .405, by_ - .20, pv + .035), (bx_ + .405, by_ - .30, pv + .03)], .011, iron, 10)); moving(yk, 'bell', P)
ck = [lathe([(0, 0), (.012, .002), (.034, .020), (.042, .046), (.034, .072), (.016, .092), (.010, .11), (.009, .36), (.012, .40), (0, .41)], iron, (bx_, by_, mz + .005), 28)]; moving(ck, 'clapper', P); room['move'] = {'bell': {'axis': [1, 0, 0]}, 'clapper': {'axis': [1, 0, 0], 'amp': .38}}
rope = mat('rope', 'hessian_230', .12, (.95, .80, .55), 1); q = V((bx_ + .405, by_ - .295, pv + .03)); tube([q + V((.012, 0, 0)), q + V((0, 0, .014)), q + V((-.012, 0, 0)), q + V((0, 0, -.014))], .006, rope, 8, closed=True); tube([q - V((0, 0, .012)), q + V((.002, -.002, -.22)), q + V((.004, -.012, -.44)), (bx_ + .412, by_ - .315, PH + .10)], .0065, rope, 8)
lathe([(0, -.115), (.010, -.112), (.016, -.10), (.013, -.085), (.011, -.05), (.015, -.02), (.017, 0), (.012, .012), (.008, .018), (0, .018)], oak, (bx_ + .412, by_ - .315, PH + .10), 20)
solid(bx_ - .50, by_ - .45, bx_ + .50, by_ + .45); anchor('bell', (bx_, by_, 1.05), (-.6, -.8, 0), .6, .7, view=(bx_ - 1.02, by_ - 1.62, 1.55), to=(bx_ - .02, by_, 1.02), hit=(1.0, 1.35, .9))

# ---------- bench, radiators, palm, umbrella stand ----------
def bench(w=1.75):
    o = []; a = w / 2
    for i in range(4): o.append(box((-a + .05, -.02 + i * .108, .425 - i * .006), (a - .05, .08 + i * .108, .45 - i * .006), oak, .008, 0))
    for i in range(3): z = .55 + i * .15; o.append(box((-a + .05, .0, 0), (a - .05, .022, .125), oak, .006, 0)); o[-1].matrix_basis = Matrix.Translation((0, .425 + i * .035, z)) @ Matrix.Rotation(-.22, 4, 'X')
    o.append(box((-a + .04, .50, .985), (a - .04, .565, 1.03), oak, .012, 0)); o.append(box((-a + .06, .02, .33), (a - .06, .045, .425), oak, .004, 0))
    for s in (-1, 1):
        x = s * a; q = lambda p, t, h: o.append(sweep([(x, y, z) for y, z in p], [(-t / 2, -h / 2), (-t / 2, h / 2), (t / 2, h / 2), (t / 2, -h / 2), (-t / 2, -h / 2)], oak, up=(1, 0, 0)))
        q([(.02, 0), (.02, .30), (.02, .64)], .055, .055); q([(.44, 0), (.43, .30), (.45, .55), (.53, 1.0)], .06, .055); q([(-.05, .60), (-.055, .635), (-.03, .665), (.05, .672), (.25, .66), (.47, .665)], .035, .065); o.append(box((x - .022, .04, .10), (x + .022, .43, .16), oak, .004, 1)); o.append(box((x - .02, .04, .36), (x + .02, .43, .42), oak, .004, 1))
    return o
b = bench(); move(b, (H - .66, bay - .02, 0), -math.pi / 2); solid(H - .75, bay - .95, H, bay + .95)
def paper(at, turn):
    o = []
    for k, (dx, dy, a) in enumerate(((0, 0, 0), (.006, .004, .03))): p = box((-.15, -.20, .002 + k * .006), (.15, .20, .007 + k * .006), leafm, .002, 1); move(p, (dx, dy, 0), a); o.append(p)
    return move(o, at, turn)
paper((H - .47, bay + .42, .452), 1.9)
def radiator(side, u, n=13, h=.60, d0=.075):
    p = .062
    for i in range(n):
        x = u + (i - (n - 1) / 2) * p
        for d in (d0 + .035, d0 + .105): tube([W(side, x, d, .13), W(side, x, d, .30), W(side, x, d, h - .04)], .0225, silver, 7, k=1)
        for z, r in ((.13, .034), (h - .035, .034)): tube([W(side, x, d0 + .015, z), W(side, x, d0 + .03, z + .004), W(side, x, d0 + .110, z + .004), W(side, x, d0 + .125, z)], .029, silver, 7, k=1)
        if i in (0, n - 1):
            for d in (d0 + .03, d0 + .11): tube([W(side, x, d, .11), W(side, x, d, 0)], .015, silver, 8)
    e = (n - 1) / 2 * p; tube([W(side, u - e, d0 + .07, .13), W(side, u + e, d0 + .07, .13)], .014, silver, 8); tube([W(side, u - e, d0 + .07, h - .035), W(side, u + e, d0 + .07, h - .035)], .014, silver, 8)
    k = u + e; tube([W(side, k, d0 + .07, .13), W(side, k + .08, d0 + .07, .13), W(side, k + .10, d0 + .07, .10), W(side, k + .10, d0 + .07, 0)], .013, brass, 8); standing(lathe([(0, 0), (.02, 0), (.022, .01), (.010, .02), (.010, .05), (.026, .055), (.028, .066), (0, .07)], brass, seg=16), W(side, k + .10, d0 + .07, .13), (0, 0, 1))
    solid(*W(side, u - e - .1, 0, 0)[:2], *W(side, u + e + .15, d0 + .16, 0)[:2])
for y in (-bay, 0, bay): radiator('L', y)
def palm(x, y, z0, k=1.0, n=13):
    v, f, uv = [], [], []
    for i in range(n):
        az = i * 2.399 + R.uniform(-.2, .2); q = (i + .5) / n; lean = .10 + .62 * q; ln = k * R.uniform(1.55, 1.95) * (1 - .18 * q); out = V((math.cos(az), math.sin(az), 0)); dr = .30 + .55 * q; out = V((out.x * (.46 if out.x < 0 else .74), out.y * .86, 0))   # it stands against a wall
        P = lambda t: V((x, y, z0)) + out * (.05 + ln * (math.sin(lean) * t + .30 * dr * t ** 2.4)) + V((0, 0, ln * (math.cos(lean) * t - dr * .62 * t ** 3)))
        pts = [P(t / 9) for t in range(10)]; tube(pts, .0085 * k, stem, 6); m = 25
        for j in range(m):
            t = .36 + .64 * (j + .5) / m; p = P(t); tg = (P(min(1, t + .02)) - P(t - .02)).normalized(); sd = tg.cross(V((0, 0, 1))).normalized(); nm = sd.cross(tg).normalized(); s0 = (t - .36) / .64; l = k * .52 * math.sin(math.pi * (.16 + .74 * s0)) ** .8 * R.uniform(.9, 1.08); w = .021 * k
            for s in (-1, 1):
                d = (sd * s * (1 - .55 * s0) + tg * (.42 + .6 * s0) + nm * .30).normalized(); wd = d.cross(nm).normalized(); b = len(v); dp = R.uniform(.28, .52)
                for h in range(5): c = h / 4; e = p + d * l * c - V((0, 0, 1)) * l * dp * c ** 2; hw_ = w * (.30 + 1.9 * c * (1 - c) + .35 * (1 - c)) * (1 if h < 4 else .06); v += [e - wd * hw_, e + wd * hw_]; uv += [(.1 + (j % 5) * .13, c * 1.5), (.22 + (j % 5) * .13, c * 1.5)]
                f += [(b + 2 * h, b + 2 * h + 1, b + 2 * h + 3, b + 2 * h + 2) for h in range(4)]
    o = obj('palm', v, f, leaf, True, [uv[i] for q in f for i in q], 'vx')
    return o
pot = mat('green glaze', color=(.035, .085, .055), rough=.13); px_, py_ = -3.24, 1.27
lathe([(0, 0), (.16, 0), (.165, .012), (.15, .03), (.155, .05), (.195, .12), (.222, .22), (.222, .30), (.205, .37), (.20, .385), (.222, .40), (.228, .415), (.220, .43), (.200, .43), (.195, .38), (0, .38)], pot, (px_, py_, 0), 56); lathe([(.20, .385), (.12, .40), (0, .405)], soil, (px_, py_, 0), 24); palm(px_, py_, .39, .95); solid(px_ - .3, py_ - .3, px_ + .3, py_ + .3)
ux, uy = 2.35, -3.62; lathe([(0, .01), (.125, .01), (.125, 0), (.135, 0), (.138, .012), (.125, .03), (.118, .05), (.118, .53), (.126, .55), (.130, .565), (.126, .58), (.118, .585), (.112, .56), (.112, .04), (0, .04)], brass, (ux, uy, 0), 48); solid(ux - .16, uy - .3, ux + .16, uy + .16); silk = mat('umbrella silk', 'poly_wool_herringbone', .3, (.06, .06, .07), .7, nscale=.3)
for dx, dy, tx, ty, h, m in ((-.03, .02, -.085, .06, .92, iron), (.05, -.02, .09, .03, .88, oak)):
    a, b = V((ux + dx * .8, uy + dy, .05)), V((ux + tx * 1.05, uy + ty, h)); d = (b - a).normalized(); lathe([(0, 0), (.006, .0), (.010, .08), (.020, .20), (.030, .45), (.031, .62), (.024, .70), (.010, .74), (0, .745)], silk, (0, 0, 0), 14).matrix_basis = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); side = V((1, .4, 0)).normalized(); tube([a + d * .7, b, b + d * .045 + side * .022, b + d * .035 + side * .062, b - d * .015 + side * .072], .009, m, 8)
box((-.95, -3.86, 0), (.95, -2.92, .014), mat_, .004, 0, 'lm')

for o in bpy.data.objects:   # long mouldings need fewer points of light than things on the floor
    if o.type == 'MESH' and o.get('bake') == 'vx' and not o.get('fine') and o.data.materials: o['fine'] = {'cream plaster': .34, 'dark oak': .30, 'radiator paint': .26, 'pale marble': .24, 'palm stem': .30, 'dark bronze': .30}.get(o.data.materials[0].name, .14)
room['stand'] = {'p': [-.15, 2.7], 'yaw': 0}
V0 = {'enter': ((-.25, -3.55, 1.62), (.12, 1, 1.72), 78), 'bell': ((bx_ - 1.02, by_ - 1.62, 1.55), (bx_, by_, 1.02), 50), 'portrait': ((1.0, .9, 1.62), (2.2, 4, 1.75), 62), 'back': ((1.2, 3.2, 1.62), (-.3, -4, 1.7), 75), 'right': ((-1.6, .9, 1.6), (4, 1.35, 1.75), 72), 'lesson': ((-2.53, 2.35, 2.05), (-2.53, 4, 2.05), 72), 'names': ((2.70, 0, 2.05), (4, 0, 2.05), 72), 'corner': ((.9, .75, 1.65), (3.55, 3.5, 1.85), 74)}
finish(V0)
