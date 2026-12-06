import numpy as np
#============================================================#
class AABB:
    #============================================================#
    # Axis-aligned box: `min` and `max` corners (float64 arrays).
    #============================================================#
    __slots__ = ("min", "max")
    #----------------------------------------------------------------#
    def __init__(self, minimum, maximum):
        self.min = np.array(minimum, dtype=np.float64)
        self.max = np.array(maximum, dtype=np.float64)
    #----------------------------------------------------------------#
    @classmethod
    def from_center_size(cls, center, size) -> "AABB":
        center = np.array(center, dtype=np.float64)
        half = np.array(size, dtype=np.float64) / 2.0
        return cls(center - half, center + half)
    #============================================================#
    @property
    def center(self) -> np.ndarray: return (self.min + self.max) / 2.0
    @property
    def size(self) -> np.ndarray: return self.max - self.min
    @property
    def half(self) -> np.ndarray: return (self.max - self.min) / 2.0
    #----------------------------------------------------------------#
    def copy(self) -> "AABB": return AABB(self.min, self.max)
    def translated(self, delta) -> "AABB": return AABB(self.min + delta, self.max + delta)
    def expanded(self, amount) -> "AABB": return AABB(self.min - amount, self.max + amount)
    #----------------------------------------------------------------#
    def move_to_center(self, center):
        half = self.half
        self.min, self.max = np.array(center, np.float64) - half, np.array(center, np.float64) + half
    #----------------------------------------------------------------#
    def intersects(self, other:"AABB", eps:float=1e-9) -> bool:
        return bool(np.all(self.min < other.max - eps) and np.all(self.max > other.min + eps))
    #----------------------------------------------------------------#
    def contains_point(self, p) -> bool:
        p = np.asarray(p, dtype=np.float64)
        return bool(np.all(p >= self.min) and np.all(p <= self.max))
    #----------------------------------------------------------------#
    def corners(self) -> np.ndarray:
        lo, hi = self.min, self.max
        return np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    #----------------------------------------------------------------#
    def __repr__(self): return f"AABB(min={self.min.tolist()}, max={self.max.tolist()})"
#============================================================#
def ray_aabb(origin, direction, box:AABB, max_distance:float=float("inf")):
    # Slab test. Returns (distance, normal) or None. Origin inside the box -> (0.0, zeros).
    #------------------------------------------------------------#
    origin = np.asarray(origin, dtype=np.float64)
    direction = np.asarray(direction, dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = (box.min - origin) / direction
        t2 = (box.max - origin) / direction
    #------------------------------------------------------------#
    parallel = np.abs(direction) < 1e-12
    if np.any(parallel & ((origin < box.min) | (origin > box.max))):
        return None
    t1 = np.where(parallel, -np.inf, t1)
    t2 = np.where(parallel, np.inf, t2)
    near, far = np.minimum(t1, t2), np.maximum(t1, t2)
    t_near, t_far = float(near.max()), float(far.min())
    if t_far < max(t_near, 0.0) or t_near > max_distance:
        return None
    if t_near < 0.0:
        return 0.0, np.zeros(3)
    axis = int(np.argmax(near))
    normal = np.zeros(3)
    normal[axis] = -np.sign(direction[axis])
    return t_near, normal
#============================================================#
