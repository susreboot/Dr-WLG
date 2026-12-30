"""Open Image Denoise, called through the copy that ships inside bpy."""
import ctypes as C, glob, pathlib
import bpy, numpy as np
_l = None
def _lib():
    global _l
    if _l: return _l
    d = next(str(p / 'lib') for p in pathlib.Path(bpy.__file__).parents if (p / 'lib/libOpenImageDenoise.so.2').exists())
    C.CDLL(glob.glob(d + '/libOpenImageDenoise_core.so*')[0], C.RTLD_GLOBAL); l = _l = C.CDLL(d + '/libOpenImageDenoise.so.2', C.RTLD_GLOBAL); P, S = C.c_void_p, C.c_char_p
    for n, r, a in (('oidnNewDevice', P, [C.c_int]), ('oidnCommitDevice', None, [P]), ('oidnNewFilter', P, [P, S]), ('oidnSetFilterBool', None, [P, S, C.c_bool]), ('oidnCommitFilter', None, [P]), ('oidnExecuteFilter', None, [P]), ('oidnReleaseFilter', None, [P]), ('oidnGetDeviceError', C.c_int, [P, C.POINTER(S)]),
                    ('oidnSetSharedFilterImage', None, [P, S, P, C.c_int] + [C.c_size_t] * 5)): f = getattr(l, n); f.restype = r; f.argtypes = a
    l.dev = l.oidnNewDevice(1); l.oidnCommitDevice(l.dev); return l
def clean(a, kind='RT'):
    """a: float32 (h, w, 3). Returns the denoised picture."""
    l = _lib(); a = np.ascontiguousarray(a, np.float32); o = np.zeros_like(a); h, w = a.shape[:2]; f = l.oidnNewFilter(l.dev, kind.encode())
    for n, x in ((b'color', a), (b'output', o)): l.oidnSetSharedFilterImage(f, n, x.ctypes.data, 3, w, h, 0, 0, 0)
    if kind == 'RT': l.oidnSetFilterBool(f, b'hdr', True)
    l.oidnCommitFilter(f); l.oidnExecuteFilter(f); m = C.c_char_p(); e = l.oidnGetDeviceError(l.dev, C.byref(m)); l.oidnReleaseFilter(f)
    if e: raise RuntimeError(m.value.decode())
    return o
