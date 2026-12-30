"""Builds a room in Blender at real size, lights it with Cycles, bakes the light and exports it for the browser.
Run a room script with a Python that has bpy:  python tools/rooms/laurens.py [preview|bake] [samples]
Blender axes: x right, y forward (from the entry door to the far door), z up. Origin = centre of the floor.
Scanned materials, skies and furniture are CC0 from polyhaven.com and are cached in $ROOM_CACHE."""
import bpy, bmesh, json, math, os, random, subprocess, sys, urllib.request
import numpy as np
from mathutils import Vector as V, Matrix, Euler
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.environ.get('ROOM_CACHE', '/tmp/room-cache')
TEX = f'{ROOT}/assets/textures'
R = random.Random(7)
DOOR_W, DOOR_H, WALL = 1.2, 2.3, .15
room = {}      # what goes to room.json
MATS = {}      # name -> (settings for json, uv size in metres, grain)

# ---------- downloads ----------
def _get(url, path):
    if not os.path.exists(path) or not os.path.getsize(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        q = urllib.request.Request(url, headers={'User-Agent': 'MuseumBuilder/1.0'})
        with urllib.request.urlopen(q, timeout=90) as r, open(path + f'.{os.getpid()}', 'wb') as f: f.write(r.read())
        os.replace(path + f'.{os.getpid()}', path)
    return path
def _files(name): return json.load(open(_get(f'https://api.polyhaven.com/files/{name}', f'{CACHE}/ph/{name}/files.json')))
def _webp(src, out, size, q=82):
    dst = f'{TEX}/{out}.webp'
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        os.makedirs(TEX, exist_ok=True); im = Image.open(src).convert('RGB')
        if max(im.size) > size: im.thumbnail((size, size), Image.LANCZOS)
        im.save(dst + f'.{os.getpid()}', 'WEBP', quality=q, method=5); os.replace(dst + f'.{os.getpid()}', dst)
    return dst

# ---------- scene ----------
def start(id_, w, l, h, ceiling='flat', **more):
    """Empty scene and room record. more: ambience, flame, stand, exposure"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 6; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 12
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 6; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('ROOM_THREADS', 4))
    room.clear(); MATS.clear(); R.seed(id_)
    room.update(id=id_, half=w / 2, tall=h, len=l, flame=False, exposure=1, ceiling=ceiling, flames=[], windows=[], sun=None, anchors={}, solids=[], stand={'p': [0, l / 2 - 1], 'yaw': 0}, ambience=id_, materials={}); room.update(more)
    s.world = bpy.data.worlds.new('w'); return room
def three(p): return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]

# ---------- materials ----------
def mat(name, tex=None, size=1.0, color=(1, 1, 1), rough=1.0, metal=0.0, nscale=1.0, grain='v', res=1024, files=None, glass=False, emissive=None, double=False, alpha=None, maps=None, thin=0):
    """tex: Poly Haven texture id. size: metres one repeat covers. grain: direction of the wood grain in the picture ('u' or 'v').
    files: own pictures instead, as dict d/n/r -> path. rough multiplies the scanned roughness, or is the value when there is no scan. thin: 0..1, how much light comes through cloth, shades and leaves."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    if tex:
        f = _files(tex); k = '2k' if res > 1024 else '1k'; src = {}
        for m, keys in (('d', ('Diffuse', 'diffuse', 'col', 'coll1', 'col1', 'col_01', 'coll_01')), ('n', ('nor_gl',)), ('r', ('arm',))):
            hit = next((x for x in keys if x in f), None)
            if hit: u = f[hit][k]['jpg']['url']; src[m] = _get(u, f'{CACHE}/ph/{tex}/{os.path.basename(u)}')
        files = {m: _webp(p, f'{tex}_{res // 1024}k_{m}', res, 86 if m == 'n' else 80) for m, p in src.items()}
    elif maps: files = maps
    elif files: files = {m: _webp(p, f'{room["id"]}-{name}_{m}'.replace(' ', '-'), res, 86) for m, p in files.items()}   # drawn pictures belong to one room
    files = files or {}
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k: t.nodes.new(k); L = t.links.new
    out, b = N('ShaderNodeOutputMaterial'), N('ShaderNodeBsdfPrincipled')
    uv = N('ShaderNodeUVMap'); uv.uv_map = 'uv'
    def pic(p, data):
        i = N('ShaderNodeTexImage'); i.image = bpy.data.images.load(p, check_existing=True); i.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L(uv.outputs[0], i.inputs[0]); return i
    if 'd' in files:
        i, x = pic(files['d'], False), N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(i.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*color, 1); L(x.outputs[2], b.inputs['Base Color'])
        if alpha: L(i.outputs[1], b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value = (*color, 1)
    if 'r' in files:
        i, sp, mu = pic(files['r'], True), N('ShaderNodeSeparateColor'), N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = rough; mu.use_clamp = True; L(i.outputs[0], sp.inputs[0]); L(sp.outputs[1], mu.inputs[0]); L(mu.outputs[0], b.inputs['Roughness'])
        if metal: L(sp.outputs[2], b.inputs['Metallic'])
    else: b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if 'n' in files: i, nm = pic(files['n'], True), N('ShaderNodeNormalMap'); nm.uv_map = 'uv'; nm.inputs[0].default_value = nscale; L(i.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
    if emissive: b.inputs['Emission Color'].default_value = (*emissive, 1); b.inputs['Emission Strength'].default_value = 1
    if glass:  # light passes, the browser draws the reflection
        tr, gl, mx, fr = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'); gl.inputs['Roughness'].default_value = .02; tr.inputs[0].default_value = (*color, 1); L(fr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    elif thin:
        tl, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); mx.inputs[0].default_value = thin / (1 + thin); L(b.outputs[0], mx.inputs[1]); L(tl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); s0 = b.inputs['Base Color']
        if s0.links: L(s0.links[0].from_socket, tl.inputs[0])
        else: tl.inputs[0].default_value = (*color, 1)
    else: L(b.outputs[0], out.inputs[0])
    j = {k: os.path.basename(p) for k, p in files.items()}; j.update(color=[round(c, 4) for c in color], rough=rough, metal=metal, normalScale=nscale)
    if glass: j['glass'] = True
    if emissive: j['emissive'] = list(emissive)
    if double: j['double'] = True
    if alpha: j['alphaTest'] = alpha
    if thin: j['double'] = True; m['thin'] = thin
    room['materials'][name] = j; MATS[name] = (size, grain); return m

# ---------- geometry ----------
def obj(name, verts, faces, material, smooth=False, uvs=None, coll='lm'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if material: me.materials.append(material)
    if uvs: l = me.uv_layers.new(name='uv'); [setattr(l.data[i], 'uv', uvs[i]) for i in range(len(uvs))]
    if smooth: me.shade_smooth()
    o['bake'] = coll; return o
def boxuv(o, along=None, shift=None):
    """Metric box mapping. along: world axis (0,1,2) that the wood grain follows; default: the longest side of the piece."""
    me = o.data; size, grain = MATS.get(me.materials[0].name, (1, 'v')); M = o.matrix_basis
    P = [M @ v.co for v in me.vertices]; ext = [max(p[k] for p in P) - min(p[k] for p in P) for k in range(3)]
    if along is None: along = ext.index(max(ext))
    sh = shift if shift is not None else (R.random() * 3, R.random() * 3); l = me.uv_layers.get('uv') or me.uv_layers.new(name='uv'); NM = M.to_3x3()
    for f in me.polygons:
        n = NM @ f.normal; k = max(range(3), key=lambda q: abs(n[q])); a, b = [q for q in range(3) if q != k]
        g, c = (along, b if along == a else a) if along != k else (b, a)   # g: grain direction, c: across
        for li in f.loop_indices:
            p = P[me.loops[li].vertex_index]; s, t = p[g] / size + sh[0], p[c] / size + sh[1]; l.data[li].uv = (t, s) if grain == 'v' else (s, t)
    return o
def bevel(o, w=.004, seg=2):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.harden_normals = True; return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def box(lo, hi, material, b=.004, along=None, coll='vx', shift=None):
    """A board or block between two corners, edges softened by b."""
    (x, y, z), (X, Y, Z) = lo, hi; v = [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z), (x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)]
    o = obj('box', v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], material, coll=coll)
    if b: bevel(o, min(b, .45 * min(X - x, Y - y, Z - z))); apply(o); o.data.shade_smooth(); o['bake'] = coll
    return boxuv(o, along, shift)
def sweep(path, profile, material, up=(0, 0, 1), closed=False, side=1, coll='vx'):
    """Run a moulding profile [(out, up), ...] along a path with mitred corners. out points to the left of travel when side=1."""
    P = [V(p) for p in path]; up = V(up); n = len(P); D = [(P[(i + 1) % n] - P[i]).normalized() for i in range(n if closed else n - 1)]; S = [up.cross(d).normalized() * side for d in D]; verts, uv = [], []; size, grain = MATS[material.name]
    for i in range(n):
        a, b = (S[i - 1], S[i % len(S)]) if closed else (S[max(0, i - 1)], S[min(len(S) - 1, i)]); m = (a + b) / (1 + a.dot(b)); verts += [P[i] + m * q[0] + up * q[1] for q in profile]
    k = len(profile); lens = [0]; [lens.append(lens[-1] + (V(profile[j + 1]) - V(profile[j])).length) for j in range(k - 1)]; faces = []; run = R.random() * 3; o0 = R.random() * 3
    for i in range(len(D)):
        j2 = (i + 1) % n; ln = (P[j2] - P[i]).length
        for j in range(k - 1):
            q = [i * k + j, j2 * k + j, j2 * k + j + 1, i * k + j + 1]; t = [(run, lens[j]), (run + ln, lens[j]), (run + ln, lens[j + 1]), (run, lens[j + 1])]
            if side < 0: q.reverse(); t.reverse()
            faces.append(q); uv += [((o0 + c) / size, r / size) if grain == 'v' else ((o0 + c) / size, r / size)[::-1] for r, c in t]   # the grain runs along the moulding
        run += ln + .37
    # turn the surface outwards: away from the wall if the profile climbs it, otherwise away from what it lies on
    ds, du = profile[-1][0] - profile[0][0], profile[-1][1] - profile[0][1]; tot = V((0, 0, 0))
    for q in faces[:k - 1]: a, b, c, d = (V(verts[i]) for i in q); tot += (c - a).cross(d - b)
    if tot.dot(S[0] if abs(du) > .3 * abs(ds) else up) < 0: faces = [f[::-1] for f in faces]; uv = [uv[i + 3 - j] for i in range(0, len(uv), 4) for j in range(4)]
    o = obj('sweep', verts, faces, material, True, uv, coll); o.data.set_sharp_from_angle(angle=math.radians(38)); return o
def lathe(profile, material, at=(0, 0, 0), seg=40, coll='vx'):
    """Turned piece from [(radius, height), ...]."""
    v, f, uv = [], [], []; k = len(profile); size = MATS[material.name][0]
    for i in range(seg + 1): a = i / seg * math.tau; v += [(at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + z) for r, z in profile]
    ln = [0]; [ln.append(ln[-1] + math.dist(profile[j], profile[j + 1])) for j in range(k - 1)]
    rm = max(r for r, _ in profile) * math.tau
    for i in range(seg):
        for j in range(k - 1): f.append((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1)); uv += [(i / seg * rm / size, ln[j] / size), ((i + 1) / seg * rm / size, ln[j] / size), ((i + 1) / seg * rm / size, ln[j + 1] / size), (i / seg * rm / size, ln[j + 1] / size)]
    o = obj('turned', v, f, material, True, uv, coll); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(42)); return o
def tube(pts, r, material, seg=10, coll='vx', closed=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = max(1, seg // 4); c.use_fill_caps = True; c.resolution_u = 6; s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('tube', c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('tube', me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(material); [me.uv_layers.remove(x) for x in list(me.uv_layers)]; me.shade_smooth(); o['bake'] = coll; return boxuv(o)
def move(objs, at=(0, 0, 0), turn=0, scale=1, pivot=(0, 0, 0)):
    """Place built pieces: scale and turn (radians about z) round pivot, then shift."""
    M = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(scale, 4) @ Matrix.Translation(-V(pivot))
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o.matrix_basis = M @ o.matrix_basis
    return objs
def wall(side, material, y0=0, y1=None, holes=(), inset=0, coll='lm', along=2):
    """One wall face: side L, R, F (entry) or B (far). holes: (u0, u1, z0, z1), u along the wall (y for L/R, x for F/B). inset moves it into the room."""
    w, l, h = room['half'], room['len'] / 2, y1 or room['tall']; U = l if side in 'LR' else w; us = sorted({-U, U, *[x for q in holes for x in q[:2]]}); zs = sorted({y0, h, *[min(max(x, y0), h) for q in holes for x in q[2:]]}); v, f = [], []
    at = {'L': lambda u, z: (-w + inset, u, z), 'R': lambda u, z: (w - inset, u, z), 'B': lambda u, z: (u, l - inset, z), 'F': lambda u, z: (u, -l + inset, z)}[side]; flip = side in 'LB'
    for a, b in zip(us, us[1:]):
        for c, d in zip(zs, zs[1:]):
            m, n = (a + b) / 2, (c + d) / 2
            if any(q[0] < m < q[1] and q[2] < n < q[3] for q in holes) or d - c < 1e-5: continue
            i = len(v); v += [at(a, c), at(b, c), at(b, d), at(a, d)]; f.append((i, i + 1, i + 2, i + 3) if not flip else (i + 3, i + 2, i + 1, i))
    o = obj('wall' + side, v, f, material, coll=coll); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    c = V((0, 0, h / 2)); p = o.data.polygons[0]
    if p.normal.dot(c - p.center) < 0: o.data.flip_normals()
    return boxuv(o, along, (0, 0))
def slab(z, material, up=True, along=1, x=None, y=None):
    w, l = room['half'], room['len'] / 2; x = x or (-w, w); y = y or (-l, l); v = [(x[0], y[0], z), (x[1], y[0], z), (x[1], y[1], z), (x[0], y[1], z)]; return boxuv(obj('slab', v, [(0, 1, 2, 3) if up else (3, 2, 1, 0)], material), along, (0, 0))
def ring(z, doors=True, gaps=(), step=0):
    """Paths round the room at height z for base, rail or crown, broken at doorways (doors=True) and gaps [(side, u0, u1)]. Travel keeps the room on the left."""
    w, l = room['half'] - step, room['len'] / 2 - step; g = {k: [] for k in 'FRBL'}
    if doors:
        d = DOOR_W / 2 + .13
        if not room.get('first'): g['F'].append((-d, d))
        if not room.get('last'): g['B'].append((-d, d))
    for s, a, b in gaps: g[s].append((a, b))
    legs = [('F', (-w, -l), (1, 0), 2 * w, -w, 1), ('R', (w, -l), (0, 1), 2 * l, -l, 1), ('B', (w, l), (-1, 0), 2 * w, w, -1), ('L', (-w, l), (0, -1), 2 * l, l, -1)]; runs, cur = [], None
    for s, p, d, n, u0, sg in legs:
        cuts = sorted(tuple(sorted(((a - u0) * sg, (b - u0) * sg))) for a, b in g[s]); t = 0; q = lambda k: (p[0] + d[0] * k, p[1] + d[1] * k, z)
        if cur is None: cur = [q(0)]
        for a, b in cuts: cur.append(q(max(a, 0))); runs.append(cur); cur = [q(min(b, n))]
        cur.append(q(n))
    if runs: runs[0] = cur[:-1] + runs[0]; return [(r, False) for r in runs if len(r) > 1 and sum(math.dist(a, b) for a, b in zip(r, r[1:])) > .02]
    return [(cur[:4], True)] if len(cur) == 5 else [([p for i, p in enumerate(cur[:-1]) if i == 0 or math.dist(p, cur[i - 1]) > 1e-6], True)]
def trim(profile, material, z=0, doors=True, gaps=()):
    return [sweep(p, profile, material, closed=c) for p, c in ring(z, doors, gaps)]
BASE = [(.0, 0), (.022, 0), (.022, .15), (.018, .165), (.012, .172), (.012, .19), (.006, .2), (0, .2)]
CROWN = [(0, -.16), (.012, -.16), (.014, -.145), (.02, -.135), (.032, -.12), (.055, -.085), (.085, -.055), (.11, -.035), (.12, -.022), (.122, -.012), (.135, -.012), (.135, 0)]
RAIL = [(0, -.035), (.012, -.035), (.016, -.02), (.03, -.012), (.034, 0), (.03, .012), (.016, .018), (0, .02)]
CASE = [(0, 0), (.02, 0), (.024, .006), (.024, .025), (.018, .032), (.018, .085), (.024, .092), (.03, .105), (.022, .12), (0, .12)]
PANEL = [(0, 0), (.006, .010), (.014, .013), (.022, .008), (.03, .002), (.034, 0)]
def rect(side, u0, u1, z0, z1, off=0):
    """Closed path round a rectangle on a wall, for panel mouldings and window casings."""
    w, l = room['half'] - off, room['len'] / 2 - off; return [{'L': (-w, u, z), 'R': (w, u, z), 'B': (u, l, z), 'F': (u, -l, z)}[side] for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]
INTO = {'L': (1, 0, 0), 'R': (-1, 0, 0), 'B': (0, -1, 0), 'F': (0, 1, 0)}
def moulding(side, u0, u1, z0, z1, profile, material, off=0, outside=False):
    """Mitred frame on a wall. The profile's first number runs into the rectangle (or away from it), its second out from the wall."""
    p = rect(side, u0, u1, z0, z1, off); up = V(INTO[side]); d = (V(p[1]) - V(p[0])).normalized(); c = (V(p[0]) + V(p[2])) / 2 - V(p[0]); s = 1 if up.cross(d).dot(c) > 0 else -1; return sweep(p, profile, material, up=up, closed=True, side=-s if outside else s)
def doorway(side, casing, reveal=None, floor=None):
    """Casing and lining of the 1.2 x 2.3 m opening in the far (B) or entry (F) wall."""
    w, h, l = DOOR_W / 2, DOOR_H, room['len'] / 2; s = 1 if side == 'B' else -1; reveal = reveal or casing; y0, y1 = sorted((s * l, s * (l + WALL)))
    for x in (-1, 1): box((min(x * w, x * (w + .02)), y0, 0), (max(x * w, x * (w + .02)), y1, h), reveal, 0, 2)
    box((-w, y0, h), (w, y1, h + .02), reveal, 0, 0); box((-w, y0, -.02), (w, y1, .002), floor or reveal, 0, 0)
    p = [(-w - .005, s * l, 0), (-w - .005, s * l, h + .005), (w + .005, s * l, h + .005), (w + .005, s * l, 0)]; up = V((0, -s, 0)); d = V((0, 0, 1)); side_ = 1 if up.cross(d).x < 0 else -1
    return sweep(p, [(a, b) for b, a in [(q[0], q[1]) for q in CASE]], casing, up=up, side=side_)
def window(side, u, w, z0, z1, frame, glass, cols=2, rows=2, sash=True, casing=True, deep=.2, curtain=None):
    """Double-hung window with stops, sash bars, sill and apron. cols x rows are panes per sash."""
    H, L = room['half'], room['len'] / 2; n = V(INTO[side]); base = {'L': V((-H, u, 0)), 'R': V((H, u, 0)), 'B': V((u, L, 0)), 'F': V((u, -L, 0))}[side]; t = V((0, 1, 0)) if side in 'LR' else V((1, 0, 0)); ax = 1 if side in 'LR' else 0
    def bar(a0, a1, c0, c1, d0, d1, m=frame, b=.003, along=None):
        p, q = base + t * a0 + n * -d1 + V((0, 0, c0)), base + t * a1 + n * -d0 + V((0, 0, c1)); return box([min(p[k], q[k]) for k in range(3)], [max(p[k], q[k]) for k in range(3)], m, b, along)
    h = w / 2; o = []
    for s in (-1, 1): o.append(bar(min(s * h, s * (h + .02)), max(s * h, s * (h + .02)), z0, z1, 0, deep, b=0, along=2))
    o += [bar(-h, h, z1, z1 + .02, 0, deep, b=0, along=ax), bar(-h - .14, h + .14, z0 - .035, z0, -.075, deep, b=.008, along=ax), bar(-h - .1, h + .1, z0 - .14, z0 - .035, -.027, 0, along=ax)]
    if casing: moulding(side, u - h - .005, u + h + .005, z0 - .3, z1 + .005, [(a, b) for b, a in [(q[0], q[1]) for q in CASE]], frame, outside=True)
    mid = (z0 + z1) / 2
    for k, (c0, c1, d) in enumerate([(mid - .02, z1, .13), (z0, mid + .02, .085)] if sash else [(z0, z1, .1)]):
        s = .045; o += [bar(-h, -h + s, c0, c1, d, d + .035), bar(h - s, h, c0, c1, d, d + .035), bar(-h + s, h - s, c0, c0 + (s if k else .035) + .015 * k, d, d + .035), bar(-h + s, h - s, c1 - s + .008 * k, c1, d, d + .035)]
        for i in range(1, cols): x = -h + s + (w - 2 * s) * i / cols; o.append(bar(x - .009, x + .009, c0 + .03, c1 - .03, d + .004, d + .03, b=.002))
        for i in range(1, rows): z = c0 + .04 + (c1 - c0 - .08) * i / rows; o.append(bar(-h + s, h - s, z - .009, z + .009, d + .005, d + .029, b=.002))
        q = [base + t * a + n * -(d + .017) + V((0, 0, c)) for a, c in ((-h + .02, c0 + .02), (h - .02, c0 + .02), (h - .02, c1 - .02), (-h + .02, c1 - .02))]; g = obj('pane', q, [(0, 1, 2, 3)], glass, coll='glass'); g.data.flip_normals() if g.data.polygons[0].normal.dot(n) < 0 else None; boxuv(g)
    c = base + V((0, 0, mid)); room['windows'].append({'p': three(c), 'n': three(n), 'w': w, 'h': z1 - z0, 'cols': cols, 'rows': rows * (2 if sash else 1)})
    a = bpy.data.lights.new('portal', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = w, z1 - z0; a.cycles.is_portal = True; q = bpy.data.objects.new('portal', a); q.location = c - n * (deep + .02); q.rotation_euler = (-n).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(q)
    return (u - h, u + h, z0, z1)
def cloth(side, u, w, z0, z1, material, folds=7, depth=.05, off=.1, gather=1.0, coll='vx'):
    """A hanging curtain in soft folds; gather < 1 pulls it in at sill height like a tie-back."""
    H, L = room['half'], room['len'] / 2; n = V(INTO[side]); base = {'L': V((-H, u, 0)), 'R': V((H, u, 0)), 'B': V((u, L, 0)), 'F': V((u, -L, 0))}[side]; t = V((0, 1, 0)) if side in 'LR' else V((1, 0, 0)); nx, nz = folds * 12, 28; v, uv, f = [], [], []; ph = [R.random() * 6 for _ in range(4)]; size = MATS[material.name][0]
    for j in range(nz + 1):
        q = j / nz; z = z1 + (z0 - z1) * q; g = 1 - (1 - gather) * math.exp(-((q - .62) / .2) ** 2)
        for i in range(nx + 1):
            s = i / nx; a = s * folds * math.tau; d = depth * (.55 + .45 * math.sin(s * 5 + ph[0])) * (math.sin(a + .5 * math.sin(q * 3 + ph[1])) + .25 * math.sin(2 * a + ph[2] + q)) * (.55 + .45 * q); x = (s - .5) * w * g; p = base + t * x + n * (off + d) + V((0, 0, z)); v.append(p); uv.append((s * w * 1.7 / size, z / size))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return obj('cloth', v, f, material, True, [uv[k] for q in f for k in q], coll)
def beyond(side, color=(.5, .42, .33), glow=.12):
    """Stands in for the next room behind a doorway: a wall that gives off a little light. It is not exported."""
    l = room['len'] / 2; s = 1 if side == 'B' else -1; m = bpy.data.materials.new('beyond'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = glow
    y0, y1 = s * (l + WALL + .001), s * (l + 2.2); w = 1.6; h = 2.9; v = [(-w, y0, 0), (w, y0, 0), (w, y1, 0), (-w, y1, 0), (-w, y0, h), (w, y0, h), (w, y1, h), (-w, y1, h)]; d = DOOR_W / 2; n = 8; v += [(-d, y0, 0), (d, y0, 0), (d, y0, DOOR_H), (-d, y0, DOOR_H)]
    o = obj('beyond', v, [(0, 1, 2, 3), (4, 5, 6, 7), (2, 3, 7, 6), (0, 3, 7, 4), (1, 2, 6, 5), (0, 8, 11, 4), (9, 1, 5, 10), (11, 10, 5, 4)], m, coll='helper'); return o
def solid(x0, y0, x1, y1): room['solids'].append([round(min(x0, x1), 3), round(-max(y0, y1), 3), round(max(x0, x1), 3), round(-min(y0, y1), 3)])

# ---------- scanned furniture ----------
def scan(name, at=(0, 0, 0), turn=0, scale=1, tris=None, res=1024, block=False, tint=None, skip=(), rough=1.0, tag=''):
    """Bring in a Poly Haven model, standing on `at`, turned about z. tris thins the mesh. tint: linear colour multiplier. block adds a footprint nobody walks through."""
    f = _files(name)['gltf']['1k']['gltf']; d = f'{CACHE}/ph/{name}'; p = _get(f['url'], f'{d}/{os.path.basename(f["url"])}')
    for k, i in f['include'].items(): _get(i['url'], f'{d}/{k}')
    before = set(bpy.data.objects); bm = set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=p); new = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update(); mesh = [o for o in new if o.type == 'MESH' and not any(s in o.name.lower() for s in skip)]
    remap = {}
    for m in [m for m in bpy.data.materials if m not in bm]:
        maps = {}; pr = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                s = bpy.path.abspath(n.image.filepath) or n.image.name; b = os.path.basename(s).lower(); k = 'n' if 'nor' in b else 'r' if 'arm' in b or 'rough' in b or 'metal' in b else 'd' if 'diff' in b or 'col' in b else None
                if k: maps[k] = _webp(s, os.path.splitext(os.path.basename(s))[0].replace('_1k', '') + ('' if res == 1024 else f'_{res}'), res, 84)
        key = (m.name.split('.')[0] + ('_' + tag if tag else '')); see = pr and (pr.inputs['Transmission Weight'].default_value > .3 or 'glass' in m.name.lower()); kw = {}
        if pr and not maps.get('d'): kw['color'] = tuple(pr.inputs['Base Color'].default_value[:3])
        if tint: kw['color'] = tint
        m.name = 'old_' + m.name; remap[m] = mat(key, maps=None if see else maps, rough=rough if maps.get('r') else (pr.inputs['Roughness'].default_value if pr else .5), metal=1.0 if maps.get('r') else (pr.inputs['Metallic'].default_value if pr else 0), glass=bool(see), **kw)
    out = []
    for o in mesh:
        me = o.data.copy(); me.transform(o.matrix_world); q = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(q); [me.materials.__setitem__(i, remap.get(x, x)) for i, x in enumerate(me.materials)]
        if me.uv_layers: me.uv_layers[0].name = 'uv'
        while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[1])
        q['bake'] = 'glass' if all(room['materials'][x.name].get('glass') for x in me.materials) else 'vx'; out.append(q)
    for o in new: bpy.data.objects.remove(o)
    pts = [v.co for o in out for v in o.data.vertices]; lo = V([min(p[k] for p in pts) for k in range(3)]); hi = V([max(p[k] for p in pts) for k in range(3)]); piv = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
    if tris:
        tot = sum(len(p.vertices) - 2 for o in out for p in o.data.polygons)
        if tot > tris:
            for o in out: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / tot; m.use_collapse_triangulate = True; apply(o); o['bake'] = o.get('bake', 'vx')
    move(out, at, turn, scale, piv); bpy.context.view_layer.update()
    if block: q = [o.matrix_basis @ V((x, y, 0)) for o in out for x in (lo.x, hi.x) for y in (lo.y, hi.y)]; solid(min(p.x for p in q), min(p.y for p in q), max(p.x for p in q), max(p.y for p in q))
    return out

# ---------- light ----------
def sky(name, strength=1.0, turn=0, view=None, view_exposure=1.0, tint=(1, 1, 1)):
    """A photographed sky as the light outside. view.webp is the same picture, for the window."""
    p = _get(_files(name)['hdri']['2k']['hdr']['url'], f'{CACHE}/ph/{name}/{name}_2k.hdr'); w = bpy.context.scene.world; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new
    tc, mp, e, x, b, o = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'), N('ShaderNodeTexEnvironment'), N('ShaderNodeMix'), N('ShaderNodeBackground'), N('ShaderNodeOutputWorld'); e.image = bpy.data.images.load(p, check_existing=True); mp.inputs['Rotation'].default_value[2] = turn; x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tint, 1); b.inputs[1].default_value = strength
    L = t.links.new; L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], e.inputs[0]); L(e.outputs[0], x.inputs[6]); L(x.outputs[2], b.inputs[0]); L(b.outputs[0], o.inputs[0]); room['_sky'] = (name, turn, view_exposure, tint)
def sun(direction, power=4, color=(1, .86, .66), angle=1.2, strength=1.0):
    d = V(direction).normalized(); l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = color; l.angle = math.radians(angle); o = bpy.data.objects.new('sun', l); o.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); room['sun'] = {'dir': three(d), 'color': list(color), 'strength': strength}
def lamp(p, watts, color=(1, .56, .22), radius=.02, flame=None, size=.05):
    """A point of light. flame: 'lamp', 'candle', 'fire' or 'stove' puts it in the flickering layer and has the browser draw a flame `size` metres high round p (only an extra light when size is 0)."""
    l = bpy.data.lights.new('lamp', 'POINT'); l.energy = watts; l.color = color; l.shadow_soft_size = radius; o = bpy.data.objects.new('lamp', l); o.location = p; o['flame'] = bool(flame); bpy.context.scene.collection.objects.link(o)
    if flame: room['flame'] = True
    if flame and size: room['flames'].append({'p': three((p[0], p[1], p[2] - (0 if flame == 'stove' else size * .4))), 'kind': flame, 'size': size})
    return o
def panel_light(p, w, l, watts, color=(1, .97, .92)):
    a = bpy.data.lights.new('troffer', 'AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = w, l; a.energy = watts; a.color = color; o = bpy.data.objects.new('troffer', a); o.location = p; bpy.context.scene.collection.objects.link(o); return o

# ---------- exhibits ----------
def anchor(id_, p, n=(0, -1, 0), w=1, h=1, dist=None, view=None, to=None, hit=None):
    n = V(n); p = V(p); a = {'p': three(p), 'n': three(n), 'w': round(w, 4), 'h': round(h, 4)}; f = view or p + n * (dist or max(w, h) * 1.35 + .35); a['view'] = {'from': three(f), 'to': three(to or p)}
    if hit: a['hit'] = list(hit)
    room['anchors'][id_] = a
def aspect(key):
    f = f'{ROOT}/assets/photos/{key}.jpg'
    if not os.path.exists(f): return None
    w, h = Image.open(f).size; return w / h
FRAME = [(0, 0), (0, .016), (.006, .022), (.012, .024), (.02, .018), (.03, .02), (.042, .034), (.054, .038), (.062, .03), (.066, .012), (.066, 0)]
def photo(key, p, n):
    """Shows the photograph in previews only; the browser hangs the real one."""
    if len(sys.argv) > 1 and sys.argv[1] == 'bake': return
    m = bpy.data.materials.new('photo ' + key); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{ROOT}/assets/photos/{key}.jpg'); t.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .35
    q = V(p[1]) - V(p[0]); f = V((0, 0, 1)).cross(n).dot(q) < 0; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]; uv = [(1 - a, b) for a, b in uv] if f else uv; obj('photo', p, [(0, 1, 2, 3)], m, uvs=uv, coll='helper')
def framed(id_, key, side, u, z, frame, matboard, h=None, w=None, border=.06, off=0, profile=FRAME, wire=True):
    """A framed, mounted photograph on a wall. The browser puts the picture itself on the anchor. Skipped when the photograph is not there."""
    a = aspect(key)
    if not a: return False
    h = h or w / a; w = h * a; b = border; H, L = room['half'], room['len'] / 2; n = V(INTO[side]); moulding(side, u - w / 2 - b, u + w / 2 + b, z - h / 2 - b, z + h / 2 + b, profile, frame, off=off, outside=True)
    if b < .03: p = [V(q) + n * .008 for q in rect(side, u - w / 2 - b, u + w / 2 + b, z - h / 2 - b, z + h / 2 + b, off)]; o = obj('mount', p, [(0, 1, 2, 3)], matboard)
    else:   # a cut mount: the board stands in front of the picture, its opening bevelled to the white core
        k = .0045; p = [V(q) + n * .0165 for e, d in ((b, 1), (k, 1)) for q in rect(side, u - w / 2 - e, u + w / 2 + e, z - h / 2 - e, z + h / 2 + e, off)]; o = obj('mount', p, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], matboard)
        moulding(side, u - w / 2, u + w / 2, z - h / 2, z + h / 2, [(0, .0118), (k, .0165)], mat('mount core', color=(.84, .82, .76), rough=.9), off=off, outside=True)
    if o.data.polygons[0].normal.dot(n) < 0: o.data.flip_normals()
    boxuv(o); o['bake'] = 'vx'; o['fine'] = .05; photo(key, [V(q) + n * .0105 for q in rect(side, u - w / 2, u + w / 2, z - h / 2, z + h / 2, off)], n); c = V({'L': (-H + off, u, z), 'R': (H - off, u, z), 'B': (u, L - off, z), 'F': (u, -L + off, z)}[side]) + n * .01; anchor(id_, c, n, w, h); return True

# ---------- finishing ----------
def _tidy():
    """Shrinks nothing, but gives every piece plain vertices, one uv layer and normals facing out."""
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.get('bake') != 'helper']:
        if o.modifiers: apply(o)
        o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4) if not o.get('move') else Matrix.Identity(4)
        if 'uv' not in o.data.uv_layers: boxuv(o)
def _join(objs, name):
    if not objs: return None
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o
def _split_long(o, most):
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(6):
        e = [e for e in bm.edges if e.calc_length() > most]
        if not e or len(bm.faces) > 260000: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def _bake(o, samples, vertex):
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = False; b = s.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 6; b.margin_type = 'EXTEND'; b.target = 'VERTEX_COLORS' if vertex else 'IMAGE_TEXTURES'
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE')
def _lights(layer):
    """layer 'day': everything but flames. 'flame': flames alone in the dark."""
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = bool(o.get('flame')) != (layer == 'flame')
    n = next((n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND'), None) if bpy.context.scene.world.use_nodes else None
    if n: n.mute = layer == 'flame'
def _denoise(a, name):
    from denoise import clean; return clean(a, name)
def camera(p, to, fov=62):
    c = bpy.data.cameras.new('c'); c.angle = math.radians(fov); o = bpy.data.objects.new('c', c); o.location = p; o.rotation_euler = (V(to) - V(p)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def preview(views, out, samples=48, size=(960, 600)):
    """Path-traced stills of the room itself: what the browser version has to live up to. views: {name: (from, to[, fov])}"""
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = size; s.cycles.samples = samples; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = math.log2(room['exposure']); os.makedirs(out, exist_ok=True)
    for k, q in views.items(): s.camera = camera(*q); s.render.filepath = f'{out}/{room["id"]}-{k}.png'; bpy.ops.render.render(write_still=True)
def finish(views=None, light=1536):
    """Entry point of every room script. argv: preview [samples] [view...] | bake [samples]"""
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'; n = int(sys.argv[2]) if len(sys.argv) > 2 else (48 if mode == 'preview' else 24)
    if mode == 'preview': return preview({k: q for k, q in (views or {}).items() if len(sys.argv) < 4 or k in sys.argv[3:]}, os.environ.get('ROOM_OUT', f'{CACHE}/out'), n)
    from bake import bake; bake(n, int(os.environ.get('BAKE_SIZE') or light))
