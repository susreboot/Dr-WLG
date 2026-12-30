"""Writes assets/look.png: Blender's own AgX "Medium High Contrast" curve as a 33 x 33 x 33 table, so that the browser develops
a room to the same colours as the Cycles pictures. Axes: log2 of linear sRGB from -12.47393 to 4.026069. Run with a Python that has bpy."""
import bpy, numpy as np, os, sys
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/look.png'); TMP = OUT + '.16.png'
N, LO, HI = 33, -12.47393, 4.026069
s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'
def develop(a):
    h, w = a.shape[:2]; i = bpy.data.images.new('look', w, h, float_buffer=True, alpha=False); i.colorspace_settings.name = 'Linear Rec.709'; i.pixels.foreach_set(np.dstack([a, np.ones((h, w))]).astype(np.float32).ravel()); i.update(); i.save_render(TMP, scene=s)
    j = bpy.data.images.load(TMP); j.colorspace_settings.name = 'Non-Color'; o = np.empty(w * h * 4, np.float32); j.pixels.foreach_get(o); bpy.data.images.remove(j); os.remove(TMP); return o.reshape(h, w, 4)[..., :3]
v = 2 ** np.linspace(LO, HI, N); b, g, r = np.meshgrid(v, v, v, indexing='ij'); t = develop(np.stack([r, g, b], -1).reshape(N, N * N, 3))  # one row per blue, green runs in blocks
Image.fromarray((t * 255).round().clip(0, 255).astype(np.uint8)).save(OUT, optimize=True)
if '--check' in sys.argv:
    q = np.asarray(Image.open(OUT)).astype(float).reshape(N, N, N, 3); c = np.random.default_rng(1).random((40, 250, 3)) ** 2 * 2.0 ** np.random.default_rng(2).uniform(-8, 3, (40, 250, 1)); ref = develop(c) * 255
    x = ((np.log2(np.maximum(c, 1e-9)) - LO) / (HI - LO)).clip(0, 1) * (N - 1); k = np.minimum(x.astype(int), N - 2); f = x - k; o = 0
    for i in range(8): d = [(i >> n) & 1 for n in range(3)]; w = np.prod([f[..., n] if d[n] else 1 - f[..., n] for n in range(3)], 0); o = o + w[..., None] * q[k[..., 2] + d[2], k[..., 1] + d[1], k[..., 0] + d[0]]
    print('error of 255: rms', np.sqrt(((o - ref) ** 2).mean()).round(2), 'max', np.abs(o - ref).max().round(1))
