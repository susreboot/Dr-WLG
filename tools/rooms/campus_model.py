"""The campus model in the West Columbia room: table, ground, buildings, trees and glass case.
Footprints, roads and parking areas are traced from the school's 2019 campus map (positions in pixels of that map, drawn 2178 wide); about 1:127."""
import math, random
import numpy as np
import bpy, bmesh
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from mathutils import Vector as V, Matrix
from school import *
import kit
S = .00165                      # metres of model for one pixel of the map
CX, CY = 1195, 742              # the pixel in the middle of the table
W, H = 2060, 1262               # what the table shows, in pixels
PX = lambda x, y: (x - (CX - W / 2), y - (CY - H / 2))

# ---------- the plan ----------
ROADS = [(37, [(572, 1390), (572, 700), (572, 660), (556, 634), (520, 622), (150, 622)]), (30, [(560, 622), (600, 624), (650, 645), (694, 694), (713, 752), (711, 806), (694, 856), (650, 905), (606, 938), (580, 975), (572, 1010)]), (34, [(572, 972), (150, 972)]),
         (35, [(572, 1297), (1700, 1297), (1764, 1306), (1822, 1330), (1900, 1390)]), (35, [(1822, 1330), (1822, 1180), (1820, 900), (1818, 850), (1798, 782), (1752, 730), (1712, 706), (1680, 700), (1660, 660), (1657, 600), (1656, 500), (1650, 440), (1650, 220), (1638, 178), (1596, 152), (710, 152), (650, 170), (622, 214), (621, 320), (640, 344), (672, 326), (684, 298), (668, 262), (628, 222)]),
         (26, [(1660, 455), (1760, 454), (1810, 466), (1850, 505)]), (34, [(1500, 772), (1548, 760), (1610, 728), (1676, 704)]), (24, [(780, 1297), (836, 1250), (884, 1226), (932, 1218), (980, 1226), (1028, 1250), (1086, 1297)]), (20, [(930, 1220), (930, 1290)]),
         (24, [(1160, 1290), (1147, 1230), (1143, 1132)]), (22, [(1370, 1290), (1370, 1204)]), (22, [(1612, 1164), (1800, 1164), (1812, 1190)])]
LOTS = [(759, 722, 1022, 905), (704, 754, 762, 866), (1236, 688, 1505, 861), (1605, 492, 1716, 570), (1810, 498, 1892, 624), (1472, 274, 1640, 304), (1549, 300, 1640, 338), (1084, 1118, 1175, 1143), (1597, 1136, 1650, 1190), (590, 997, 636, 1038)]
WALKS = [(9, q) for q in ([(823, 672), (823, 724)], [(960, 655), (960, 722)], [(1040, 724), (1052, 820), (1090, 900), (1150, 962), (1230, 1006), (1350, 1010), (1440, 1000), (1490, 1006)], [(1140, 735), (1142, 800), (1172, 870), (1210, 905)], [(905, 1021), (980, 1012), (1052, 962), (1090, 900)], [(858, 1104), (930, 1080), (985, 1030), (1000, 1008)], [(1352, 1036), (1350, 1010)], [(1428, 1118), (1480, 1090), (1520, 1080), (1540, 1080)], [(1584, 940), (1560, 905), (1470, 880), (1390, 908)], [(1600, 955), (1668, 950)], [(1444, 655), (1444, 690)], [(1386, 585), (1320, 588), (1262, 612), (1206, 600)], [(1262, 612), (1290, 660), (1290, 690)], [(625, 440), (700, 470), (768, 498)], [(568, 550), (568, 600)], [(690, 540), (740, 620), (756, 630)], [(1444, 512), (1444, 345)], [(1206, 470), (1386, 470), (1444, 470)], [(810, 1060), (760, 1072), (737, 1080)], [(715, 1165), (715, 1230), (770, 1282)], [(1500, 590), (1604, 540)], [(1505, 800), (1560, 838)])]
PLAZA = (1006, 598)
WALKS += [(8, q) for q in ([(892, 636), (930, 622), (972, 606)], [(1040, 606), (1080, 622), (1112, 640)], [(1006, 532), (1006, 566)], [(1006, 632), (1006, 656)], [(850, 548), (900, 556), (975, 582)], [(1112, 548), (1080, 560), (1038, 584)])]
NAMES = [('Gymnasium', 574, 572), ('Educational building G1', 958, 553), ('Educational building G2', 1274, 548), ('Administration', 823, 700), ('Auditorium', 1142, 752), ('Vocational building J', 1444, 674), ('Vocational education', 1446, 366), ('Shop and offices', 1758, 650), ('Warehouse', 1597, 918), ('Cafeteria', 1276, 968), ('Girls’ dorms', 775, 1182), ('Boys’ dorm E', 1278, 1146), ('Boys’ dorms C and D', 1640, 1205), ('Garden', 985, 1186), ('Ropes course', 400, 1222)]
GARDEN = (930, 1128, 1044, 1172); ROPES = (300, 1080, 500, 1205)

def _curve(p, n=10):
    """A smooth line through the points."""
    if len(p) < 3: return p
    q = [p[0], *p, p[-1]]; o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i / n; o.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return o + [p[-1]]
def _line(d, k, p, w, fill, smooth=True):
    q = [tuple(c * k for c in PX(*a)) for a in (_curve(p) if smooth else p)]; d.line(q, fill=fill, width=max(1, int(round(w * k))), joint='curve'); r = w * k / 2
    for x, y in (q[0], q[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
def ground(foot, crowns):
    """Lawn, pine straw, sand, asphalt and concrete seen from straight above, with the soft shade that buildings and trees keep round their feet."""
    k = 2; w, h = W * k, H * k; g = random.Random(3); n = lambda beta, seed, lo=1, hi=1e9: np.asarray(Image.fromarray(noise(2048, beta, seed, lo, hi).astype(np.float32)).resize((w, w), Image.BICUBIC))[:h]
    big, mid, fine, tiny = n(1.5, 3, 2, 30), n(1.0, 4, 20, 200), n(.35, 5, 60), n(.1, 6, 300)
    def mask(draw, blur=0): m = Image.new('L', (w, h)); draw(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(blur)) if blur else m; return np.asarray(m).astype(np.float32) / 255
    mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]; col = lambda c, *t: np.array(c, np.float32)[None, None] * (1 + sum(t))[..., None]; hx = lambda q: [int(q[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    a = col(hx('#6a7544'), .05 * big, .06 * mid, .09 * fine, .06 * tiny); dry = np.clip(.5 + .55 * big + .35 * mid + .2 * fine, 0, 1); a = mix(a, col(hx('#998f62'), .08 * fine, .05 * tiny), dry * .45); sand = np.clip((mid + .8 * big - 1.5) * 1.4, 0, 1); a = mix(a, col(hx('#c2ad84'), .06 * fine), sand * .55)
    straw = np.clip(mask(lambda d: [d.ellipse([c * k for c in (*PX(x - r, y - r), *PX(x + r, y + r))], fill=255) for x, y, r, pine in crowns if pine], 13 * k) * 1.9 + .18 * mid + .10 * fine - .30, 0, 1); a = mix(a, col(hx('#8b6142'), .10 * fine, .09 * tiny, .05 * mid), straw * .85)
    beds = mask(lambda d: [d.rounded_rectangle([c * k for c in (*PX(x0 - 13, y0 - 13), *PX(x1 + 13, y1 + 13))], 8 * k, fill=255) for x0, y0, x1, y1 in foot], 2 * k); a = mix(a, col(hx('#8a5a3c'), .12 * fine, .10 * tiny), np.clip(beds * 1.5 - .3 + .2 * fine, 0, 1) * .8)
    def flat(d): [_line(d, k, p, q, 255) for q, p in ROADS]; [d.rounded_rectangle([c * k for c in (*PX(*r[:2]), *PX(*r[2:]))], 5 * k, fill=255) for r in LOTS]
    verge = mask(flat, 4 * k); a = mix(a, col(hx('#b9a47e'), .08 * fine), np.clip(verge * 1.6, 0, 1) * .55); tar = mask(flat, .7 * k); worn = n(1.2, 9, 4, 120); a = mix(a, col(hx('#6f6e6b'), .05 * worn, .05 * fine, .05 * tiny), tar)
    cracks = mask(lambda d: [_line(d, k, [(x := g.uniform(200, 2150), y := g.uniform(130, 1350)), (x + g.uniform(-40, 40), y + g.uniform(-30, 30)), (x + g.uniform(-70, 70), y + g.uniform(-60, 60))], .7, 255) for _ in range(420)], .5); a = mix(a, col(hx('#3c3b39'), 0 * fine), cracks * tar * .75)
    def pave(d):
        [_line(d, k, p, q, 255) for q, p in WALKS]; x, y = PLAZA; d.ellipse([c * k for c in (*PX(x - 40, y - 40), *PX(x + 40, y + 40))], fill=255); d.rectangle([c * k for c in (*PX(1262, 612 - 5), *PX(1262, 612 + 5))], fill=255)
        for r in ((752, 672, 896, 684), (1062, 646, 1082, 736), (1082, 724, 1210, 736), (768, 533, 790, 545), (1200, 940, 1322, 950)): d.rectangle([c * k for c in (*PX(*r[:2]), *PX(*r[2:]))], fill=255)
    con = mask(pave, .5 * k); a = mix(a, col(hx('#cdc5b4'), .03 * worn, .03 * fine, .03 * tiny), con); x, y = PLAZA; a = mix(a, col(hx('#6d7a3a'), .08 * fine), mask(lambda d: d.ellipse([c * k for c in (*PX(x - 27, y - 27), *PX(x + 27, y + 27))], fill=255), .5 * k))
    soil = mask(lambda d: d.rectangle([c * k for c in (*PX(*GARDEN[:2]), *PX(*GARDEN[2:]))], fill=255), 1.5 * k); a = mix(a, col(hx('#8d7250'), .10 * fine, .08 * tiny), soil)
    def paint(d):
        for x0, y0, x1, y1, rows in ((759, 722, 1022, 905, 3), (1236, 688, 1505, 861, 3)):
            for r in ((y0 + 2, y0 + 24), ((y0 + y1) / 2 - 24, (y0 + y1) / 2 + 24), (y1 - 24, y1 - 2)):
                for i in range(int((x1 - x0 - 14) / 12.6)): _line(d, k, [(x0 + 8 + i * 12.6, r[0]), (x0 + 8 + i * 12.6, r[1])], .8, 255, False)
            _line(d, k, [(x0 + 8, (y0 + y1) / 2), (x1 - 8, (y0 + y1) / 2)], .8, 255, False)
        for p in ([(1660, 640), (1657, 560), (1656, 500), (1650, 440), (1650, 230)], [(1590, 152), (715, 152)], [(1822, 1290), (1822, 1180), (1820, 900)], [(640, 1297), (1700, 1297)], [(572, 1270), (572, 1010)]):
            q = _curve(p); run = 0
            for u, v in zip(q, q[1:]):
                l = math.dist(u, v); t = 0
                while t < l:
                    if int((run + t) / 14) % 2 == 0: f = t / l; _line(d, k, [(u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f)] * 2, 1.0, 255, False)
                    t += .8
                run += l
    a = mix(a, col(hx('#e4dfcc'), .04 * fine), mask(paint) * np.clip(.80 + .15 * worn, .3, .95))
    shade = 1 - .50 * np.clip(mask(lambda d: [d.rectangle([c * k for c in (*PX(x0 - 5, y0 - 5), *PX(x1 + 5, y1 + 5))], fill=255) for x0, y0, x1, y1 in foot], 6 * k) * 1.15, 0, 1); shade *= 1 - .42 * np.clip(mask(lambda d: [d.ellipse([c * k for c in (*PX(x - r * .8, y - r * .8), *PX(x + r * .8, y + r * .8))], fill=255) for x, y, r, p in crowns], 7 * k), 0, 1); a *= shade[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((2048, round(2048 * H / W)), Image.LANCZOS); p = f'{ART}/campus_ground.png'; im.save(p); return p

# ---------- pieces are gathered by material, so that the whole model is a few meshes ----------
class Heap:
    def __init__(s): s.d = {}
    def add(s, m, v, f, smooth=False):
        a = s.d.setdefault((m, smooth), ([], [])); k = len(a[0]); a[0].extend(map(tuple, v)); a[1].extend([[i + k for i in q] for q in f])
    def body(s, m, v, f):
        """A closed body: faces are turned outwards."""
        c = sum((V(p) for p in v), V()) / len(v); s.add(m, v, [q if (V(v[q[1]]) - V(v[q[0]])).cross(V(v[q[2]]) - V(v[q[0]])).dot(sum((V(v[i]) for i in q), V()) / len(q) - c) > 0 else q[::-1] for q in f])
    def flat(s, m, v, n): s.add(m, v, [tuple(range(len(v))) if (V(v[1]) - V(v[0])).cross(V(v[2]) - V(v[0])).dot(V(n)) > 0 else tuple(range(len(v)))[::-1]])
    def done(s, fine={}):
        for (m, sm), (v, f) in s.d.items(): o = obj('model ' + m.name, v, f, m, sm, coll='vx'); boxuv(o); o['fine'] = fine.get(m.name, .05)
HEX = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

def build(tx, ty, TH, LX, LY, m, sheet, labels):
    """tx, ty: middle of the table; TH: its height; LX, LY: size of the glass case; m: materials by name; labels: {name: width in pixels}."""
    Z = TH + .034; P = lambda x, y, z=0.: V((tx + (y - CY) * S, ty + (x - CX) * S, Z + z)); hp = Heap(); g = random.Random(4); foot = []
    brick, roof, gable, dark, white, pave, wood, wire = (m[k] for k in ('brick', 'roof', 'gable', 'pane', 'white', 'pave', 'wood', 'wire'))
    def block(x0, y0, x1, y1, a, b, q): hp.body(q, [P(x, y, z) for z in (a, b) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], HEX)
    def windows(x0, y0, x1, y1, h, base=.006, skip=()):
        """Pairs of narrow windows as on the real buildings, doors here and there."""
        for (ax, ay, bx, by, nx, ny) in ((x0, y0, x1, y0, 0, -1), (x0, y1, x1, y1, 0, 1), (x0, y0, x0, y1, -1, 0), (x1, y0, x1, y1, 1, 0)):
            ln = math.dist((ax, ay), (bx, by)); n = max(1, int(ln / 15)); ux, uy = (bx - ax) / ln, (by - ay) / ln; N = (ny, nx, 0)
            if (nx, ny) in skip: continue
            for i in range(n):
                c = (i + .5) / n * ln
                def pane(u0, u1, a, b, q, off): hp.flat(q, [P(ax + ux * u + nx * off, ay + uy * u + ny * off, z) for u, z in ((u0, a), (u1, a), (u1, b), (u0, b))], N)
                if n > 3 and i == n // 2: pane(c - 3.1, c + 3.1, .0, h * .74, white, .35); pane(c - 2.3, c + 2.3, .001, h * .69, dark, .6); continue
                for s in (-2.7, 2.7): pane(c + s - 1.9, c + s + 1.9, h * .30, h * .80, white, .35); pane(c + s - 1.35, c + s + 1.35, h * .335, h * .775, dark, .6)
    def seams(a, b, c, d, step=.0075):
        """Standing seams on the slope a-b (eave), d-c (ridge)."""
        a, b, c, d = map(V, (a, b, c, d)); ln = (b - a).length; e = (b - a).normalized(); n = e.cross(d - a).normalized(); n = n if n.z > 0 else -n; t0, t1 = (d - a).dot(e) / ln, (c - a).dot(e) / ln; rise = (d - a) - e * (d - a).dot(e)
        for i in range(int(ln / step) + 1):
            t = min(1, i * step / ln); s = 1 if t0 - 1e-6 <= t <= t1 + 1e-6 else (t / t0 if t < t0 else (1 - t) / (1 - t1))
            if s < .05: continue
            p = a + (b - a) * t; q = p + rise * s; w = e * .00045; u = n * .0011; hp.flat(roof, [p - w, p + u, q + u, q - w], n); hp.flat(roof, [p + u, p + w, q + w, q + u], n)
    def lantern(x, y, z, r=8, h=.012, k=.62):
        lo, hi = z - .008, z + h; v = [P(x + sx * r * q, y + sy * r * q, a) for q, a in ((1, lo), (k, hi)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hp.body(roof, v, HEX); block(x - r * k * 1.10, y - r * k * 1.10, x + r * k * 1.10, y + r * k * 1.10, hi - .0006, hi + .0008, roof)
        for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for s in (-.30, .30):
                q = []; [q.append(P(*(lambda f, u: (x + (sx * f if sx else u), y + (sy * f if sy else u)))(r * (1 - (1 - k) * t) + .25, (s + w) * r), lo + (hi - lo) * t)) for w, t in ((-.16, .52), (.16, .52), (.16, .76), (-.16, .76))]; hp.flat(dark, q, (sy, sx, .3))
    def house(x0, y0, x1, y1, h=.024, pitch=.40, over=6, hip=0, top=(), piers=0, metal=None, wins=True, bump=True):
        """Brick walls under a seamed roof. The ridge follows the longer side; hip: 1 slopes the ends too. top: lanterns along the ridge, from 0 to 1. piers: 1 or -1 puts a covered walk on that long side."""
        foot.append((x0, y0, x1, y1)); block(x0, y0, x1, y1, 0, h, metal or brick); R_ = roof if not metal else metal
        if wins: windows(x0, y0, x1, y1, h)
        along = x1 - x0 >= y1 - y0; a, b = ((x1 - x0) / 2, (y1 - y0) / 2) if along else ((y1 - y0) / 2, (x1 - x0) / 2); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; Q = (lambda u, v, z: P(cx + u, cy + v, z)) if along else (lambda u, v, z: P(cx + v, cy + u, z)); A, B = a + over, b + over; t = B * S * pitch; r = A - B * .95 if hip else A; e = .0024
        up = (0, 0, 1); E = [Q(-A, -B, h), Q(A, -B, h), Q(A, B, h), Q(-A, B, h)]; F = [p + V((0, 0, e)) for p in E]; T = [Q(-r, 0, h + t + e), Q(r, 0, h + t + e)]
        hp.flat(R_, [F[0], F[1], T[1], T[0]], up); hp.flat(R_, [F[3], F[2], T[1], T[0]], up); hp.flat(R_, [F[0], F[3], T[0]], (T[0] - T[1]) + V((0, 0, .001))); hp.flat(R_, [F[1], F[2], T[1]], (T[1] - T[0]) + V((0, 0, .001))); hp.flat(white, E, (0, 0, -1))
        for i in range(4): c = E[i] + E[(i + 1) % 4]; hp.flat(R_, [E[i], E[(i + 1) % 4], F[(i + 1) % 4], F[i]], c / 2 - (E[0] + E[2]) / 2)
        if bump: seams(F[0], F[1], T[1], T[0]); seams(F[3], F[2], T[1], T[0])
        if hip and bump: seams(F[0], F[3], T[0], T[0]); seams(F[1], F[2], T[1], T[1])
        if not hip:   # the pale gable under its green edge
            for s in (-1, 1): n = Q(s, 0, 0) - Q(0, 0, 0); hp.flat(gable if not metal else metal, [Q(s * (A + .35), -B * .86, h + e + t * .02), Q(s * (A + .35), B * .86, h + e + t * .02), Q(s * (A + .35), 0, h + e + t * .86)], n)
        for q in top: u = -A + 2 * A * q; p = Q(u, 0, 0); lantern((p.y - ty) / S + CX, (p.x - tx) / S + CY, h + t + e)
        if piers:
            n = int(2 * a / 22)
            for i in range(n + 1): u = -a + 2 * a * i / n; p = Q(u, piers * (b + over - 2.2), 0); px, py = (p.y - ty) / S + CX, (p.x - tx) / S + CY; block(px - 1.4, py - 1.4, px + 1.4, py + 1.4, 0, h, brick)
        return h + t + e
    # buildings, in the letters of the map
    house(518, 402, 620, 502, .050, .30, 4, top=(), wins=False); house(622, 402, 667, 502, .026, .22, 4, wins=True, top=()); house(531, 506, 626, 547, .026, .30, 5)                         # L gymnasium
    house(772, 466, 1152, 531, .024, top=(.045, .62), piers=1); house(1118, 398, 1190, 634, .0242, top=(.05, .77)); house(796, 520, 848, 580, .0238, over=4)                           # G1, G2
    house(760, 592, 888, 668, .026, .52, 6, hip=1, top=(.24, .76), piers=1); house(894, 657, 1068, 664, .016, .3, 3, wins=False)                                                       # F and its covered walk
    house(1084, 660, 1202, 720, .034, .40, 6, top=(.10, .90)); block(1070, 655, 1084, 734, .017, .0195, roof); block(1084, 726, 1130, 736, .017, .0195, roof); [block(x - 1.2, y - 1.2, x + 1.2, y + 1.2, 0, .017, brick) for x, y in ((1072, 657), (1072, 695), (1072, 732), (1100, 734), (1128, 734))]   # H
    house(1390, 517, 1498, 569, .024, .30, 4, top=(.5,)); house(1390, 611, 1498, 654, .024, .34, 4, top=(.5,)); house(1390, 566, 1420, 614, .0235, .34, 3); house(1468, 566, 1498, 614, .0235, .34, 3)   # J round its court
    house(1352, 312, 1540, 342, .022, .16, 2, metal=m['metal'], bump=False); house(1411, 283, 1461, 306, .018, .2, 2, metal=m['metal'], bump=False, wins=False)                       # vocational education
    house(1728, 522, 1780, 628, .026, .30, 4); house(1785, 565, 1806, 594, .018, .2, 2, wins=False); house(1564, 817, 1630, 898, .034, .26, 2, metal=m['metal'], bump=False, wins=False)   # K, warehouse
    house(1207, 879, 1322, 940, .026, .40, 6, piers=1); house(1326, 877, 1384, 935, .026, .42, 5, hip=1); lantern(1355, 906, .048, 17, .014, .70); house(1372, 932, 1402, 964, .022, .4, 3, hip=1)      # N
    def dorm(hx0, hy0, hx1, hy1, wx0, wy0, wx1, wy1, pav, link, w=1, pw=1):
        head = (hx1 - hx0) >= (hy1 - hy0); house(hx0, hy0, hx1, hy1, .0242, top=(.12, .5, .88), piers=pw); house(wx0, wy0, wx1, wy1, .024, top=(.12 if w > 0 else .88,), piers=1)
        for x0, y0, x1, y1 in (((hx0 - 2, hy0 - 6, hx0 + 18, hy1 + 6), (hx1 - 18, hy0 - 6, hx1 + 2, hy1 + 6)) if head else ((hx0 - 6, hy0 - 2, hx1 + 6, hy0 + 18), (hx0 - 6, hy1 - 18, hx1 + 6, hy1 + 2))): block(x0, y0, x1, y1, 0, .0238, brick)
        house(*pav, .021, .42, 4, hip=1); house(*link, .017, .3, 2, wins=False, bump=False)
    dorm(814, 943, 852, 1058, 690, 981, 830, 1018, (876, 1008, 905, 1033), (854, 1016, 878, 1025), 1)         # A
    dorm(697, 1044, 735, 1160, 718, 1085, 852, 1122, (664, 1060, 688, 1082), (686, 1067, 700, 1075), -1)      # B
    dorm(1334, 1040, 1373, 1158, 1207, 1077, 1350, 1118, (1393, 1105, 1425, 1132), (1375, 1113, 1395, 1122), 1)   # E
    dorm(1492, 987, 1625, 1026, 1540, 1010, 1580, 1135, (1568, 943, 1599, 967), (1579, 966, 1588, 988), -1)   # C
    dorm(1614, 1089, 1738, 1131, 1664, 993, 1704, 1105, (1670, 936, 1696, 966), (1678, 965, 1688, 994), 1)    # D
    house(1017, 1102, 1073, 1132, .020, .3, 3, wins=False)
    # flagpoles before the administration building, a round bed in the court
    for i, (x, y, k) in enumerate(((906, 700, 'us'), (922, 700, 'sc'))):
        for r, a, b in ((.0011, 0, .078), (.0030, 0, .002), (.0018, .078, .0805)): v = [P(x, y) + V((r * math.cos(q * math.tau / 6), r * math.sin(q * math.tau / 6), z)) for z in (a, b) for q in range(6)]; hp.body(white, v, [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)] + [tuple(range(6)), tuple(range(6, 12))])
        v, f, uv, N = [], [], [], 8
        for j in range(N + 1): t = j / N; p = P(x, y, .0745 - i * .004) + V((.0026 * math.sin(t * 7 + i) * t ** .5, .0012 + t * .025, -.004 * t * t)); v += [p - V((0, 0, .0145)), p]
        for j in range(N): f.append((2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1)); uv += [sheet.uv(k, a, b) for a, b in ((j / N, 0), ((j + 1) / N, 0), ((j + 1) / N, 1), (j / N, 1))]
        o = obj('flag', v + [tuple(V(q) - V((.0003, 0, 0))) for q in v], f + [tuple(q + len(v) for q in c)[::-1] for c in f], sheet.mat, True, uv + [q for c in range(N) for q in uv[c * 4:c * 4 + 4][::-1]], 'vx')
    # cars and the white school bus
    paint = [m[k] for k in ('white', 'red', 'blue', 'silver', 'wire', 'tan')]
    def car(x, y, a, q, L_=27, wd=10.5, kind=0):
        """Seen from the side: bonnet, screens and boot as one outline; the glass is a second, narrower body."""
        c_, s_ = math.cos(a), math.sin(a); at = lambda u, v, z: P(x + u * c_ - v * s_, y + u * s_ + v * c_, z); l, w = L_ / 2, wd / 2
        def shell(o, w0, w1, mm): n = len(o); v = [at(u, s * (w0 + (w1 - w0) * (z - o[0][1]) / max(1e-6, max(p[1] for p in o) - o[0][1])), z) for s in (-1, 1) for u, z in o]; hp.body(mm, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))])
        if kind == 2: shell([(-l, .003), (l, .003), (l, .012), (l * .80, .013), (l * .74, .0225), (-l, .0225)], w, w * .94, q); [hp.flat(dark, [at(-l * .92 + i * 5.6 + du, s * (w * 1.0 + .15), z) for du, z in ((0, .0125), (4.6, .0125), (4.6, .0185), (0, .0185))], P(-s * s_, s * c_) - P(0, 0)) for s in (-1, 1) for i in range(8)]; hp.flat(dark, [at(l * .82 + .2, v, z) for v, z in ((-w * .8, .0135), (w * .8, .0135), (w * .75, .020), (-w * .75, .020))], P(c_, s_) - P(0, 0))
        else:
            tall = .0025 * kind; shell([(-l, .0022), (l, .0022), (l, .0062), (l * .93, .0074), (l * .30, .0082), (-l * .82, .0084), (-l, .0076)], w, w * .93, q)
            shell([(-l * (.70 if not kind else .92), .0080), (l * .36, .0080), (l * .06, .0118 + tall), (-l * (.42 if not kind else .84), .0119 + tall)], w * .90, w * .74, dark); shell([(-l * (.44 if not kind else .85), .0117 + tall), (l * .08, .0116 + tall), (l * .06, .0123 + tall), (-l * (.42 if not kind else .84), .0124 + tall)], w * .76, w * .72, q)
        for u in (-l * .62, l * .62):
            for s in (-1, 1): v = [at(u + 2.6 * math.cos(j * math.tau / 8), s * (w - .9) + e, .0025 + 2.6 * S * .62 * math.sin(j * math.tau / 8) + .0002) for e in (-1, 1.1) for j in range(8)]; hp.body(wire, v, [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)] + [tuple(range(8)), tuple(range(8, 16))])
    for x0, y0, x1, y1, n in ((759, 722, 1022, 905, 19), (1236, 688, 1505, 861, 15)):
        spots = [(x0 + 14.3 + i * 12.6, y) for i in range(int((x1 - x0 - 26) / 12.6)) for y in (y0 + 14, (y0 + y1) / 2 - 14, (y0 + y1) / 2 + 14, y1 - 14)]; g.shuffle(spots)
        for x, y in spots[:n]: car(x + g.uniform(-.7, .7), y + g.uniform(-1.5, 1.5), g.choice((-1, 1)) * math.pi / 2 + g.gauss(0, .02), paint[g.randrange(6)], 26, 9.6, g.choice((0, 0, 1)))
    for x, y, a, c in ((1640, 520, 0, 3), (1640, 546, math.pi, 0), (1850, 560, 1.6, 4), (1590, 288, 0, 2), (612, 1012, 1.57, 1), (572 + 8, 1130, -1.57, 5), (1300, 1289, math.pi, 1), (1828, 1010, 1.57, 3), (1120, 144, math.pi, 2)): car(x, y, a, paint[c], 26, 9.6, int(c > 2))
    car(738, 828, math.pi / 2 + .04, white, 47, 13.5, 2)
    # raised beds and rows in the garden
    x0, y0, x1, y1 = GARDEN; green = []
    for i in range(4):
        for j in range(2):
            a, b = x0 + 8 + i * 27, y0 + 5 + j * 20; block(a, b, a + 20, b + 13, 0, .0035, wood); block(a + 1.2, b + 1.2, a + 18.8, b + 11.8, .0030, .0038, m['soil'])
            for u in range(6 if (i + j) % 3 else 4):
                for v in (3.6, 9.4): green.append((*P(a + 2.6 + u * (3 if (i + j) % 3 else 4.6), b + v, .0048), g.uniform(.0016, .0030) * (1 + .5 * ((i * 3 + j) % 2)), .9 + .7 * ((i + j) % 2)))
    def rod(a, b, r, q, n=5):
        a, b = V(a), V(b); d = (b - a).normalized(); e = d.cross(V((.3, .5, .81))).normalized(); f = d.cross(e); v = [p + (e * math.cos(i * math.tau / n) + f * math.sin(i * math.tau / n)) * r for p in (a, b) for i in range(n)]; hp.body(q, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))])
    # the ropes course: poles, cables, platforms, a cargo net, a log to walk on
    X0, Y0, X1, Y1 = ROPES; pole = [(X0 + 18, Y1 - 28, .092), (X0 + 62, Y1 - 24, .098), (X0 + 112, Y1 - 32, .092), (X0 + 160, Y1 - 24, .098), (X0 + 132, Y0 + 40, .092), (X0 + 72, Y0 + 36, .098)]; tp = lambda i, z: P(*pole[i][:2], z)
    for x, y, h in pole:
        rod(P(x, y), P(x, y, h), .0016, wood, 6); block(x - 4.5, y - 4.5, x + 4.5, y + 4.5, .056, .0572, wood)
        for sx, sy in ((1, .5), (-1, .4)): rod(P(x, y, h - .004), P(x + sx * 17, y + sy * 14), .00022, wire, 3)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)):
        for z in (.0580, .0730): p, q = tp(a, z), tp(b, z); c = (p + q) / 2 - V((0, 0, .0022)); rod(p, c, .0004, wire, 4); rod(c, q, .0004, wire, 4)
    for i in range(9): t = (i + .5) / 9; p = tp(1, .0580).lerp(tp(2, .0580), t); rod(p - V((.0040, 0, .0012)), p + V((.0040, 0, -.0012)), .0011, wood, 4)
    rod(tp(3, .0590), tp(4, .0590), .0017, wood, 6)
    for i in range(9): t = i / 8; p, q = tp(0, .072).lerp(tp(1, .072), t), tp(0, .008).lerp(tp(1, .008), t); rod(p, q, .00033, white, 3)
    for j in range(9): z = .008 + j * .008; rod(tp(0, z), tp(1, z), .00033, white, 3)
    for i in range(5): t = .15 + i * .17; p = tp(5, .058).lerp(tp(0, .058), t); rod(p, p - V((0, 0, .020)), .0003, white, 3); q = p - V((0, 0, .0245)); v = [q + V((.0045 * math.cos(a), .0045 * math.sin(a), z)) for z in (0, .0035) for a in [k * math.tau / 8 for k in range(8)]]; hp.body(wire, v, [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)] + [tuple(range(8)), tuple(range(8, 16))])
    # benches and picnic tables near the dormitories
    for x, y in ((1000, 962), (1130, 1000), (1446, 1050), (900, 1064), (1420, 960)): block(x - 5, y - 2.4, x + 5, y + 2.4, .0052, .0060, wood); block(x - 5, y - 5.4, x + 5, y - 3.8, .0030, .0036, wood); block(x - 5, y + 3.8, x + 5, y + 5.4, .0030, .0036, wood); [block(x + s - .6, y - 4.6, x + s + .6, y + 4.6, 0, .0052, wood) for s in (-3.6, 3.6)]
    # ---------- trees ----------
    busy = Image.new('L', (W, H)); d = ImageDraw.Draw(busy); [d.rectangle([*PX(a - 17, b - 17), *PX(c + 17, e + 17)], fill=255) for a, b, c, e in foot]; [_line(d, 1, p, q + 22, 255) for q, p in ROADS]; [d.rectangle([*PX(a - 9, b - 9), *PX(c + 9, e + 9)], fill=255) for a, b, c, e in LOTS + [GARDEN]]; [_line(d, 1, p, q + 13, 255) for q, p in WALKS]; d.ellipse([*PX(PLAZA[0] - 50, PLAZA[1] - 50), *PX(PLAZA[0] + 50, PLAZA[1] + 50)], fill=255); d.rectangle([*PX(ROPES[0] - 6, ROPES[1] - 2), *PX(ROPES[2] + 6, ROPES[3] + 30)], fill=255)
    for n_, x, y in NAMES: r = labels[n_] / 64 * .044 / S / 2; d.rectangle([*PX(x - r - 6, y - 24), *PX(x + r + 6, y + 100)], fill=255)
    busy = busy.load(); seen = []; trees = []
    def put(x, y, kind, s, gap):
        u, v = PX(x, y)
        if not (14 < u < W - 14 and 14 < v < H - 14) or busy[int(u), int(v)] or any((x - a) ** 2 + (y - b) ** 2 < gap * gap for a, b in seen): return
        seen.append((x, y)); trees.append((x, y, kind, s))
    woods = [(165, 125, 520, 590, 62), (165, 650, 535, 940, 66), (165, 1000, 535, 1275, 70), (165, 1320, 535, 1372, 90), (700, 185, 1330, 372, 64), (1680, 125, 2225, 430, 54), (1905, 440, 2225, 1372, 54), (640, 115, 1700, 132, 50), (1850, 650, 1905, 1300, 54)]
    for x0, y0, x1, y1, gap in woods:
        for _ in range(int((x1 - x0) * (y1 - y0) / gap ** 2 * 6)): put(g.uniform(x0, x1), g.uniform(y0, y1), g.randrange(4) if g.random() < .88 else 4 + g.randrange(2), g.uniform(.82, 1.16), gap)
    for x, y, k, s in ((640, 700, 1, .9), (622, 770, 0, 1.0), (652, 800, 2, .92), (625, 850, 5, 1.1), (690, 610, 4, 1.0), (700, 560, 6, 1), (735, 1010, 6, 1), (900, 940, 0, .95), (940, 960, 2, .9), (1090, 1060, 4, 1.1), (1130, 1070, 1, .95), (1180, 830, 5, .9), (1108, 820, 0, .9), (1170, 1190, 0, .9), (1240, 1200, 2, .85), (1440, 1180, 1, .9), (1490, 1230, 0, .85), (1560, 1250, 2, .85), (1290, 540, 4, 1.05), (1330, 480, 0, 1), (1300, 420, 2, 1), (1560, 480, 5, 1), (1570, 640, 0, .95), (1545, 560, 1, .95), (1480, 420, 0, 1), (900, 420, 2, 1), (1000, 415, 1, .95), (1070, 380, 0, 1), (820, 410, 4, 1), (720, 400, 0, 1), (1740, 850, 1, 1), (1700, 800, 0, .95), (1760, 930, 2, .95), (1690, 880, 4, 1), (1460, 960, 6, 1), (1190, 1010, 6, 1), (860, 1190, 1, .9), (900, 1250, 6, .9), (960, 1252, 6, .9), (640, 1210, 0, .9), (680, 1240, 2, .85), (800, 1220, 5, .85), (965, 900, 6, .9), (1230, 760, 6, .9), (1055, 760, 6, .8), (1600, 720, 0, .9), (1560, 690, 2, .9), (1780, 1080, 0, .95), (1775, 1150, 1, .9), (1430, 1250, 0, .82), (1250, 1255, 1, .8), (1050, 1230, 2, .85)): put(x, y, k, s, 30)
    for _ in range(26): put(g.uniform(560, 1800), g.uniform(1336, 1360), 6, g.uniform(.6, .8), 95)   # low ones only along the edge where people stand
    def flakes(blobs, seed, per, size, core=1):
        """Clump foliage: a dark core and a skin of torn flakes, the way modelmakers glue it."""
        q = random.Random(seed); v, f = [], []; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); cv, cf = [p.co.copy() for p in bm.verts], [[c.index for c in p.verts] for p in bm.faces]; bm.free()
        for x, y, z, r, fl in blobs:
            if core: k = len(v); v += [(x + p.x * r * .62 * q.uniform(.6, 1.15), y + p.y * r * .62 * q.uniform(.6, 1.15), z + p.z * r * fl * .62 * q.uniform(.7, 1.1)) for p in cv]; f += [[c + k for c in t] for t in cf]
            for _ in range(per): e = V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(.12, 1))).normalized(); c = V((x, y, z)) + V((e.x, e.y, e.z * fl)) * r * q.uniform(.55, 1.06); a = e.cross(V((q.random(), q.random(), q.random() + .1))).normalized(); t = e.cross(a); s_ = size * q.uniform(.7, 1.4); tip = e * s_ * .5; k = len(v); v += [c - a * s_ - tip * .4, c + a * s_ * q.uniform(.5, 1) - tip * .4, c + t * s_ + tip]; f.append([k, k + 1, k + 2])
        return v, f
    K = []; pine, leaf, bloom = m['pine'], m['leaf'], m['bloom']
    for i in range(4):   # loblolly pines: bare trunk, open layered crown
        q = random.Random(20 + i); h = (.165, .148, .180, .156)[i]; bl = [(.014 * math.cos(j * 2.4 + i) * (1.15 - j / 6), .014 * math.sin(j * 2.4 + i) * (1.15 - j / 6), h * (.62 + .070 * j), .0215 * (1 - .10 * j) * q.uniform(.85, 1.2), .50) for j in range(6)]; K.append((pine, flakes(bl, 30 + i, 13, .0041), .0021, h * .95, 17))
    for i in range(2):   # broad-leaved: magnolia and oak
        q = random.Random(40 + i); h = (.056, .066)[i]; bl = [(.019 * math.cos(j * 1.26 + i), .019 * math.sin(j * 1.26 + i), h * q.uniform(.78, 1.05), .0205 * q.uniform(.85, 1.15), .85) for j in range(5)] + [(0, 0, h * 1.32, .022, .85)]; K.append((leaf, flakes(bl, 50 + i, 32, .0040), .0026, h, 22))
    K.append((bloom, flakes([(.007 * math.cos(j * 1.6), .007 * math.sin(j * 1.6), .030 + .004 * (j % 2), .0085, 1.1) for j in range(4)], 70, 16, .0032), .0011, .030, 9))   # small ornamental trees
    shrub = [flakes([(0, 0, .0052, .0066, .85)], 60 + i, 14, .0024) for i in range(3)]
    def plant(q, vf, p, s, a): c_, s_ = math.cos(a), math.sin(a); hp.add(q, [(p.x + (x * c_ - y * s_) * s, p.y + (x * s_ + y * c_) * s, p.z + z * s) for x, y, z in vf[0]], vf[1], True)
    crowns = []
    for x, y, k, s in trees:
        q, vf, r, h, spread = K[k]; p = P(x, y); plant(q, vf, p, s, g.random() * 6.28); n = 5; v = [p + V((r * s * w * math.cos(a), r * s * w * math.sin(a), 0)) + V((0, 0, z * s)) for z, w in ((-.001, 1.5), (h * .12, 1), (h, .45)) for a in [i * math.tau / n for i in range(n)]]; hp.add(m['bark'], v, [(i + n * j, (i + 1) % n + n * j, n + (i + 1) % n + n * j, n + i + n * j) for j in (0, 1) for i in range(n)], True); crowns.append((x, y, spread * s, k < 4))
    for x0, y0, x1, y1 in foot[:4] + foot[6:9]:   # clipped box along the fronts, as in the photograph on the wall
        for i in range(int((x1 - x0) / 13)):
            x = x0 + 7 + i * 13; u, v = PX(x, y1 + 9)
            if abs(x - (x0 + x1) / 2) > 12 and g.random() < .85: plant(leaf, shrub[i % 3], P(x, y1 + 11), g.uniform(.75, 1.0), i)
    for x, y in [(PLAZA[0] + 17 * math.cos(a), PLAZA[1] + 17 * math.sin(a)) for a in [i * math.tau / 9 for i in range(9)]] + [(806, 706), (840, 706), (800, 716), (846, 716)] + [(x + dx, y + 8) for x, y in ((690, 1122), (740, 1130), (800, 1130), (1240, 1126), (1310, 1126), (1380, 1160)) for dx in (0, 11, 22)]: plant(leaf, shrub[g.randrange(3)], P(x, y), g.uniform(.6, .95), x)
    plant(bloom, shrub[0], P(*PLAZA), 1.3, 0); plant(leaf, flakes([(x - P(0, 0).x, y - P(0, 0).y, z - Z, r, t) for x, y, z, r, t in green], 9, 7, .0014), P(0, 0), 1, 0)
    # ---------- ground, edge, names ----------
    p = ground(foot, crowns); mt = mat('model ground', files={'d': p}, size=1, rough=.93, res=2048); x0, x1, y0, y1 = tx - H * S / 2, tx + H * S / 2, ty - W * S / 2, ty + W * S / 2; n = 24
    v = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, Z) for j in range(n + 1) for i in range(n + 1)]; f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; o = obj('model ground', v, f, mt, False, [((v[q][1] - y0) / (y1 - y0), 1 - (v[q][0] - x0) / (x1 - x0)) for c in f for q in c], 'vx'); o['fine'] = .075
    hp.done({'model foliage': 1, 'model pine foliage': 1, 'model blossom': 1, 'bark dark': 1, 'model walls': .06, 'model roof': .06, 'dark rubber': 1, 'model window': 1, 'white enamel': 1, 'oak': 1, 'aluminium': 1, 'extinguisher red': 1, 'door paint': 1, 'convector enamel': .1, 'precast sill': .1})
    for name, x, y in NAMES:
        lx = labels[name] / 64 * .044; p = P(x, y); a = math.atan2(1, .85); c = p + V((0, 0, .024)); q = printed(sheet, name, c + V((.0014, 0, .0012)), V((1, 0, .85)), lx, .044); q['fine'] = .5; b = box((-.0012, -lx / 2 - .001, -.023), (0, lx / 2 + .001, .023), m['silver'], 0); b['fine'] = .5; b.matrix_basis = Matrix.Translation(c) @ Matrix.Rotation(-(math.pi / 2 - a), 4, 'Y')
        for s in (-.36, .36): r_ = box((-.0009, -.0009, 0), (.0009, .0009, .022), m['silver'], 0); r_['fine'] = 1; move(r_, p + V((-.004, s * lx, 0)))
    return (x0, x1, y0, y1), len(trees)
