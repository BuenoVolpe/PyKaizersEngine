import numpy as np
#============================================================#
class DebugDraw:
    #============================================================#
    # Immediate-mode debug lines. Call from game code EVERY frame; the renderer draws and clears them.
    #   debug.line(a, b, color) | box(aabb) | axes(origin, size) | grid(size, step, y) | cross(p) | ray(o, d)
    #============================================================#
    MAX_LINES = 20000
    #----------------------------------------------------------------#
    def __init__(self):
        self.enabled:bool = True
        self._vertices:list = []
    #============================================================#
    def line(self, a, b, color=(1.0, 1.0, 1.0)):
        if not self.enabled or len(self._vertices) >= self.MAX_LINES * 2:
            return
        color = tuple(float(c) for c in color[:3])
        self._vertices.append((*[float(x) for x in a[:3]], *color))
        self._vertices.append((*[float(x) for x in b[:3]], *color))
    #----------------------------------------------------------------#
    def box(self, aabb, color=(0.2, 1.0, 0.4)):
        lo, hi = aabb.min, aabb.max
        c = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        for i, j in ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)):
            self.line(c[i], c[j], color)
    #----------------------------------------------------------------#
    def axes(self, origin=(0, 0, 0), size:float=1.0):
        o = np.asarray(origin, dtype=float)
        self.line(o, o + (size, 0, 0), (1, 0.2, 0.2))
        self.line(o, o + (0, size, 0), (0.2, 1, 0.2))
        self.line(o, o + (0, 0, size), (0.3, 0.4, 1))
    #----------------------------------------------------------------#
    def cross(self, p, size:float=0.2, color=(1.0, 1.0, 0.2)):
        p = np.asarray(p, dtype=float)
        for axis in np.eye(3):
            self.line(p - axis * size, p + axis * size, color)
    #----------------------------------------------------------------#
    def ray(self, origin, direction, length:float=5.0, color=(1.0, 0.5, 0.1)):
        o, d = np.asarray(origin, float), np.asarray(direction, float)
        self.line(o, o + d / max(np.linalg.norm(d), 1e-9) * length, color)
    #----------------------------------------------------------------#
    def grid(self, half_size:int=10, step:float=1.0, y:float=0.0, color=(0.28, 0.30, 0.36)):
        extent = half_size * step
        for i in range(-half_size, half_size + 1):
            self.line((i * step, y, -extent), (i * step, y, extent), color)
            self.line((-extent, y, i * step), (extent, y, i * step), color)
    #============================================================#
    def consume(self) -> np.ndarray:
        data = np.array(self._vertices, dtype=np.float32).reshape(-1, 6)
        self._vertices.clear()
        return data
#============================================================#
