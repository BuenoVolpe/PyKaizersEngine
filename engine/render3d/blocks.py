"""BlockBuilder: build blocky levels (boxes, floors, walls, stairs) with matching collision and efficient rendering.

* every box adds a collider to a CollisionWorld AND a visual part;
* visuals are merged per (material, chunk) into a few Node3D: few draw calls, good frustum culling and
  correct nearest-light selection (a 100 m level is NOT one giant mesh);
* UVs use WORLD coordinates (`tile` meters per texture repeat), so textures never stretch and neighbouring
  boxes line up.
Pure numpy: usable (and testable) without a window.
"""
import math
import numpy as np
#============================================================#
from engine.physics3d import AABB, CollisionWorld
from engine.render3d import math3d as m3
from engine.render3d.material import Material, DEFAULT_MATERIAL
from engine.render3d.mesh import MeshData, _FACES
from engine.render3d.scene import Node3D
#============================================================#
def box_mesh(minimum, maximum, tile:float=2.0) -> MeshData:
    # A box in WORLD space (not centered at the origin) with world-aligned UVs.
    #------------------------------------------------------------#
    lo, hi = m3.vec3(minimum), m3.vec3(maximum)
    center, half = (lo + hi) / 2.0, (hi - lo) / 2.0
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    positions, normals, uvs, indices = [], [], [], []
    for n, u, v in _FACES:
        n, u, v = m3.vec3(n), m3.vec3(u), m3.vec3(v)
        base = len(positions)
        for a, b in corners:
            point = center + (n + u * a + v * b) * half       # n pushes to the face, u/v span it (all axis-aligned)
            positions.append(point)
            normals.append(n)
            uvs.append((float(point @ u) / tile, float(point @ v) / tile))
        indices += [base, base + 1, base + 2, base, base + 2, base + 3]
    return MeshData(positions, indices, normals, uvs, name="block")
#============================================================#
_DIRECTIONS = {"+x": (0, 1.0), "-x": (0, -1.0), "+z": (2, 1.0), "-z": (2, -1.0)}
#============================================================#
class BlockBuilder:
    #============================================================#
    def __init__(self, world:CollisionWorld|None=None, chunk_size:float=10.0, tile:float=2.0):
        self.world = world if world is not None else CollisionWorld()
        self.chunk_size = float(chunk_size)
        self.tile = float(tile)
        self._parts:dict = {}
        self._materials:dict = {}
        self.box_count:int = 0
    #============================================================#
    def box(self, minimum, maximum, material:Material|None=None, collide:bool=True, solid:bool=True, tag=None, tile:float|None=None):
        #------------------------------------------------------------#
        # Axis-aligned box between two corners. Returns the StaticBox (or None when collide=False).
        lo = np.minimum(m3.vec3(minimum), m3.vec3(maximum))
        hi = np.maximum(m3.vec3(minimum), m3.vec3(maximum))
        material = material or DEFAULT_MATERIAL
        self._materials[id(material)] = material
        tile = tile or self.tile
        #------------------------------------------------------------#
        cuts = []                                       # split the VISUAL along chunk borders
        for axis in range(3):
            first, last = math.floor(lo[axis] / self.chunk_size) + 1, math.ceil(hi[axis] / self.chunk_size) - 1
            edges = [lo[axis]] + [k * self.chunk_size for k in range(first, last + 1) if lo[axis] < k * self.chunk_size < hi[axis]] + [hi[axis]]
            cuts.append(list(zip(edges[:-1], edges[1:])))
        for x0, x1 in cuts[0]:
            for y0, y1 in cuts[1]:
                for z0, z1 in cuts[2]:
                    piece_min, piece_max = np.array([x0, y0, z0]), np.array([x1, y1, z1])
                    chunk = tuple(int(c) for c in np.floor((piece_min + piece_max) / 2.0 / self.chunk_size))
                    self._parts.setdefault((id(material), chunk), []).append(box_mesh(piece_min, piece_max, tile))
        self.box_count += 1
        return self.world.add(AABB(lo, hi), tag if tag is not None else material.name, solid) if collide else None
    #----------------------------------------------------------------#
    def box_center(self, center, size, material:Material|None=None, **options):
        half = m3.vec3(size) / 2.0
        return self.box(m3.vec3(center) - half, m3.vec3(center) + half, material, **options)
    #----------------------------------------------------------------#
    def stairs(self, origin, direction:str, steps:int, rise:float, run:float, width:float,
               material:Material|None=None, descending:bool=False, fill_to:float|None=None, **options) -> list:
        #------------------------------------------------------------#
        # A flight of `steps` solid steps. `origin` = (x, y, z): the first step's near edge on the lateral
        # CENTER line, `y` = the floor level you start from.
        #   ascending : step i top = y + rise*(i+1)           (fill_to default: y)
        #   descending: step i top = y - rise*(i+1)           (set fill_to to the floor at the bottom)
        # direction: "+x" "-x" "+z" "-z" (the way you walk). Tip: keep `rise` <= the controller's step_height.
        axis, sign = _DIRECTIONS[direction]
        lateral = 2 if axis == 0 else 0
        origin = m3.vec3(origin)
        bottom = origin[1] if fill_to is None else fill_to
        boxes = []
        for i in range(int(steps)):
            top = origin[1] + (-1.0 if descending else 1.0) * rise * (i + 1)
            near, far = origin[axis] + sign * run * i, origin[axis] + sign * run * (i + 1)
            lo, hi = np.zeros(3), np.zeros(3)
            lo[axis], hi[axis] = min(near, far), max(near, far)
            lo[lateral], hi[lateral] = origin[lateral] - width / 2.0, origin[lateral] + width / 2.0
            lo[1], hi[1] = min(bottom, top), max(bottom, top)
            if hi[1] - lo[1] < 1e-6:
                continue
            boxes.append(self.box(lo, hi, material, **options))
        return boxes
    #============================================================#
    def build(self, scene, name:str="blocks") -> list:
        #------------------------------------------------------------#
        # Merge the parts into Node3D (one per material per chunk) and add them to the scene.
        nodes = []
        for (material_id, chunk), parts in self._parts.items():
            center = (np.array(chunk, dtype=float) + 0.5) * self.chunk_size
            mesh = MeshData.merge([(part, m3.translation(-center)) for part in parts], f"{name}.{chunk}")
            node = Node3D(f"{name}.{self._materials[material_id].name}.{chunk[0]}.{chunk[1]}.{chunk[2]}", mesh,
                          self._materials[material_id], position=center)
            nodes.append(scene.add(node))
        self._parts.clear()
        return nodes
#============================================================#
