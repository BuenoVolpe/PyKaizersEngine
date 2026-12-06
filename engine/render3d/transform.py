import math
import numpy as np
#============================================================#
from engine.render3d import math3d as m3
from engine.render3d.math3d import vec3
#============================================================#
class Transform:
    #============================================================#
    # position / rotation (radians: pitch, yaw, roll) / scale, with an optional parent Transform.
    # The arrays are mutable: `t.position[1] += 1` works (matrices are cached by value, not by setter).
    #============================================================#
    def __init__(self, position=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), parent:"Transform|None"=None):
        #------------------------------------------------------------#
        self._position = vec3(position)
        self._rotation = vec3(rotation)
        self._scale = vec3(scale)
        self.parent:Transform|None = parent
        #------------------------------------------------------------#
        self._key:tuple|None = None
        self._local:np.ndarray|None = None
    #============================================================#
    @property
    def position(self) -> np.ndarray: return self._position
    @position.setter
    def position(self, value): self._position = vec3(value)
    #----------------------------------------------------------------#
    @property
    def rotation(self) -> np.ndarray: return self._rotation
    @rotation.setter
    def rotation(self, value): self._rotation = vec3(value)
    #----------------------------------------------------------------#
    @property
    def scale(self) -> np.ndarray: return self._scale
    @scale.setter
    def scale(self, value): self._scale = vec3(value)
    #----------------------------------------------------------------#
    @property
    def rotation_degrees(self) -> np.ndarray: return np.degrees(self._rotation)
    @rotation_degrees.setter
    def rotation_degrees(self, value): self._rotation = np.radians(vec3(value))
    #============================================================#
    def local_matrix(self) -> np.ndarray:
        #------------------------------------------------------------#
        key = (*self._position.tolist(), *self._rotation.tolist(), *self._scale.tolist())
        if key != self._key or self._local is None:
            self._local = m3.compose(self._position, self._rotation, self._scale)
            self._key = key
        return self._local
    #----------------------------------------------------------------#
    def world_matrix(self) -> np.ndarray:
        local = self.local_matrix()
        return self.parent.world_matrix() @ local if self.parent is not None else local
    #----------------------------------------------------------------#
    def inverse_world_matrix(self) -> np.ndarray:
        return np.linalg.inv(self.world_matrix())
    #============================================================#
    @property
    def world_position(self) -> np.ndarray: return self.world_matrix()[:3, 3].copy()
    #----------------------------------------------------------------#
    @property
    def forward(self) -> np.ndarray: return m3.normalize(-self.world_matrix()[:3, 2])
    @property
    def right(self) -> np.ndarray: return m3.normalize(self.world_matrix()[:3, 0])
    @property
    def up(self) -> np.ndarray: return m3.normalize(self.world_matrix()[:3, 1])
    #============================================================#
    def translate(self, delta):
        self._position = self._position + vec3(delta)
        return self
    #----------------------------------------------------------------#
    def move_local(self, delta):
        # move along the node's own axes (right, up, back), ignoring the parent.
        r = m3.rotation_euler(*self._rotation)
        self._position = self._position + r[:3, :3] @ vec3(delta)
        return self
    #----------------------------------------------------------------#
    def rotate(self, pitch:float=0.0, yaw:float=0.0, roll:float=0.0):
        self._rotation = self._rotation + np.array([pitch, yaw, roll])
        return self
    #----------------------------------------------------------------#
    def look_at(self, target):
        # Points forward (-Z) at a world-space target (assumes no rotated parent).
        direction = vec3(target) - self.world_position
        if float(np.linalg.norm(direction)) < m3.EPS:
            return self
        pitch, yaw = m3.euler_from_direction(direction)
        self._rotation = np.array([pitch, yaw, 0.0])
        return self
#============================================================#
