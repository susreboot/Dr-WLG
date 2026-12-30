"""Today: a classroom on the West Columbia campus. Morning sun through wide windows, desks a little out of line, a clean blackboard at the end of the tour."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from school import *
import kit, school, today_things as Q, today_prints as PR
RAY = (1, .32, -.375); outdoors('wlg_grounds_today', 1, True, RAY)
start('today', 9, 11, 3, ambience='classroom', exposure=1.55); room['last'] = True; H, L, T = 4.5, 5.5, 3
sky('wlg_grounds_today', 4.5, view_exposure=1.0); sun(RAY, 46, (1, .86, .67), .55); beyond('F', (.75, .72, .64), .10)

def tube(pts, r, material, seg=8, coll='vx', closed=False, k=5):
    """Round bar along a smooth curve through pts, built straight as a mesh (the one from entrance.py)."""
    P = [V(p) for p in pts]; n = len(P); C = []; k = 1 if n == 2 else k; seg = max(5, seg)
    if material.name == 'strap': k, seg = 3, 5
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
    if not closed: uv += [(0, 0)] * (2 * seg); f += [tuple(range(seg))[::-1], tuple((m - 1) * seg + q for q in range(seg))]
    o = obj('tube', v, f, material, True, uv, coll); o.data.set_sharp_from_angle(angle=math.radians(50)); return o
kit.tube = school.tube = tube
_bevel = kit.bevel; kit.bevel = lambda o, w=.004, seg=1: _bevel(o, w, 1)   # one facet is enough on hundreds of small edges
def dup(objs, at, turn=0):
    """Another copy of finished pieces that were built round the origin."""
    out = []
    for o in objs: q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ o.matrix_basis; out.append(q)
    return out
_row = bookrow
def bookrow(*a, **k):   # hundreds of books: plain blocks, the edges are finer than a pixel
    school.box = lambda lo, hi, m, b=0, along=None, coll='vx', shift=None: box(lo, hi, m, 0, along, coll, shift)
    try:
        o = _row(*a, **k); bands = [q for q in o if q.dimensions.z < .006 or max(v.co.z for v in q.data.vertices) - min(v.co.z for v in q.data.vertices) < .006]; drop(bands[::2]); return [q for q in o if q not in bands[::2]]
    finally: school.box = box
def drop(objs): [bpy.data.objects.remove(o) for o in objs]
rad = math.radians; C = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

# ---------- materials ----------
cream = mat('wall cream', files=cmu(), size=1.624, color=hexc('#f5f1e6'), rough=1); share = {k: f'{TEX}/today-wall-cream_{k}.webp' for k in 'dnr'}
green = mat('wall green', maps=share, size=1.624, color=hexc('#7fae98'), rough=.85)
floor = mat('vinyl tile floor', files=vct(2048, 'vct_today3', .05, {(1, 1): (.58, .635, .57), (6, 4): (.58, .635, .57), (3, 6): (.70, .645, .53)}.items(), 5), size=2.438, res=2048, color=(1.13, 1.12, 1.08), rough=.62); tiles = mat('acoustic tile', files=acoustic(), size=2.4384, color=(1.22, 1.24, 1.27), res=2048)
alu = mat('aluminium', color=(.60, .60, .59), rough=.34, metal=1.0); chrome = mat('chrome', color=(.74, .74, .74), rough=.13, metal=1.0); dark = mat('dark rubber', color=(.03, .03, .032), rough=.6); enamel = mat('white enamel', color=(.80, .80, .77), rough=.35); grey = mat('grey enamel', color=(.20, .212, .218), rough=.42); forest = mat('green paint', color=hexc('#2f5a4c'), rough=.45)
glass = mat('window glass', color=(.965, .985, .975), rough=.02, glass=True); oak = mat('oak', 'oak_veneer_01', 1.1, (.98, .86, .70), .75, nscale=.5); corkm = mat('cork', files=cork(), size=1.0); page = mat('paper', color=(.80, .78, .71), rough=.9)
shade = mat('roller shade', 'rough_linen', .30, (1.0, .92, .76), 1, thin=.32); led = mat('light panel on', color=(.9, .9, .9), rough=.4, emissive=(4.6, 4.5, 4.2)); ledoff = mat('light panel off', color=(.78, .79, .78), rough=.3)
brass = mat('brass', color=(.78, .52, .20), rough=.28, metal=1.0)
navy = mat('navy cloth', 'denim_fabric', .5, (.42, .55, .95), 1); olive = mat('olive cloth', 'denim_fabric', .5, (.95, .95, .50), 1); wine = mat('wine cloth', 'denim_fabric', .5, (1.6, .42, .42), 1); strap = mat('strap', color=(.035, .035, .04), rough=.8)
yellow = mat('safety yellow', color=(.80, .47, .035), rough=.32); red = mat('red', color=(.48, .035, .025), rough=.35); blue = mat('blue', color=(.05, .13, .30), rough=.45)
keys = mat('black plastic', color=(.022, .022, .024), rough=.5); camo = mat('camo', files=Q.camo(), size=.4, rough=1, res=512); bench = mat('bench top', files=Q.butcher(), size=1.0, rough=1); pine = mat('pine', 'oak_veneer_01', .9, (1.75, 2.15, 3.0), .95, nscale=.4); hide = mat('tan leather', 'brown_leather', .4, (1.5, 1.1, .75), .9); black = mat('black leather', 'brown_leather', .35, (.30, .62, 1.5), .75); wool = mat('beret wool', color=(.018, .020, .030), rough=1)
gold = mat('gilt', color=(.80, .58, .20), rough=.22, metal=1.0); iron = mat('cast iron', color=(.16, .15, .145), rough=.55, metal=.8); lens = mat('safety lens', color=(.93, .96, .97), rough=.05, glass=True); gypsum = mat('plasterboard', color=(.70, .68, .62), rough=.95); laminate = mat('grey laminate', color=(.050, .051, .056), rough=.42); clear = mat('clear plastic', color=(.70, .78, .82), rough=.14)
cutout = mat('cut paper', color=(.82, .77, .63), rough=.95); felt = mat('green backing', color=hexc('#356553'), rough=1); gilded = mat('yellow border', color=(.76, .50, .10), rough=.9); buff = mat('blue card', color=(.16, .27, .42), rough=.95); tape = mat('painter tape', color=(.055, .21, .47), rough=.85)
usa = mat('flag us', files={'d': us_flag().save(f'{ART}/us.png') or f'{ART}/us.png'}, size=1, rough=.75, thin=.35, res=1024); sc = mat('flag sc', files={'d': sc_flag().save(f'{ART}/sc.png') or f'{ART}/sc.png'}, size=1, rough=.75, thin=.35, res=1024)

# ---------- printed things ----------
S = Sheet('today prints'); S.add('dial', 420, 420, dial)
def poster_order(d, w, h, im):
    im.paste(C('#f6f1e2'), (0, 0, w, h)); d.rectangle((0, 0, w, h * .16), fill=C('#2f5a4c')); d.text((w / 2, h * .082), 'Order of operations', font=font('besley', h * .062), fill=C('#fbf6e8'), anchor='mm')
    for i, (a, b, c) in enumerate((('( )', 'Parentheses', '#c8483a'), ('x²', 'Exponents', '#d58a2c'), ('× ÷', 'Multiply and divide', '#3f7f68'), ('+ −', 'Add and subtract', '#35597f'))): y = h * (.21 + i * .19); d.rounded_rectangle((w * .07, y, w * .31, y + h * .155), 14, fill=C(c)); d.text((w * .19, y + h * .078), a, font=font('sans6', h * .07), fill=(255, 255, 255), anchor='mm'); d.text((w * .36, y + h * .078), b, font=font('sans6', h * .043), fill=C('#22282a'), anchor='lm')
def poster_fractions(d, w, h, im):
    im.paste(C('#f3f0e6'), (0, 0, w, h)); d.text((w / 2, h * .075), 'Equal parts', font=font('besley', h * .065), fill=C('#35597f'), anchor='mm')
    for i, n in enumerate((1, 2, 3, 4, 6, 8)):
        y = h * (.15 + i * .135)
        for k in range(n): a, b = w * (.07 + .86 * k / n), w * (.07 + .86 * (k + 1) / n); d.rectangle((a, y, b, y + h * .115), fill=C(('#c8483a', '#d58a2c', '#e2bf4a', '#3f7f68', '#35597f', '#7a5b86')[i]), outline=C('#f3f0e6'), width=4); d.text(((a + b) / 2, y + h * .058), '1' if n == 1 else f'1/{n}', font=font('sans6', h * .045), fill=(255, 255, 255), anchor='mm')
S.add('order', 480, 662, poster_order); S.add('fractions', 480, 662, poster_fractions)
def worksheet(d, w, h, im):
    im.paste((250, 249, 245), (0, 0, w, h)); f = font('sans', h * .030)
    for i, t in enumerate(('3x + 5 = 20', '2(x − 4) = 10', 'x / 3 + 1 = 6', '7x = 4x + 12', '5 − 2x = −9', '½x + 8 = 11', '4(x + 1) = 28', '9 = 3x − 6')): x, y = w * (.08 + .47 * (i % 2)), h * (.09 + .22 * (i // 2)); d.text((x, y), f'{i + 1}.  {t}', font=f, fill=(30, 30, 34)); 
    for i, t in enumerate(('x = 5', 'x = 9', 'x = 15')): d.text((w * (.13 + .47 * (i % 2)), h * (.15 + .22 * (i // 2))), t, font=font('hand', h * .030), fill=(52, 60, 96))
S.add('worksheet', 360, 468, worksheet)
def ruled(seed):
    def go(d, w, h, im):   # notebook page: ruled, with a few lines of unreadable pencil
        im.paste((250, 248, 240), (0, 0, w, h)); g = random.Random(seed); [d.line((0, y, w, y), fill=(172, 196, 220), width=2) for y in range(60, h, 21)]; d.line((60, 0, 60, h), fill=(224, 150, 150), width=2)
        y = 60
        for l in (('Solve for x', '', '3x + 5 = 20', '3x = 15', 'x = 5', '', '7x = 4x + 12', '3x = 12', 'x = 4') if seed == 1 else ('Find the area', '', 'A = l × w', 'A = 12 × 7', 'A = 84', '', 'Then check it.')): d.text((74 + g.uniform(0, 5), y - 4), l, font=font('hand', 17), fill=(66, 68, 82), anchor='ls'); y += 21 if l else 21
    return go
S.add('notes1', 320, 416, ruled(1)); S.add('notes2', 320, 416, ruled(2))
def screen(d, w, h, im):
    im.paste(C('#f4f6f7'), (0, 0, w, h)); d.rectangle((0, 0, w, h * .10), fill=C('#2f5a4c')); d.rectangle((0, h * .10, w * .22, h), fill=C('#dfe7e4')); d.text((w * .26, h * .16), 'Solve for x', font=font('besley', h * .085), fill=C('#1c1a19')); d.text((w * .26, h * .32), '7x = 4x + 12', font=font('sans6', h * .10), fill=C('#35597f'))
    for i in range(4): d.rounded_rectangle((w * .26, h * (.50 + i * .115), w * .72, h * (.585 + i * .115)), 8, fill=C('#ffffff'), outline=C('#aebbb7'), width=2); d.text((w * .29, h * (.542 + i * .115)), f'x = {(3, 4, 6, 12)[i]}', font=font('sans', h * .05), fill=C('#33393b'), anchor='lm')
    for i in range(6): d.rounded_rectangle((w * .03, h * (.16 + i * .09), w * (.12 + .02 * (i * 5 % 4)), h * (.185 + i * .09)), 4, fill=C('#9fb3ab'))
S.add('screen', 640, 400, screen); S.material(.6); P = PR.papers(); P.material(.8); B_ = PR.boards(); B_.material(.75)
def black_art():
    """A washed board: long faint sweeps of the eraser, a paler band where hands reach, cloudier towards the tray."""
    W_, H_ = 2048, 620; im = Image.new('L', (W_ + 400, H_ + 400), 0); d = ImageDraw.Draw(im); g = random.Random(21)
    for _ in range(120):
        x, y, a, l = g.uniform(100, W_ + 200), g.uniform(120, H_ + 260), g.gauss(0, .22), g.uniform(160, 620); one = Image.new('L', (int(l) + 160, 200), 0); ImageDraw.Draw(one).line([(60, 100), (60 + l * .5, 100 + g.uniform(-26, 26)), (60 + l, 100)], fill=g.randint(10, 34), width=g.randint(26, 58), joint='curve'); one = one.filter(ImageFilter.GaussianBlur(g.uniform(7, 18))).rotate(math.degrees(a), expand=True); im.paste(ImageChops.add(im.crop((int(x - 80), int(y - 100), int(x - 80) + one.width, int(y - 100) + one.height)), one), (int(x - 80), int(y - 100)))
    v = np.asarray(im.crop((200, 200, 200 + W_, 200 + H_))) / 255; n1, n2 = noise(W_, 1.5, 4, 2, 40, H_), noise(W_, .5, 9, 60, 1e9, H_); y = np.linspace(0, 1, H_)[:, None]; q = np.clip(v * .62 * (1 + .22 * n2) + .030 + .014 * n1 + .05 * y ** 6, 0, 1); t = np.array([.095, .185, .145])[None, None] * (1 + .03 * n1[..., None]) + q[..., None] * np.array([.40, .42, .40]); return {'d': save('black_d', t), 'r': save('black_r', pack(np.clip(.60 + .25 * q + .02 * n1, 0, 1)))}
chalk = mat('chalkboard', files=black_art(), size=2.6, rough=1, res=2048)

# ---------- shell ----------
wins = []; z0, z1 = .92, 2.66; DH = 1.015
for u in (-2.45, 2.15): wins.append(glazing('L', u, 4.05, z0, z1, alu, glass, 4, (1.42,), fat=.045)[0])
for o in bpy.data.objects:   # sun on one edge and shade on the next: too much for light at the corners, so the window bars get a place on the light map
    if o.type == 'MESH' and o.data.materials and o.data.materials[0] == alu: o['bake'] = 'lm'
plate(0, floor, up=True); plate(T, tiles); door = (-DOOR_W / 2, DOOR_W / 2, 0, DOOR_H)
for s_, h_ in (('R', ()), ('F', (door,)), ('B', ()), ('L', wins)): wall(s_, green, 0, DH, h_); wall(s_, cream, DH, None, h_)
trim([(0, 0), (.022, 0), (.012, .003), (.006, .010), (.0045, .022), (.0045, .097), (.003, .10), (0, .10)], dark, 0); trim([(0, 0), (.02, 0), (.022, -.003), (.022, -.02), (.003, -.02), (0, -.02)], enamel, T, doors=False)
steel_frame('F', forest, floor)
for a, b, c0, c1 in wins:
    for y in (a, b): box((-H - .15, min(y, y + (.012 if y == b else -.012)), c0), (-H, max(y, y + (.012 if y == b else -.012)), c1), cream, 0, 2, coll='lm', shift=(0, 0))
    box((-H - .15, a, c1), (-H, b, c1 + .012), cream, 0, 1, coll='lm'); [box((-H - .02, y0, q0), (-H + .004, y1, q1), enamel, .0015) for y0, y1, q0, q1 in ((a - .012, a + .016, c0, c1 + .012), (b - .016, b + .012, c0, c1 + .012), (a + .016, b - .016, c1 - .016, c1 + .012))]; box((-H - .13, a - .03, c0 - .035), (-H + .05, b + .03, c0), oak, .006, 1, coll='lm')
# roller shades, each left where somebody stopped pulling
for a, b, c0, c1 in wins:
    w_ = (b - a - .02) / 2
    for i in range(2):
        p, q = a + .01 + i * w_ + .012, a + .01 + (i + 1) * w_ - .012; down = {(0, 0): .30, (0, 1): .46, (1, 0): .22, (1, 1): .34}[(int(a > -1), i)]; x = -H - .028; sl = obj('shade', [(x, p, c1 - down), (x, q, c1 - down), (x, q, c1 - .03), (x, p, c1 - .03)], [(0, 1, 2, 3)], shade, coll='vx'); boxuv(sl)
        if sl.data.polygons[0].normal.x < 0: sl.data.flip_normals()
        tube([(x - .012, p, c1 - .028), (x - .012, q, c1 - .028)], .024, enamel, 12); box((x - .006, p, c1 - down - .022), (x + .006, q, c1 - down), enamel, .004, 1); tube([(x + .022, q - .02, c1 - .03), (x + .022, q - .02, c1 - .95)], .0022, enamel, 5)
# lights: the row by the windows is off this morning
for ix in (-5, 0, 5):
    for iy in (-4, -2, 0, 2):
        x, y = (ix + .5) * .6096, (iy + 1) * 1.2192 - .6096; on = ix == 5 or (ix == 0 and iy in (-4, 2)); hx, hy = .3048 - .010, .6096 - .010
        for q in ((x - hx, y - hy, x + hx, y - hy + .016), (x - hx, y + hy - .016, x + hx, y + hy), (x - hx, y - hy + .016, x - hx + .016, y + hy - .016), (x + hx - .016, y - hy + .016, x + hx, y + hy - .016)): box((q[0], q[1], T - .010), (q[2], q[3], T - .001), enamel, .002)
        p = obj('panel', [(x - hx, y - hy, T - .005), (x + hx, y - hy, T - .005), (x + hx, y + hy, T - .005), (x - hx, y + hy, T - .005)], [(3, 2, 1, 0)], led if on else ledoff, coll='vx'); boxuv(p); p['fine'] = .4
        if on: p.visible_diffuse = False; panel_light((x, y, T - .014), .54, 1.14, 9, (1, .96, .90))
for x, y in ((-1.22, -1.83), (1.83, 1.83), (-1.22, 4.27)): lathe([(0, -.035), (.012, -.035), (.020, -.030), (.008, -.022), (.008, -.012), (.032, -.004), (.034, 0)][::-1], chrome, (x, y, T), 14)   # sprinklers
lathe([(.075, 0), (.075, -.018), (.062, -.038), (.03, -.044), (0, -.044)], enamel, (1.22, -.61, T), 28)   # smoke detector
box((-1.63, .52, T - .032), (-1.42, .73, T), enamel, .012)   # wireless access point

# pine boughs between the sun and the glass: never seen, they only break up the sunlight
def boughs():
    g = random.Random(17); v, f = [], []; d = V(RAY).normalized()
    for cx, cy, cz, n, r in ((-H, -3.7, 2.1, 60, .55), (-H, -1.2, 1.5, 34, .40), (-H, .9, 2.25, 70, .55), (-H, 2.6, 1.35, 30, .35), (-H, 3.9, 2.0, 60, .50)):
        c0 = V((cx, cy, cz)) - d * 5.5
        for _ in range(n):
            c = c0 + V((g.gauss(0, .5), g.gauss(0, r), g.gauss(0, r * .55))); q = V((g.gauss(0, 1), g.gauss(0, 1), g.gauss(.2, .8))).normalized()
            for k in range(9): t = (q + V((g.gauss(0, .55), g.gauss(0, .55), g.gauss(0, .55)))).normalized() * g.uniform(.10, .20); e = t.cross(V((g.random(), g.random(), g.random()))).normalized() * .006; i = len(v); v.extend((c - e, c + e, c + t)); f.append((i, i + 1, i + 2))
    o = obj('boughs', v, f, dark, coll='helper'); o.visible_camera = False
boughs()
# ---------- front wall ----------
def rimmed(side, u0, u1, a, b, m, prof, back, uv=False, coll='lm'):
    moulding(side, u0, u1, a, b, prof, m, outside=True); p = [V(q) + V(INTO[side]) * .012 for q in rect(side, u0, u1, a, b)]; f = V((0, 0, 1)).cross(V(INTO[side])).dot(p[1] - p[0]) < 0; o = obj('board', p, [(0, 1, 2, 3)], back, uvs=([(1, 0), (0, 0), (0, 1), (1, 1)] if f else [(0, 0), (1, 0), (1, 1), (0, 1)]) if uv else None, coll=coll)
    if o.data.polygons[0].normal.dot(V(INTO[side])) < 0: o.data.flip_normals()
    if not uv: boxuv(o)
    return o
ALU = [(0, 0), (0, .022), (.003, .026), (.026, .026), (.03, .022), (.03, 0)]; WOOD = [(0, 0), (0, .02), (.006, .026), (.038, .024), (.045, .016), (.045, 0)]
BX, BZ0, BZ1 = 2.02, .94, 2.16
rimmed('B', -BX, BX, BZ0, BZ1, oak, WOOD, chalk, True); box((-BX - .04, L - .095, BZ0 - .045), (BX + .04, L - .004, BZ0 - .030), oak, .004, 0); box((-BX - .04, L - .099, BZ0 - .045), (BX + .04, L - .090, BZ0 - .014), oak, .003, 0)
anchor('board', (0, L - .013, (BZ0 + BZ1) / 2), (0, -1, 0), 2 * BX, BZ1 - BZ0, view=(0, L - 3.05, 1.62), to=(0, L, 1.60))
for x, t in ((-.62, .08), (1.24, -.15)): move([box((-.065, -.024, 0), (.065, .024, .022), forest, .003), box((-.065, -.024, .022), (.065, .024, .036), oak, .003)], (x, L - .052, BZ0 - .030), t)
for i, x in enumerate((-1.5, -1.38, .15, .82, .93)): tube([(x, L - .055 + .006 * (i % 3), BZ0 - .0245), (x + (.075, .04, .078, .03, .06)[i], L - .050, BZ0 - .0245)], .0055, enamel if i % 4 else yellow, 8)

def letters(text, side, u, z, size, material, depth=.018, off=.010):
    c = bpy.data.curves.new('letters', 'FONT'); c.font = bpy.data.fonts.load(f'{ROOT}/assets/fonts/{FONTS["besley"]}.woff2', check_existing=True); c.body = text; c.size = size; c.extrude = depth / 2; c.resolution_u = 2; c.align_x = 'CENTER'; c.space_character = 1.03
    o = bpy.data.objects.new('letters', c); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new('letters', me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(material); [me.uv_layers.remove(q) for q in list(me.uv_layers)]; me.transform(Matrix.Translation((0, 0, depth / 2)))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.5], context='FACES'); bm.to_mesh(me); bm.free()   # nobody sees the back, and without it the bake cannot take one side for the other
    n_ = V(INTO[side]); r = V((0, 0, 1)).cross(n_); B_ = Matrix((r, V((0, 0, 1)), n_)).transposed().to_4x4(); base = {'L': (-H, u, z), 'R': (H, u, z), 'B': (u, L, z), 'F': (u, -L, z)}[side]; o.matrix_basis = Matrix.Translation(V(base) + n_ * off) @ B_; o['bake'] = 'vx'; o['fine'] = .3; boxuv(o); return o
letters('Why stop learning?', 'B', 0, 2.40, .40, forest)
clock((3.65, L - .002, 2.50), (0, -1, 0), dark, S, 'dial', .155, 8, 20, dark)
def poster(key, side, u, z, w, h, t=0): n = V(INTO[side]); b = {'B': (u, L - .004, z), 'F': (u, -L + .004, z), 'R': (H - .004, u, z)}[side]; p = printed(S, key, b, n, w, h, t, .003, .012, 5); p['fine'] = .2; return p
poster('fractions', 'B', -3.62, 1.76, .60, .827, -.008)
for x, k, f, s in ((-2.44, 'us', usa, 1), (2.36, 'sc', sc, 0)):
    staff(x, L - .32, brass, oak, 2.42); drape(k + '2' if k == 'sc' else k, f, (x, L - .32, 2.38), math.pi + .25 if s else -.03, flip=False, **({'spread': .72, 'dip': .24} if k == 'sc' else {}))

# ---------- right wall ----------
def sheetup(sheet, key, p, n, w, h, t=0, back=None, grow=.022, bow=.004, lift=.02, off=.004):
    """Paper on a board, on a coloured card a little larger than itself. The card is not quite straight either."""
    n = V(n); p = V(p)
    if back: b = kit.obj('card', [(-w / 2 - grow, -h / 2 - grow, 0), (w / 2 + grow, -h / 2 - grow, 0), (w / 2 + grow, h / 2 + grow, 0), (-w / 2 - grow, h / 2 + grow, 0)], [(0, 1, 2, 3)], back, coll='vx'); b.matrix_basis = Matrix.Translation(p + n * .0015) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(t * .4, 4, 'Z'); boxuv(b); b['fine'] = .2
    q = printed(sheet, key, p + n * off, n, w, h, t, bow, lift, 5); q['fine'] = .2; return q
pins = [red, forest, yellow]
def pin(c, n): lathe([(0, 0), (.0055, 0), (.0055, .004), (.003, .006), (.004, .010), (0, .011)], pins[R.randrange(3)], (0, 0, 0), 8).matrix_basis = Matrix.Translation(c) @ V(n).to_track_quat('Z', 'Y').to_matrix().to_4x4()
def strip(p, n, w=.055, h=.019, t=0, m=None):
    n = V(n); o = kit.obj('tape', [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m or tape, coll='vx'); o.matrix_basis = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(t, 4, 'Z'); boxuv(o); return o
MW, MH = 2.50, 1.44; mc = -2.15; WR = (-1, 0, 0)
rimmed('R', mc - MW / 2, mc + MW / 2, 1.18, 1.18 + MH, oak, WOOD, felt); Q.scallops('R', mc - MW / 2, mc + MW / 2, 1.18, 1.18 + MH, gilded, off=.013)
letters('Why stop learning?', 'R', mc, 2.255, .245, cutout, .0025, .0165)
for i, (u, z, h, t) in enumerate(((.79, 1.665, .527, .018), (0, 1.70, .527, -.012), (-.79, 1.655, .527, .010))): sheetup(B_, f'mission{i}', (H - .012, mc + u, z), WR, .74, h, t, gilded if i == 1 else buff); [pin((H - .021, mc + u + s * .33, z + h / 2 - .025), WR) for s in (-1, 1)]
anchor('mission', (H - .013, mc, 1.18 + MH / 2), (-1, 0, 0), MW, MH, view=(1.45, mc - .35, 1.62), to=(H, mc, 1.78), hit=(.2, MH, MW))
CW, CH, cc = 2.70, 1.34, 1.75; cz = 1.75; rimmed('R', cc - CW / 2, cc + CW / 2, cz - CH / 2, cz + CH / 2, oak, WOOD, corkm)
sl = kit.obj('strip', [(H - .0135, cc + a * .98, cz + CH / 2 - .125 + b * .083 + a * .004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0)], felt, coll='vx'); boxuv(sl); sl.data.polygons[0].normal.x > 0 and sl.data.flip_normals(); letters('What students do here', 'R', cc, cz + CH / 2 - .175, .150, cutout, .0025, .0190)
for i in range(6):
    u, z = cc - (i % 3 - 1) * .86, cz + (.20 if i < 3 else -.355) + (.006, -.008, .010, -.006, .008, -.008)[i]; t = (.012, -.02, .015, -.014, .02, -.01)[i]; sheetup(B_, f'card{i}', (H - .013, u, z), WR, .655, .480, t, (gilded, buff, wine, buff, forest, gilded)[i])
    [pin((H - .021, u + s * .29, z + .215), WR) for s in ((-1, 1) if i % 2 else (0,))]
anchor('week', (H - .014, cc, cz), (-1, 0, 0), CW, CH, view=(1.45, cc - .3, 1.62), to=(H, cc, 1.70), hit=(.2, CH, CW))
# photographs from the school's own website, in plain black frames
THIN = [(0, 0), (0, .020), (.002, .023), (.013, .023), (.015, .021), (.015, 0)]; mount = mat('photo mount', color=(.83, .82, .79), rough=.9); pf = dict(profile=THIN, border=.045, wire=False)
framed('shop', 'todayShop', 'R', -.25, 2.05, keys, mount, w=.80, **pf); framed('auto', 'todayAuto', 'R', -.25, 1.345, keys, mount, w=.80, **pf); framed('jrotc', 'todayJrotc', 'R', 3.72, 1.80, keys, mount, w=.98, **pf); framed('colleges', 'todayMidlands', 'F', -1.40, 1.74, keys, mount, w=1.10, **pf); framed('front', 'todaySchool', 'F', -2.70, 1.74, keys, mount, w=.90, **pf)
# ---------- shelves, cabinets and what is on them ----------
COL = [forest, blue, red, enamel, oak, dark, grey]
def books(x0, x1, z, seed, side, at, **k): return move(bookrow(x0, x1, z, COL, page, seed=seed, **k), at, side)
def case(w, h, d, shelves, m):
    """Open shelving round the origin, front towards -y."""
    o = [box((-w / 2, 0, 0), (-w / 2 + .02, d, h), m, .002, 2), box((w / 2 - .02, 0, 0), (w / 2, d, h), m, .002, 2), box((-w / 2, -.004, h), (w / 2, d, h + .024), m, .004, 0), box((-w / 2 + .02, .02, 0), (w / 2 - .02, d, .07), m, 0, 0), box((-w / 2 + .02, d - .008, .07), (w / 2 - .02, d, h), m, 0, 0)]
    for z in shelves: o.append(box((-w / 2 + .02, .004, z - .02), (w / 2 - .02, d - .008, z), m, .002, 0))
    return o
# low shelves under the windows
LW = 1.36; lows = [-4.55 + LW / 2 + i * (LW + .006) for i in range(6)]
for i, y in enumerate(lows):
    move(case(LW, .74, .32, (.09, .42), oak), (-H + .325, y, 0), -math.pi / 2 + math.pi); g = random.Random(i)
    for z in (.09, .42):
        if (i * 2 + (z > .2)) % 3 == 1:   # plain storage bins
            for k in range(3): q = y - .43 + k * .43; m = (forest, blue, grey)[(i + k) % 3]; box((-H + .05, q - .17, z), (-H + .30, q + .17, z + .17), m, .012, 1); box((-H + .04, q - .18, z + .165), (-H + .31, q + .18, z + .185), m, .006, 1)
        else: books(-.62, -.62 + g.uniform(.55, 1.18), z, i * 7 + int(z * 10), math.pi / 2, (-H + .315, y, 0), depth=.2)
solid(-H, lows[0] - LW / 2, -H + .34, lows[-1] + LW / 2)
# on the window sills and the shelves: seedlings for the garden, books, a hard hat
def on(name, p, turn=0, scale=1, tris=None, **k): return scan(name, p, turn, scale, tris, **k)
SX = -H + .17; SZ = .764; LW = 1.36
on('potted_plant_02', (SX + .01, -4.05, SZ), .8, .46, 1900); on('potted_plant_02', (SX, 3.62, SZ), 2.4, .40, 1700)
soil = mat('soil', color=(.045, .028, .018), rough=1); leaf = mat('seedling', color=(.13, .30, .06), rough=.6, thin=.5)
def seedlings(y0, seed):
    g = random.Random(seed); x0, z = -H + .06, SZ; w, l = .24, .50; box((x0, y0, z), (x0 + w, y0 + l, z + .012), dark, .003); v, f = [], []
    for i in range(4):
        for j in range(8):
            x, y = x0 + .03 + i * .06, y0 + .032 + j * .062; box((x - .026, y - .027, z + .008), (x + .026, y + .027, z + .052), dark, 0); s = box((x - .022, y - .023, z + .046), (x + .022, y + .023, z + .0535), soil, 0)
            if g.random() < .1: continue
            h = g.uniform(.03, .075); lx, ly = g.gauss(.012, .008), g.gauss(0, .008); top = V((x + lx, y + ly, z + .052 + h)); k = len(v); v += [(x - .001, y, z + .05), (x + .001, y, z + .05), tuple(top + V((.0008, 0, 0))), tuple(top - V((.0008, 0, 0)))]; f.append((k, k + 1, k + 2, k + 3)); a0 = g.random() * 3
            for q in range(4):
                a = a0 + q * math.pi / 2 * (1 if q < 4 else 1); s_ = g.uniform(.012, .022) * (1 if q % 2 else .75); b = top - V((0, 0, .012 * (q % 2))); d = V((math.cos(a), math.sin(a), g.uniform(.1, .6))).normalized(); e = V((-math.sin(a), math.cos(a), 0)); k = len(v); v += [tuple(b), tuple(b + d * s_ * .5 + e * s_ * .34), tuple(b + d * s_), tuple(b + d * s_ * .5 - e * s_ * .34)]; f.append((k, k + 1, k + 2, k + 3))
    o = obj('seedlings', v, f, leaf, True, coll='vx'); boxuv(o)
seedlings(-1.80, 1); seedlings(-1.22, 2)
box((-H + .02, -1.86, SZ + .000), (-H + .32, -.66, SZ + .003), grey, 0)
for y, x, a in ((-1.76, .10, .1), (-1.55, .24, -.2), (-1.18, .12, .05), (-.96, .25, .15)): move(box((-.006, -.001, 0), (.006, .001, .11), enamel, .0005, 0), (-H + x, y, SZ + .04), a + 1.4)
def G(name, p, t=0, s=1, n=1500, lay=None):
    """A small scanned thing. lay: 'X' or 'Y' lays an upright scan on its side."""
    o = scan(name, (0, 0, 0), 0, s, n, res=512); d = f'{CACHE}/ph/{name}/textures/{name}_'; m = mat(name + ' scan', maps={k: kit._webp(f'{d}{q}_1k.jpg', f'{name}_{q}_512', 512, 84) for k, q in (('d', 'diff'), ('n', 'nor_gl'), ('r', 'arm'))}, metal=1.0)   # the kit takes the colour of a "metal_..." or "alarm" scan for its gloss
    for q in o:
        if q['bake'] == 'vx': q.data.materials.clear(); q.data.materials.append(m)
    if lay: r = Matrix.Rotation(math.pi / 2, 4, lay); [setattr(q, 'matrix_basis', r @ q.matrix_basis) for q in o]; bpy.context.view_layer.update(); z = min((q.matrix_basis @ v.co).z for q in o for v in q.data.vertices); move(o, (0, 0, -z))
    return move(o, p, t)
can = G('watering_can_metal_01', (SX + .01, -.42, SZ), 1.75, .92, 2600)
for q in can: bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); print('can: open edges', sum(len(e.link_faces) != 2 for e in bm.edges), 'volume', bm.calc_volume(signed=True)); bm.to_mesh(q.data); bm.free()
G('trowel_01', (SX + .03, .78, SZ), .5, 1, 1100); G('garden_gloves_01', (SX, 1.08, SZ), 1.3, .95, 1700)
move(bookrow(-.32, .30, 0, COL, page, seed=31, depth=.18), (-H + .30, .15, SZ), math.pi / 2)
def pile(x, y, z, seed, n=3, t=0):
    g = random.Random(seed)
    for i in range(n): w, d, h = g.uniform(.17, .21), g.uniform(.23, .27), g.uniform(.018, .04); c = COL[g.randrange(5)]; m = move([box((-w / 2, -d / 2, .002), (w / 2 - .003, d / 2, h - .002), page, 0), box((-w / 2, -d / 2 - .003, 0), (w / 2, d / 2 + .003, .0025), c, 0), box((-w / 2, -d / 2 - .003, h - .0025), (w / 2, d / 2 + .003, h), c, 0), box((-w / 2 - .002, -d / 2 - .003, 0), (-w / 2, d / 2 + .003, h), c, 0)], (x, y, z), t + g.gauss(0, .14)); z += h
    return z
pile(-H + .19, 1.55, SZ, 4, 4, .1); pile(-H + .18, 2.65, SZ, 9, 2, -.2)
# tall bookcase by the entry, right wall
bw = 1.25; move(case(bw, 1.86, .30, (.09, .47, .83, 1.18, 1.52), oak), (H - .305, -4.62, 0), -math.pi / 2); solid(H - .32, -4.62 - bw / 2, H, -4.62 + bw / 2)
for i, z in enumerate((.09, .47, .83, 1.18, 1.52)): g = random.Random(50 + i); a = g.uniform(.45, 1.12); move(bookrow(-.60, -.60 + a, z, COL, page, seed=60 + i, depth=.21, h=(.19, .29 if i < 4 else .26)), (H - .295, -4.62, 0), -math.pi / 2)
pile(H - .16, -5.02, .83, 12, 3); pile(H - .16, -4.99, 1.52, 13, 2); pile(H - .17, -4.3, 1.885, 15, 3, 1.5)
for i, y in enumerate((-2.64, -1.27)):
    move(case(LW, .74, .32, (.09, .42), oak), (H - .325, y, 0), -math.pi / 2); g = random.Random(70 + i)
    for z in (.09, .42): move(bookrow(-.62, -.62 + g.uniform(.5, 1.15), z, COL, page, seed=80 + i * 3 + int(z * 9), depth=.2), (H - .315, y, 0), -math.pi / 2)
solid(H - .34, -3.33, H, -.58); pile(H - .17, -2.95, SZ, 41, 3, .15); on('potted_plant_02', (H - .19, -.90, SZ), 1.5, .44, 1700); move(bookrow(-.24, .20, 0, COL, page, seed=47, depth=.18), (H - .28, -1.75, SZ), -math.pi / 2)
# steel cupboard: what the cadets wear and win
cy = 3.71; box((H - .46, cy - .60, .06), (H, cy + .60, 1.02), grey, .006, 2); box((H - .43, cy - .58, 0), (H, cy + .58, .06), dark, 0); box((H - .4615, cy - .0015, .08), (H - .4600, cy + .0015, 1.0), dark, 0); solid(H - .48, cy - .62, H, cy + .62)
for s in (-1, 1):
    for z in (.80, .83, .86, .89): box((H - .4606, cy + s * .30 - .07, z), (H - .4596, cy + s * .30 + .07, z + .008), dark, 0)
for s in (-1, 1): box((H - .485, cy + s * .05 - .008, .50), (H - .460, cy + s * .05 + .008, .64), chrome, .004, 2)
f, z = Q.folded(camo, n=4, seed=3); move(f, (H - .24, cy - .33, 1.02), -math.pi / 2 + .06); move(Q.patrol_cap(camo), (H - .25, cy - .32, 1.02 + z - .002), math.pi + .35)
f, z = Q.folded(camo, n=3, seed=8, h=.015); move(f, (H - .23, cy + .03, 1.02), -math.pi / 2 - .05); move(Q.beret(wool, keys), (H - .27, cy + .03, 1.02 + z - .003), 2.2)
move(Q.trophy(gold, dark, .285), (H - .16, cy + .30, 1.02), -math.pi / 2 + .2); move(Q.trophy(gold, oak, .245, False), (H - .13, cy + .47, 1.02), -math.pi / 2 - .1); move(Q.trophy(gold, dark, .215), (H - .27, cy + .44, 1.02), -math.pi / 2 + .5)
[move(Q.boot(black, dark, strap, s), (H - .62, cy - .36 + s * .062, 0), math.pi / 2 + .10 + s * .04) for s in (-1, 1)]; solid(H - .86, cy - .50, H - .40, cy - .22)
# trades bench under the board: building and cars
by = 1.75; bx = H - .30; move(Q.workbench(bench, grey, pine, 2.36, .56, .88), (bx, by, 0), -math.pi / 2); solid(H - .60, by - 1.2, H, by + 1.2); BZ = .8805
def onb(o, u, v, t=0, z=BZ): return move(o, (bx - v, by - u, z), -math.pi / 2 + t)   # u: to the right as you face it, v: towards you
onb(Q.hardhat(yellow, dark, keys), .92, .06, -1.2); onb(Q.hardhat(enamel, dark, keys), .56, -.08, -2.1); onb(Q.glasses(lens, keys), .67, .19, .25)
o = Q.tool_belt(hide, keys, chrome, oak); [setattr(q, 'matrix_basis', Matrix.Rotation(-math.pi / 2, 4, 'X') @ q.matrix_basis) for q in o]; onb(o, -.70, -.02, .10, BZ + .012); T_ = lambda name, u, v, t, n, s=1, z=BZ, lay=None: G(name, (bx - v, by - u, z), -math.pi / 2 + t, s, n, lay)
T_('cross_pein_hammer', -.30, .13, 1.2, 1100, lay='X'); T_('measuring_tape_01', -.12, -.02, .8, 1500); T_('Drill_01', .10, -.13, .4, 1900); onb(Q.rotor(iron, chrome), .27, .10); T_('combination_wrench', -.05, .18, 1.75, 900); T_('ratchet_wrench', .47, .20, 1.3, 1500, lay='X')
printed(P, 'fly4', (bx - .10, by + .98, BZ + .0015), (0, 0, 1), .215, .279, -math.pi / 2 + .15, .002, .006, 4)
T_('metal_toolbox', .72, -.02, .06, 3200, 1, .179)
for i, (u0, u1, v, z) in enumerate(((-1.0, .30, -.16, .179), (-.96, .34, -.06, .179), (-1.02, .20, .04, .179), (-.98, .27, -.12, .218), (-.90, .32, -.01, .218), (-.94, .18, -.07, .257))): onb(box((u0, -v - .0445, 0), (u1, -v + .0445, .038), pine, .003, 0), 0, 0, 0, z)
anchor('trades', (H - .32, by, .95), (-1, 0, 0), 2.3, .5, view=(2.55, by - .12, 1.62), to=(H - .28, by - .02, .90), hit=(.62, .95, 2.36))
room['anchors']['trades']['p'][1] = .55
# a practice piece of house wall stands on the floor beside it
o = Q.wall_sample(pine, gypsum, blue, brass, enamel, chrome, .80, .80); t = Matrix.Rotation(-.10, 4, 'X')
for q in o: q.matrix_basis = t @ q.matrix_basis
move(o, (H - .185, .30, .004), -math.pi / 2); solid(H - .24, -.56, H, .32)
# interactive display in the corner
move(Q.display(keys, chrome, B_, 'lesson'), (3.80, 4.76, 0), -.64); solid(3.30, 4.36, H, 5.3)
poster('order', 'F', 3.82, 1.80, .50, .69, .006)

# ---------- desks and chairs ----------
def desk0():
    w, d, h = .68, .50, .745; o = [box((-w / 2, -d / 2, h - .024), (w / 2, d / 2, h), oak, .005, 0), box((-w / 2 - .0015, -d / 2 - .0015, h - .020), (w / 2 + .0015, d / 2 + .0015, h - .005), dark, .001, 0)]
    o += [box((-.27, -.21, h - .145), (.27, .20, h - .140), grey, 0), box((-.27, .197, h - .145), (.27, .201, h - .024), grey, 0)] + [box((min(s * .27, s * .274), -.21, h - .145), (max(s * .27, s * .274), .20, h - .024), grey, 0) for s in (-1, 1)]
    for s in (-1, 1): o.append(tube([(s * .335, -.225, .012), (s * .300, -.200, h - .10), (s * .290, -.150, h - .036), (s * .290, .150, h - .036), (s * .300, .200, h - .10), (s * .335, .225, .012)], .0135, chrome, 7, k=3)); o += [lathe([(0, 0), (.016, 0), (.018, .006), (.017, .026), (0, .026)], dark, (s * .335, t * .225, 0), 7) for t in (-1, 1)]
    for q in o[:2]: q['fine'] = .09
    return o
def table(x, y, t):
    """The two-seat table of the school's own classrooms: dark laminate, grey folding legs."""
    o = [box((-.76, -.30, .717), (.76, .30, .7445), laminate, .003, 0), box((-.762, -.302, .720), (.762, .302, .741), dark, .003, 0), box((-.66, -.012, .685), (.66, .012, .717), grey, .002, 0)]; o[0]['fine'] = .09
    for s in (-1, 1): o += [tube([(s * .60, -.255, .012), (s * .60, -.235, .60), (s * .60, -.20, .700), (s * .60, .20, .700), (s * .60, .235, .60), (s * .60, .255, .012)], .0125, grey, 8, k=3), tube([(s * .60, -.24, .30), (s * .60, .24, .30)], .009, grey, 7), tube([(s * .60, 0, .30), (s * .30, 0, .69)], .008, grey, 7)] + [lathe([(0, 0), (.017, 0), (.017, .024), (0, .024)], dark, (s * .60, q * .255, 0), 10) for q in (-1, 1)]
    return move(o, (x, y, 0), t)
chair0 = on('SchoolChair_01', (0, 0, 0), math.pi, .88, 1850); spare = dup(chair0, (0, 0, 0)); dk = desk0(); gj = random.Random(12); DESKS = []
for r, y in enumerate((-2.75, -1.15, .45)):
    for c, x in enumerate((-3.20, -1.93, -.66, .61)):
        if r == 2 and c % 2 == 0: TB = (x + .635 + gj.gauss(0, .03), y + gj.gauss(0, .03), gj.gauss(0, .02)); table(*TB)
        px, py, t = x + gj.gauss(0, .035), y + gj.gauss(0, .06), gj.gauss(0, .055); s = (c % 2 * 2 - 1) * .37; (px, py, t) = (TB[0] + s * math.cos(TB[2]), TB[1] + s * math.sin(TB[2]), TB[2]) if r == 2 else (px, py, t); DESKS.append((px, py, t)); r < 2 and dup(dk, (px, py, 0), t); out_ = {(0, 3): (.20, -.36, -.62), (1, 1): (.10, -.22, .42), (2, 2): (-.16, -.30, .75), (2, 0): (.02, -.05, .1), (1, 3): (.05, -.18, -.25)}.get((r, c), (gj.gauss(0, .03), gj.uniform(-.10, .06), gj.gauss(0, .12))); cx, cy_ = px + out_[0], py - .47 + out_[1]; dup(chair0, (cx, cy_, 0), t + out_[2]); solid(px - .36, py - .62, px + .36, py + .27)
drop(dk)
# teacher's desk by the front window
tx, ty = -2.95, 3.55; tt = -.10
teach = [box((-.76, -.38, .725), (.76, .38, .755), oak, .006, 0)] + [box((s * .52 - .22, -.33, .10), (s * .52 + .22, .33, .725), grey, .005, 2) for s in (-1, 1)] + [box((-.30, .28, .28), (.30, .30, .725), grey, .002, 0)] + [box((s * .52 - .20, .3305, z), (s * .52 + .20, .334, z + .165), grey, .002, 0) for s in (-1, 1) for z in (.12, .31, .50)]
for s in (-1, 1):
    for a in (-.19, .19): teach += [box((s * .52 + a - .02, b - .02, 0), (s * .52 + a + .02, b + .02, .10), dark, .002, 2) for b in (-.29, .29)]
    teach += [box((s * .52 - .05, .334, z + .10), (s * .52 + .05, .350, z + .112), chrome, .002, 0) for z in (.12, .31, .50)]
teach[0]['fine'] = .1; move(teach, (tx, ty, 0), tt); solid(tx - .80, ty - .44, tx + .80, ty + .85); move(chair0, (tx + .12, ty + .72, 0), math.pi + .35)

# ---------- things on the desks ----------
shell = mat('laptop shell', color=(.42, .43, .45), rough=.38, metal=.6)
def at(i, u, v): x, y, t = DESKS[i]; return (x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t), .7455), t
def sheetdown(key, i, u, v, a, w=.216, h=.279): p, t = at(i, u, v); q = printed(S, key, (p[0], p[1], p[2] + .0012), (0, 0, 1), w, h, t + a, .002, .006, 4); q['fine'] = .2
def notebook(i, u, v, a, cover, keys_=('notes1', 'notes2')):
    p, t = at(i, u, v); M = [box((-.212, -.140, 0), (.212, .140, .003), cover, .001), box((-.206, -.135, .003), (-.004, .135, .008), page, 0), box((.004, -.135, .003), (.206, .135, .010), page, 0)]
    M += [printed(S, keys_[0], (-.105, 0, .0085), (0, 0, 1), .200, .268), printed(S, keys_[1], (.105, 0, .0105), (0, 0, 1), .200, .268)] + [tube([(-.007, -.125 + k * .0147, .006), (0, -.125 + k * .0147, .0165), (.007, -.125 + k * .0147, .006)], .0009, chrome, 5, k=1) for k in range(18)]; move(M, p, t + a)
def pencil(i, u, v, a, m=yellow, z=0):
    p, t = at(i, u, v); r = .0036; o = [tube([(-.080, 0, r), (.075, 0, r)], r, m, 6), tube([(-.090, 0, r), (-.080, 0, r)], r * 1.02, chrome, 6), tube([(-.098, 0, r), (-.090, 0, r)], r * .95, red, 6), lathe([(r, 0), (.0008, .018), (0, .019)], oak, (0, 0, 0), 6)]; o[-1].matrix_basis = Matrix.Translation((.075, 0, r)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); move(o, (p[0], p[1], p[2] + z), t + a)
def shut(i, u, v, a, cover):
    p, t = at(i, u, v); move([box((-.108, -.140, 0), (.108, .140, .012), cover, .002)], p, t + a)
def bottle(x, y, z, m): lathe([(0, 0), (.033, 0), (.036, .004), (.036, .155), (.030, .180), (.022, .190), (.022, .196), (0, .196)], m, (x, y, z), 24); lathe([(0, .194), (.026, .194), (.026, .226), (.022, .232), (0, .232)], dark, (x, y, z), 20)
def put(o, i, u, v, a=0, z=0): p, t = at(i, u, v); return move(o, (p[0], p[1], p[2] + z), t + a)
put(Q.open_book(P, 'pmath', 'pmath2', page, blue), 3, -.04, -.05, .07); put(Q.calculator(keys, grey, P, 'calc'), 3, .255, -.06, -.12); pencil(3, .06, -.17, .25, z=.0155)
for i, a in ((2, .05), (9, -.08)): p, t = at(i, 0, .02); laptop(shell, keys, S, 'screen', p, t + a, 112)
put(Q.patrol_cap(camo), 1, .20, .10, 2.0); put(Q.workbook(P, 'gedread', page, wine), 1, -.12, -.02, .14)
put(Q.binder(enamel, page, chrome, label='blabel', sheet=P), 0, -.20, -.14, -.08); pencil(0, .18, -.05, 1.1)
put(Q.open_binder(red, page, chrome, P, 'nline1', 'nline2'), 7, -.02, -.03, -.05); pencil(7, .12, -.10, .9, m=blue, z=.0225)
notebook(6, .03, -.05, -.12, wine, ('notes2', 'notes1')); pencil(6, -.10, .15, .2)
put(Q.workbook(P, 'gedsci', page, forest), 5, .10, .02, -.18); sheetdown('worksheet', 5, -.17, -.02, .10)
f, z = Q.folded(camo, w=.31, d=.25, n=3, seed=5); put(f, 4, -.08, .04, .12); put(Q.workbook(P, 'gedsoc', page, navy), 4, -.07, .03, -.10, z)
put(Q.binder(navy, page, chrome, thick=.05), 8, -.18, -.12, .05); put(Q.binder(red, page, chrome, thick=.038), 8, -.16, -.13, -.09, .0505); sheetdown('worksheet', 8, .28, -.06, -.12)
p, t = at(10, .02, -.05); q = printed(P, 'pread', (p[0], p[1], p[2] + .0012), (0, 0, 1), .211, .280, t + .12, .002, .006, 5); q['fine'] = .2; pencil(10, .16, -.04, 1.3); put(Q.calculator(keys, grey, P, 'calc'), 10, -.20, .04, .3)
put(Q.open_binder(blue, page, chrome, P, 'nline2', 'nline1'), 11, .02, -.04, .06); put(Q.workbook(P, 'gedmath', page, blue), 11, .20, .18, -1.45)
for i, u, v, m in ((3, -.29, .17, blue), (9, .28, .16, forest), (6, .27, .17, chrome), (11, -.24, .20, clear)): p, _ = at(i, u, v); bottle(*p, m)
# teacher's things
def tp(u, v): return (tx + u * math.cos(tt) - v * math.sin(tt), ty + u * math.sin(tt) + v * math.cos(tt), .7555)
laptop(shell, keys, S, 'screen', tp(.10, .06), tt + math.pi + .15, 105); pile(*tp(-.55, .02), 33, 3, .1); on('stationery_supplies', tp(.58, -.14), .4, 1, 1500)
for k in range(5): q = tp(.50 + .004 * k, .16); s = printed(S, 'worksheet', (q[0], q[1], q[2] + .001 + k * .0012), (0, 0, 1), .216, .279, .03 * (k * 7 % 5 - 2) + tt)
mug = lathe([(0, 0), (.036, 0), (.040, .004), (.041, .092), (.0385, .094), (.037, .090), (.036, .012), (0, .010)], forest, tp(-.24, -.20), 28); q = V(tp(-.24, -.20)); tube([q + V((.040, 0, .076)), q + V((.066, 0, .070)), q + V((.068, 0, .038)), q + V((.040, 0, .022))], .0048, forest, 8)
move(Q.sanitizer(clear, 0, enamel, P, 'sani'), tp(.30, .24), tt + math.pi); move(Q.tissues(P, 'tissue', page), tp(-.50, .27), tt + .1)
# bags
B = lambda m, i, u, v, turn, lean, seed, k=1.0: backpack(m, strap, chrome, (DESKS[i][0] + u, DESKS[i][1] + v, 0), turn, lean, seed, k)
B(navy, 3, .47, -.30, 1.2, -13, 1); B(blue, 6, -.46, -.12, -1.9, -9, 2, .95); B(wine, 11, .46, -.10, 1.75, -11, 5)

# ---------- entry wall ----------
rimmed('F', 1.35, 3.40, 1.12, 2.30, oak, WOOD, corkm); WF = (0, 1, 0)
for k, (i, x, z, t, m) in enumerate(((0, 1.62, 1.95, .03, forest), (3, 2.03, 1.90, -.02, blue), (1, 2.44, 1.97, .015, wine), (5, 2.86, 1.91, -.03, None), (4, 1.70, 1.47, -.02, None), (2, 2.14, 1.44, .03, None), (0, 3.18, 1.62, .02, None), (3, 2.72, 1.45, -.012, gilded))): sheetup(P, f'fly{i}', (x, -L + .013, z), WF, .25, .325, t, m, .010, .003, .028); pin((x, -L + .021, z + .148), WF)
for x, z, t in ((3.10, 2.08, .1), (3.20, 1.99, -.15), (2.40, 1.62, .06)): strip((x, -L + .0142, z), WF, .076, .076, t, gilded if z > 2 else cutout)
box((-4.36, -L, 1.56), (-3.32, -L + .02, 1.66), oak, .004, 0); hooks = [-4.22 + i * .255 for i in range(4)]
for x in hooks: tube([(x, -L + .02, 1.615), (x, -L + .06, 1.605), (x, -L + .075, 1.635)], .0055, chrome, 6); tube([(x, -L + .02, 1.585), (x, -L + .045, 1.575), (x, -L + .055, 1.592)], .0055, chrome, 6)
for k, i in enumerate((1, 2, 3)): h = Q.headphones(keys if k % 3 else grey, dark, chrome); [q.__setitem__('fine', .2) for q in h]; move(h, (hooks[i], -L + .064, 1.613), (.06, -.08, .03, .10)[k])
backpack(olive, strap, chrome, (-4.20, -L + .155, 1.12), math.pi, 4, 7, .95)
move(Q.vest(P, 'vest', keys, w=.27, h=.60), (H - .012, -3.70, 2.02), -math.pi / 2); q = lathe([(0, 0), (.016, 0), (.016, .004), (.005, .006), (.005, .022), (.009, .026), (0, .028)], chrome, seg=12); q.matrix_basis = Matrix.Translation((H, -3.70, 2.012)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y')
box((.80, -L, 1.02), (.875, -L + .006, 1.135), enamel, .002, 2); box((.832, -L + .004, 1.065), (.843, -L + .014, 1.09), enamel, .002)
move(Q.extinguisher(red, keys, chrome, P, 'ext'), (1.09, -L, .78), math.pi); G('fire_alarm', (.98, -L + .0135, 1.36), math.pi, 1, 1300)
box((-.165, -L, 2.44), (.165, -L + .045, 2.63), enamel, .006, 1); printed(P, 'exit', (0, -L + .0458, 2.535), WF, .30, .150, material=mat('exit sign', files={'d': f'{ART}/today papers.png'}, size=1, rough=.4, res=2048, emissive=None))
lathe([(0, 0), (.14, 0), (.145, .008), (.165, .34), (.170, .345), (.165, .352), (.158, .345), (.138, .02), (0, .018)], grey, (1.02, -L + .24, 0), 32); solid(.84, -L, 1.2, -L + .42)
for k in range(3): dup(spare, (2.25 + k * .012, -L + .36 + k * .045, k * .075), (.03, -.02, .04)[k])
solid(1.98, -L, 2.52, -L + .72); drop(spare)
lathe([(0, 0), (.165, 0), (.175, .012), (.205, .50), (.216, .505), (.216, .522), (.206, .525), (.198, .505), (.166, .02), (0, .02)], blue, (3.0, -L + .27, 0), 32); solid(2.76, -L, 3.24, -L + .52); backpack(navy, strap, chrome, (-3.62, -L + .17, 0), math.pi + .2, -9, 12)
# filing cabinet with the printer; tape that marks where tables belong, and tape that stayed when a poster went
move(Q.file_cabinet(grey, chrome, dark, P, 'flabel'), (-3.40, L - .29, 0), .02); move(Q.printer(enamel, keys, page, blue), (-3.41, L - .27, .721), -.03); solid(-3.62, L - .60, -3.18, L)
for i, (x, y, t) in enumerate(((-3.30, .78, 0), (-3.36, .72, 1.57), (-1.80, .79, .05), (-.76, .78, 0), (.76, .77, -.04), (.82, .71, 1.6), (3.05, .55, 1.57), (3.05, 2.95, 1.55), (3.09, .52, 0), (3.09, 2.98, .03))): box((-.055, -.024, 0), (.055, .024, .0012), tape, 0).matrix_basis = Matrix.Translation((x, y, i % 2 * .0013)) @ Matrix.Rotation(t, 4, 'Z')
for x, z, t in ((-3.30, 2.36, .5), (-2.08, 2.38, -.6), (3.62, 1.36, .2)): strip((x, -L + .001, z), WF, .045, .018, t, cutout)
# outlets, a cable, the plant by the board
for s, u in (('R', -3.45), ('R', .43), ('B', -2.95)): b = {'R': (H, u), 'B': (u, L)}[s]; box((b[0] - (.006 if s == 'R' else .035), b[1] - (.035 if s == 'R' else .006), .38), (b[0] + (0 if s == 'R' else .035), b[1] + (.035 if s == 'R' else 0), .50), enamel, .002, 2)
on('potted_plant_01', (-4.08, 4.90, 0), .6, 1.0, 6500, block=True)

anchor('classroom', (-1.4, -1.1, .8), (.5, -.86, 0), 3.4, 1.2, view=(1.75, -3.95, 1.62), to=(-1.75, .15, .92), hit=(4.2, 1.1, 4.0))
solid(-2.75, L - .5, -2.1, L); solid(2.2, L - .5, 2.8, L); room['stand'] = {'p': [1.05, 4.35], 'yaw': .12}
for o in bpy.data.objects:   # light changes slowly along thin rails and shelves: split them less finely
    if o.type == 'MESH' and o.get('bake') == 'vx' and 'fine' not in o:
        e = sorted(max(v.co[k] for v in o.data.vertices) - min(v.co[k] for v in o.data.vertices) for k in range(3)); o['fine'] = .20 if o.name.startswith('SchoolChair') else 1.0 if e[1] < .06 else .34 if e[0] < .03 else .18
nt = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons); import collections; cn = collections.Counter()
for o in bpy.data.objects:
    if o.type == 'MESH': cn[o.name.split('.')[0] + ':' + (o.data.materials[0].name if o.data.materials else '')] += sum(len(p.vertices) - 2 for p in o.data.polygons)
print('TOP', cn.most_common(24)); print('TRIS', nt, 'MATS', len(MATS), flush=True)
V0 = {'enter': ((1.05, -4.7, 1.62), (-.35, 2.2, 1.35), 75), 'classroom': ((1.75, -3.95, 1.62), (-1.75, .15, .92), 65), 'board': ((0, 2.45, 1.62), (0, 5.5, 1.6), 72), 'mission': ((1.45, -2.5, 1.62), (4.5, -2.15, 1.78), 62), 'week': ((1.45, 1.45, 1.62), (4.5, 1.75, 1.70), 62), 'back': ((1.6, 4.3, 1.62), (-1.2, -4.5, 1.2), 75), 'sc': ((1.2, 2.9, 1.6), (3.9, 4.6, 1.4), 62), 'desk': ((1.05, -3.9, 1.35), (.35, -2.75, .75), 50), 'flag': ((-.6, 2.6, 1.6), (-3.2, 5.2, 1.2), 65),
      'right': ((.9, -1.2, 1.62), (4.5, .9, 1.2), 78), 'trades': ((2.55, 1.63, 1.62), (4.22, 1.73, .90), 62), 'cadets': ((2.6, 3.4, 1.62), (4.4, 3.72, 1.25), 60), 'rail': ((-1.6, -2.9, 1.6), (-2.5, -5.5, 1.5), 75), 'sill': ((-3.0, -.6, 1.55), (-4.4, -.7, .8), 65), 'entry': ((1.6, -2.7, 1.62), (1.6, -5.5, 1.45), 75), 'tables': ((.9, -.6, 1.6), (-1.0, .5, .75), 62), 'photos': ((2.4, -.25, 1.6), (4.5, -.25, 1.35), 65), 'printer': ((-1.8, 3.2, 1.6), (-3.5, 5.3, 1.0), 55)}
finish(V0)
