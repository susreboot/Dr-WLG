"""Bakes the path-traced light of the scene built with kit.py and writes assets/rooms/ID. See README, 'How the rooms are made'."""
import bpy, bmesh, json, math, os, struct, subprocess, time
import numpy as np
from mathutils import Matrix, Vector as V
from PIL import Image
import kit
from denoise import clean
T0 = time.time()
FLIP = [0, 2, 1]   # corner order after Blender turns a triangle over
def say(*a, sep=' '): print(f'[{time.time() - T0:6.1f}s]', *a, sep=sep, flush=True)

def tree_of(objs):
    from mathutils.bvhtree import BVHTree
    P, F = [], []
    for o in objs: k = len(P); P += [v.co.copy() for v in o.data.vertices]; F += [tuple(i + k for i in f.vertices) for f in o.data.polygons]
    return BVHTree.FromPolygons(P, F)
def hubs(): w, l, h = kit.room['half'], kit.room['len'] / 2, kit.room['tall']; return [V((x * w, y * l, z)) for x in (-.6, 0, .6) for y in (-.75, -.25, .25, .75) for z in (.35, 1.6, h * .75)]
TREE = None
def outdoors(p, n):
    """Points that stick out through a wall or the ceiling and that nobody indoors can see. The sky lights them, and that light would run along the piece into the room."""
    w, l, h = kit.room['half'], kit.room['len'] / 2, kit.room['tall'] if kit.room['ceiling'] == 'flat' else 1e9; e = .002; out = np.flatnonzero((np.abs(p[:, 0]) > w - e) | (np.abs(p[:, 1]) > l - e) | (p[:, 2] > h - e) | (p[:, 2] < e)); m = np.zeros(len(p), bool); H = hubs()
    side = np.maximum(np.abs(p[:, 0]) - w, np.abs(p[:, 1]) - l); m[(side > -e) & (side < .02)] = True   # edges that end in the plane of a wall see the sky through the crack behind it
    for i in out[~m[out]]:
        q = V(p[i]) + V(n[i]) * .004; m[i] = all((d := t - q).dot(V(n[i])) <= 0 or TREE.ray_cast(q, d.normalized(), d.length)[0] is not None for t in H)
    return m

def face_room(objs, scene):
    """Turns over every piece whose back, not its front, is what people see: light is only calculated for the front."""
    tree = tree_of(scene); H = hubs(); rnd = np.random.default_rng(1); turned = []
    def seen(p): return sum(tree.ray_cast(p, d.normalized(), d.length)[0] is None for d in (q - p for q in H))
    for o in objs:
        f = o.data.polygons
        if not len(f): continue
        a = np.empty(len(f)); f.foreach_get('area', a)
        if a.sum() <= 0: continue
        bm = bmesh.new(); bm.from_mesh(o.data); shut = all(len(e.link_faces) == 2 for e in bm.edges); vol = bm.calc_volume(signed=True); bm.free()
        if shut:   # a closed body needs no guessing: its front is its outside
            if vol < 0: o.data.flip_normals(); turned.append(f"{o.name.split('.')[0]} [{o.data.materials[0].name}], closed")
            continue
        s, m = 0, min(40, len(f) * 2)
        for i in rnd.choice(len(f), m, p=a / a.sum()): c, n = f[int(i)].center, f[int(i)].normal * .003; s += seen(c + n) - seen(c - n)
        if s < -.04 * m * len(H): o.data.flip_normals(); turned.append(f"{o.name.split('.')[0]} [{o.data.materials[0].name}] at {tuple(round(x, 2) for x in sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices))}")
    say(f'turned {len(turned)} pieces to face the room', *turned[:60], sep='\n   ') if turned else say('all pieces face the room')

def charts(objs, size, gap=5):
    """Flat charts for the lightmap: one per object and facing, true to scale, packed on shelves as large as they fit."""
    C = []
    for o in objs:
        me = o.data; g = {}
        for f in me.polygons: g.setdefault(tuple(round(c, 1) for c in f.normal), []).append(f)
        for n, fs in g.items():
            n = V(n).normalized(); up = V((0, 0, 1)) if abs(n.z) < .9 else V((0, 1, 0)); u = up.cross(n).normalized(); v = n.cross(u); li = [i for f in fs for i in f.loop_indices]; p = np.array([[me.vertices[me.loops[i].vertex_index].co.dot(u), me.vertices[me.loops[i].vertex_index].co.dot(v)] for i in li]); p -= p.min(0); w, h = p.max(0)
            if h > w: p = p[:, ::-1]; w, h = h, w
            C.append([o, li, p, w, h])
    C.sort(key=lambda c: -c[4])
    def pack(s):
        x = y = gap; row = 0; at = []
        for c in C:
            w, h = math.ceil(c[3] * s) + 1, math.ceil(c[4] * s) + 1
            if x + w + gap > size: x = gap; y += row + gap; row = 0
            if x + w + gap > size or y + h + gap > size: return None
            at.append((x, y)); x += w + gap; row = max(row, h)
        return at
    lo, hi = 1, 2000
    for _ in range(24):
        m = (lo + hi) / 2; lo, hi = (m, hi) if pack(m) else (lo, m)
    for o in objs: o.data.uv_layers.new(name='lm')
    for c, (x, y) in zip(C, pack(lo)):
        d = c[0].data.uv_layers['lm'].data; dx, dy = (max(0, .5 - n * lo / 2) for n in c[3:5])   # a strip thinner than a pixel sits on the pixel's middle, or nothing would be traced for it
        for i, q in zip(c[1], c[2]): d[i].uv = ((x + dx + q[0] * lo) / size, (y + dy + q[1] * lo) / size)   # the edge lies between two pixels, so no pixel samples the dark corner itself
    say(f'lightmap: {len(C)} charts at {lo:.0f} px/m'); return lo

CAP = {}
def covered(o, size):
    """Which pixels of the light map have their middle on a surface."""
    me = o.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['lm'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * size - .5; m = np.zeros((size, size), bool)
    for f in me.polygons:
        q = uv[f.loop_start:f.loop_start + f.loop_total]
        for k in range(1, len(q) - 1):
            t = q[[0, k, k + 1]]; x0, y0 = np.floor(t.min(0)).astype(int).clip(0); x1, y1 = np.ceil(t.max(0)).astype(int) + 1; yy, xx = np.mgrid[y0:min(y1, size), x0:min(x1, size)]; e = [(t[(i + 1) % 3, 0] - t[i, 0]) * (yy - t[i, 1]) - (t[(i + 1) % 3, 1] - t[i, 1]) * (xx - t[i, 0]) for i in range(3)]; m[yy, xx] |= np.minimum.reduce(e) > 1e-3 if sum(x.sum() for x in e) > 0 else np.maximum.reduce(e) < -1e-3
    return m
def refill(a, m, steps=7):
    """Spreads the cleaned light outwards into the gaps between charts, so that no grain from there bleeds back over an edge."""
    a = np.where(m[..., None], a, 0); m = m.copy()
    for _ in range(steps):
        s, w = np.zeros_like(a), np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): k = np.roll(m, (dy, dx), (0, 1)); s += np.roll(a, (dy, dx), (0, 1)) * k[..., None]; w += k
        n = ~m & (w > 0); a[n] = s[n] / w[n, None]; m |= n
    return a

def bake_map(o, samples, size, layer):
    im = bpy.data.images.new('bake', size, size, alpha=False, float_buffer=True)
    for m in o.data.materials:
        t = m.node_tree; n = t.nodes.get('BAKE') or t.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = im; t.nodes.active = n
    o.data.uv_layers['lm'].active = True; kit._lights(layer); kit._bake(o, samples, False); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(size, size, 4)[..., :3]
    a = clean(np.clip(np.nan_to_num(a), 0, 1e4)); say('traced', layer, 'map, mean', a.mean()); a = refill(a, covered(o, size)); CAP[layer] = 2.5 * float(np.percentile(a.max(2), 99.95)); return a

def bake_verts(o, samples, layer):
    """Light at every face corner, averaged over corners that share a point and a normal; points buried in other pieces borrow from their neighbours."""
    me = o.data; at = me.color_attributes.new(layer, 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = at; me.attributes.active_color = at; kit._lights(layer.removesuffix('back')); kit._bake(o, samples, True); n = len(me.loops); c = np.empty(n * 4, np.float32); at.data.foreach_get('color', c); c = np.clip(np.nan_to_num(c.reshape(n, 4)[:, :3]), 0, 1e4)
    vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); nm = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nm); nm = nm.reshape(n, 3); key = np.column_stack([vi, np.round(nm * 3).astype(np.int32)]); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); k = inv.max() + 1
    cnt = np.bincount(inv, minlength=k); q = np.column_stack([np.bincount(inv, c[:, j], k) for j in range(3)]) / cnt[:, None]
    ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); nxt = np.arange(n) + 1; nxt[ls + lt - 1] = ls; A, B = np.concatenate([inv, inv[nxt]]), np.concatenate([inv[nxt], inv])
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); first = np.unique(inv, return_index=True)[1]; hid = outdoors(co.reshape(-1, 3)[vi[first]], nm[first]) if TREE else np.zeros(k, bool); say(hid.sum(), 'points of', o.name, 'are out of doors and borrow their light')
    y = q.mean(1); near = np.zeros(k); np.maximum.at(near, A, np.where(hid, 0, y)[B]); bad = hid | (y < np.maximum(near * .06, 1e-6))
    bad |= (y > 5 * near) & (y > .5 * np.percentile(y, 99.5)) | (y > CAP.get(layer.removesuffix('back'), 1e9))   # stray sparks: far brighter than anything around, or than full sun
    for _ in range(12):
        if not bad.any(): break
        ok = ~bad[B]; w = np.bincount(A[ok], minlength=k); s = np.column_stack([np.bincount(A[ok], q[B[ok], j], k) for j in range(3)]); f = bad & (w > 0); q[f] = s[f] / w[f, None] * .8; bad &= ~f
    if (bad & hid).any(): q[bad & hid] = np.percentile(q[~hid], 25, axis=0)   # whole faces out of doors, such as the ends of logs in a corner: nobody to borrow from, so plain indoor shade
    w = np.maximum(np.bincount(A, minlength=k), 1)[:, None]
    for _ in range(3): q = q * .5 + .5 * np.column_stack([np.bincount(A, q[B, j], k) for j in range(3)]) / w   # neighbours on the same smooth surface even out the grain
    say('traced', layer, 'on', k, 'points of', o.name, 'mean', q.mean()); return q[inv]

def gltf(parts, path):
    """Plain GLB writer. parts: (node name, pivot, material, dict of arrays per corner)."""
    B, bv, ac, me, no, mats = bytearray(), [], [], [], [], []
    def add(a, typ, target, norm=False):
        while len(B) % 4: B.append(0)
        ct = {np.dtype('float32'): 5126, np.dtype('uint16'): 5123, np.dtype('uint32'): 5125}[a.dtype]; bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=target)); d = dict(bufferView=len(bv) - 1, componentType=ct, count=len(a), type=typ)
        if typ == 'VEC3' and ct == 5126: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        if norm: d['normalized'] = True
        ac.append(d); B.extend(a.tobytes()); return len(ac) - 1
    nodes = {}; tris = 0
    for name, piv, mat, d in parts:
        key = np.column_stack([np.round(d['p'] * 5000), np.round(d['n'] * 60), *[np.round(d[k] * 3000) for k in ('uv', 'lm') if k in d]]).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); tris += len(inv) // 3
        if mat not in mats: mats.append(mat)
        at = {'POSITION': add((d['p'][first] - piv).astype(np.float32), 'VEC3', 34962), 'NORMAL': add(d['n'][first].astype(np.float32), 'VEC3', 34962), 'TEXCOORD_0': add(d['uv'][first].astype(np.float32), 'VEC2', 34962)}
        if 'lm' in d: at['TEXCOORD_1'] = add(d['lm'][first].astype(np.float32), 'VEC2', 34962)
        for i, k in enumerate(('c0', 'c1')):
            if k in d: x = np.column_stack([d[k][first], np.ones(len(first))]); at[f'COLOR_{i}'] = add(np.round(np.clip(x, 0, 1) * 65535).astype(np.uint16), 'VEC4', 34962, True)
        nodes.setdefault((name, tuple(piv)), []).append(dict(attributes=at, indices=add(inv.astype(np.uint32), 'SCALAR', 34963), material=mats.index(mat)))
    top = []
    for (name, piv), prims in nodes.items():
        me.append(dict(name=name, primitives=prims)); no.append(dict(name=name, mesh=len(me) - 1)); i = len(no) - 1
        if name.startswith('move_'): no[i]['name'] = 'vx_' + name; no.append(dict(name=name, translation=[float(x) for x in piv], children=[i])); i += 1
        top.append(i)
    while len(B) % 4: B.append(0)
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=top)], nodes=no, meshes=me, materials=[dict(name=m) for m in mats], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))])).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x4E4942) + bytes(B)); return tris

def corners(o, extra):
    """Per-corner arrays of a triangulated mesh, split by material, in the browser's axes."""
    me = o.data; n = len(me.loops); g = lambda c, f, w, t=np.float32: (lambda a: (c.foreach_get(f, a), a)[1])(np.empty(n * w, t)).reshape(n, w); vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)[vi]; nm = g(me.corner_normals, 'vector', 3)
    ax = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]); d = {'p': ax(p), 'n': ax(nm), 'uv': g(me.uv_layers['uv'].data, 'uv', 2)}; d['uv'][:, 1] = 1 - d['uv'][:, 1]; d['uv'] = np.round(d['uv'] * 4096) / 4096
    if 'lm' in me.uv_layers: d['lm'] = g(me.uv_layers['lm'].data, 'uv', 2); d['lm'][:, 1] = 1 - d['lm'][:, 1]
    d.update(extra); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); mi = np.repeat(mi, 3)
    return [(me.materials[i].name, {k: a[mi == i] for k, a in d.items()}) for i in np.unique(mi)]

def pano(path, size, samples, exposure=None, world=False, at=(0, 0, 1.5)):
    """All-round picture whose middle looks along +x, the way three.js expects it."""
    s = bpy.context.scene; c = kit.camera(at, (at[0] + 1, at[1], at[2])); c.data.type = 'PANO'
    try: c.data.panorama_type = 'EQUIRECTANGULAR'
    except (AttributeError, TypeError): c.data.cycles.panorama_type = 'EQUIRECTANGULAR'
    s.camera = c; s.render.resolution_x, s.render.resolution_y = size; s.cycles.samples = samples; s.cycles.use_denoising = not world; hidden = []
    if world: hidden = [o for o in bpy.data.objects if o.type in ('MESH', 'LIGHT') and not o.hide_render]; [setattr(o, 'hide_render', True) for o in hidden]
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.filepath = f'{kit.CACHE}/pano{os.getpid()}.exr'; s.view_settings.view_transform = 'Raw'; bpy.ops.render.render(write_still=True); [setattr(o, 'hide_render', False) for o in hidden]
    im = bpy.data.images.load(s.render.filepath); a = np.empty(size[0] * size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size[1], size[0], 4)[::-1, :, :3]; bpy.data.images.remove(im); os.remove(s.render.filepath)
    if exposure is None:
        m = np.maximum(a.max(2), 1e-9); e = np.ceil(np.log2(m)); b = np.column_stack([np.clip(a.reshape(-1, 3) / 2.0 ** e.reshape(-1, 1) * 256, 0, 255), (e.ravel() + 128).clip(0, 255)]).astype(np.uint8); open(path, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % (size[1], size[0]) + b.tobytes())
    else:
        x = a * exposure; x = np.where(x < .6, x, .6 + .4 * (1 - np.exp(-(x - .6) / .4))); x = np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((x.clip(0, 1) * 255).astype(np.uint8)).save(path, 'WEBP', quality=80, method=6)
    return a

def bake(samples, size=1536):
    room = kit.room; out = f'{kit.ROOT}/assets/rooms/{room["id"]}'; os.makedirs(out, exist_ok=True); sky = room.pop('_sky', None); kit._tidy(); M = [o for o in bpy.data.objects if o.type == 'MESH']; by = lambda k: [o for o in M if o.get('bake') == k and not o.get('move')]
    lm, vx, gl, mv = by('lm'), by('vx'), by('glass'), [o for o in M if o.get('move')]
    face_room(lm + vx + mv, lm + vx + mv)
    for o in lm + gl: kit._split_long(o, 1e9)
    scale = charts(lm, size); groups = {}
    for o in mv: groups.setdefault(o['move'], []).append(o)
    pivots = {k: V(g[0]['pivot']) for k, g in groups.items()}
    thin = [o for o in vx if any(m.get('thin') for m in o.data.materials)]; vx = [o for o in vx if o not in thin]
    for o in vx + thin + mv: kit._split_long(o, o.get('fine', .14))
    L = kit._join(lm, 'lm'); X = [(x, None) for x in [kit._join(vx, 'vx'), kit._join(thin, 'vx_thin')] if x] + [(kit._join(g, 'move_' + k), pivots[k]) for k, g in groups.items()]; G = kit._join(gl, 'glass'); bpy.context.view_layer.update()
    if G: G.visible_shadow = True
    metal = []   # bare metal has no diffuse light to bake: trace it as if painted, then put the metal back for the reflections
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.type == 'BSDF_PRINCIPLED': i = n.inputs['Metallic']; metal.append((m.node_tree, i, i.default_value, i.links[0].from_socket if i.links else None)); [m.node_tree.links.remove(l) for l in list(i.links)]; i.default_value = 0
    global TREE; TREE = tree_of([o for o in [L, *[x for x, _ in X]] if o]); layers = ['day'] + (['flame'] if room['flame'] else []); maps = {}; verts = {}
    for y in layers:
        if y == 'flame':
            for m in bpy.data.materials:
                for n in (m.node_tree.nodes if m.node_tree else []):
                    if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value = 0
        maps[y] = bake_map(L, samples, size, y)
        for o, _ in X:
            verts[o.name, y] = bake_verts(o, samples * 4, y)
            if o.name == 'vx_thin':   # cloth and shades glow with the light from behind
                k = np.repeat([o.data.materials[f.material_index]['thin'] for f in o.data.polygons], 3)[:, None]; o.data.transform(Matrix.Identity(4)); o.data.flip_normals(); o.data.update(); b = bake_verts(o, samples * 4, y + 'back'); o.data.flip_normals(); o.data.update(); q = np.arange(len(b)).reshape(-1, 3); verts[o.name, y] = (verts[o.name, y] + b[q[:, FLIP]].reshape(-1, 3) * k) / (1 + k * .5)
    for y, key, f in (('day', 'lightScale', 'light'), ('flame', 'flameScale', 'light_flame')):
        if y not in layers: room[key] = 1; continue
        s = float(np.percentile(maps[y][maps[y].max(2) > 0].max(1), 99.8)); room[key] = round(s, 5); q = np.sqrt(np.clip(maps[y][::-1] / s, 0, 1)); q = q * 255 + (np.random.default_rng(1).random(q.shape) - .5); Image.fromarray(q.clip(0, 255).round().astype(np.uint8)).save(f'{out}/{f}.webp', 'WEBP', quality=90, method=5)
    parts = [('lm', np.zeros(3), m, d) for m, d in corners(L, {})]
    for o, piv in X:
        e = {c: np.sqrt(np.clip(verts[o.name, y] / room[k], 0, 1)) for c, y, k in (('c0', 'day', 'lightScale'), ('c1', 'flame', 'flameScale')) if y in layers}; p = np.zeros(3) if piv is None else np.array(kit.three(piv)); parts += [(o.name, p, m, d) for m, d in corners(o, e)]
    if G: parts += [('glass', np.zeros(3), m, d) for m, d in corners(G, {})]
    for t, i, v, l in metal:
        i.default_value = v
        if l: t.links.new(l, i)
    raw = f'{kit.CACHE}/{room["id"]}.glb'; tris = gltf(parts, raw); used = {p[2] for p in parts}; room['materials'] = {k: v for k, v in room['materials'].items() if k in used}
    say(f'{tris} triangles, {len(parts)} draws'); subprocess.run(['node', f'{kit.ROOT}/tools/rooms/pack.mjs', raw, f'{out}/room.glb'], check=True)
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = False
    kit._lights('day')
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = False
    for m in bpy.data.materials:
        j = room['materials'].get(m.name, {})
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.type == 'BSDF_PRINCIPLED' and j.get('emissive'): n.inputs['Emission Strength'].default_value = 1
    pano(f'{out}/env.hdr', (512, 256), 96)
    if sky and room['windows']: pano(f'{out}/view.webp', (2048, 1024), 1, sky[2], True)
    json.dump(room, open(f'{out}/room.json', 'w'), indent=1); say('done:', ', '.join(f'{f} {os.path.getsize(out + "/" + f) // 1024}K' for f in sorted(os.listdir(out))))
