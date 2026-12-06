import math
from dataclasses import dataclass, field
import numpy as np
#============================================================#
from engine.physics3d.aabb import AABB, ray_aabb
#============================================================#
@dataclass
class StaticBox:
    aabb:AABB
    tag:object = None
    enabled:bool = True
    solid:bool = True            # solid=False -> trigger volume (found by overlap()/raycast, never blocks movement)
#----------------------------------------------------------------#
@dataclass
class RayHit:
    distance:float
    point:np.ndarray
    normal:np.ndarray
    box:StaticBox
#----------------------------------------------------------------#
@dataclass
class MoveResult:
    position:np.ndarray                       # new box center
    hit_x:bool = False
    hit_y:bool = False
    hit_z:bool = False
    on_ground:bool = False                    # was moving down and got stopped
    on_ceiling:bool = False
    boxes:list = field(default_factory=list)  # boxes that blocked the movement
#============================================================#
class CollisionWorld:
    #============================================================#
    # Static boxes in a spatial hash. Use `tag` to store anything (a node, a string, a dict).
    #============================================================#
    def __init__(self, cell_size:float=4.0):
        self.cell_size = float(cell_size)
        self._cells:dict = {}
        self._boxes:list = []
        self._arrays = None            # cached (mins, maxs, boxes) for raycasts
    #============================================================#
    def add(self, aabb:AABB, tag=None, solid:bool=True) -> StaticBox:
        box = StaticBox(aabb.copy(), tag, True, solid)
        self._boxes.append(box)
        for cell in self._cells_of(box.aabb):
            self._cells.setdefault(cell, []).append(box)
        self._arrays = None
        return box
    #----------------------------------------------------------------#
    def add_box(self, center, size, tag=None, solid:bool=True) -> StaticBox:
        return self.add(AABB.from_center_size(center, size), tag, solid)
    #----------------------------------------------------------------#
    def remove(self, box:StaticBox) -> bool:
        if box not in self._boxes:
            return False
        self._boxes.remove(box)
        for cell in self._cells_of(box.aabb):
            if box in self._cells.get(cell, []):
                self._cells[cell].remove(box)
        self._arrays = None
        return True
    #----------------------------------------------------------------#
    def clear(self):
        self._cells.clear(); self._boxes.clear(); self._arrays = None
    #----------------------------------------------------------------#
    def __len__(self): return len(self._boxes)
    @property
    def boxes(self) -> list: return list(self._boxes)
    #============================================================#
    def _cells_of(self, aabb:AABB):
        lo = np.floor(aabb.min / self.cell_size).astype(int)
        hi = np.floor(aabb.max / self.cell_size).astype(int)
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    yield (x, y, z)
    #----------------------------------------------------------------#
    def overlap(self, aabb:AABB, solid_only:bool=False) -> list:
        # Boxes overlapping `aabb`.
        found, seen = [], set()
        for cell in self._cells_of(aabb):
            for box in self._cells.get(cell, ()):
                if id(box) in seen or not box.enabled or (solid_only and not box.solid):
                    continue
                seen.add(id(box))
                if aabb.intersects(box.aabb):
                    found.append(box)
        return found
    #----------------------------------------------------------------#
    def point_inside(self, point) -> list:
        return [b for b in self.overlap(AABB(point, point).expanded(1e-6)) ]
    #============================================================#
    def depenetrate(self, aabb:AABB, iterations:int=4) -> np.ndarray:
        #------------------------------------------------------------#
        # Pushes `aabb` OUT of any solid box it overlaps, along the axis of least penetration.
        # Safety net: normal movement never overlaps, but spawning/teleporting inside a block would otherwise
        # leave a character stuck. Returns the total correction (the box is modified in place).
        total = np.zeros(3)
        for _ in range(iterations):
            boxes = self.overlap(aabb, solid_only=True)
            if not boxes:
                break
            other = boxes[0].aabb
            push_up = other.max - aabb.min                      # move toward +axis
            push_down = aabb.max - other.min                    # move toward -axis
            candidates = np.concatenate([push_up, push_down])
            index = int(np.argmin(candidates))
            axis, sign = index % 3, (1.0 if index < 3 else -1.0)
            amount = sign * candidates[index]
            aabb.min[axis] += amount
            aabb.max[axis] += amount
            total[axis] += amount
        return total
    #----------------------------------------------------------------#
    def move_and_slide(self, aabb:AABB, delta, max_step:float=0.4) -> MoveResult:
        #------------------------------------------------------------#
        # Moves `aabb` by `delta`, one axis at a time (X, Z, then Y), stopping at solid boxes.
        # The movement is split in sub-steps no larger than `max_step` so fast movers do not tunnel.
        # `aabb` is NOT modified: use result.position (the new center).
        #------------------------------------------------------------#
        delta = np.asarray(delta, dtype=np.float64)
        box = aabb.copy()
        self.depenetrate(box)
        result = MoveResult(position=box.center)
        steps = max(1, int(math.ceil(float(np.max(np.abs(delta))) / max_step)))
        part = delta / steps
        #------------------------------------------------------------#
        for _ in range(steps):
            for axis in (0, 2, 1):
                d = float(part[axis])
                if d == 0.0:
                    continue
                box.min[axis] += d
                box.max[axis] += d
                blocked = False
                for other in self.overlap(box, solid_only=True):
                    if not box.intersects(other.aabb):          # an earlier push may already have cleared this box
                        continue
                    # always resolve in the direction we were MOVING (d is never modified inside this loop)
                    shift = (other.aabb.min[axis] - box.max[axis]) if d > 0 else (other.aabb.max[axis] - box.min[axis])
                    if (d > 0 and shift > 0.0) or (d < 0 and shift < 0.0):
                        continue                                # would push us further along the movement: ignore
                    box.min[axis] += shift
                    box.max[axis] += shift
                    blocked = True
                    if other not in result.boxes:
                        result.boxes.append(other)
                    if axis == 0: result.hit_x = True
                    elif axis == 2: result.hit_z = True
                    else:
                        result.hit_y = True
                        if d < 0: result.on_ground = True
                        else: result.on_ceiling = True
                if blocked:
                    part[axis] = 0.0                            # stop moving on this axis for the remaining sub-steps
        #------------------------------------------------------------#
        result.position = box.center
        return result
    #============================================================#
    def _packed(self):
        if self._arrays is None:
            boxes = [b for b in self._boxes if b.enabled]
            mins = np.array([b.aabb.min for b in boxes]).reshape(-1, 3)
            maxs = np.array([b.aabb.max for b in boxes]).reshape(-1, 3)
            self._arrays = (mins, maxs, boxes)
        return self._arrays
    #----------------------------------------------------------------#
    def raycast(self, origin, direction, max_distance:float=100.0, solid_only:bool=True) -> RayHit|None:
        #------------------------------------------------------------#
        # Closest box hit by the ray (vectorized slab test over all boxes).
        origin = np.asarray(origin, dtype=np.float64)
        direction = np.asarray(direction, dtype=np.float64)
        length = float(np.linalg.norm(direction))
        if length < 1e-12:
            return None
        direction = direction / length
        mins, maxs, boxes = self._packed()
        if not boxes:
            return None
        #------------------------------------------------------------#
        with np.errstate(divide="ignore", invalid="ignore"):
            t1 = (mins - origin) / direction
            t2 = (maxs - origin) / direction
        parallel = np.abs(direction) < 1e-12
        outside = parallel & ((origin < mins) | (origin > maxs))
        t1 = np.where(parallel, -np.inf, t1)
        t2 = np.where(parallel, np.inf, t2)
        near, far = np.minimum(t1, t2), np.maximum(t1, t2)
        t_near, t_far = near.max(axis=1), far.min(axis=1)
        valid = ~outside.any(axis=1) & (t_far >= np.maximum(t_near, 0.0)) & (t_near <= max_distance)
        if solid_only:
            valid &= np.array([b.solid for b in boxes])
        if not valid.any():
            return None
        candidates = np.where(valid, np.maximum(t_near, 0.0), np.inf)
        index = int(np.argmin(candidates))
        distance = float(candidates[index])
        hit = ray_aabb(origin, direction, boxes[index].aabb, max_distance)
        normal = hit[1] if hit else np.zeros(3)
        return RayHit(distance, origin + direction * distance, normal, boxes[index])
#============================================================#
