"""Pure-numpy 3D math (no pygame / OpenGL imports, so it can be unit-tested headless).

Conventions
-----------
* Right-handed, Y up, camera looks down -Z, 1 unit = 1 meter.
* Column-vector matrices: ``clip = projection @ view @ model @ vertex``.
* Rotations are Euler angles in radians: ``(pitch, yaw, roll)`` = rotation around (X, Y, Z),
  composed as ``Ry(yaw) @ Rx(pitch) @ Rz(roll)``. Positive yaw turns left, positive pitch looks up.
"""
import math
import numpy as np
#============================================================#
EPS = 1e-9
#============================================================#
# vectors
#============================================================#
def vec3(x=0.0, y=None, z=None) -> np.ndarray:
    # vec3(1, 2, 3) | vec3((1, 2, 3)) | vec3(pygame.Vector3) | vec3(5) -> (5, 5, 5)
    if y is None and z is None:
        if isinstance(x, (int, float, np.floating, np.integer)):
            return np.array([x, x, x], dtype=np.float64)
        values = [float(v) for v in x]
        if len(values) < 3:
            raise ValueError("vec3 needs 3 components")
        return np.array(values[:3], dtype=np.float64)
    return np.array([x, 0.0 if y is None else y, 0.0 if z is None else z], dtype=np.float64)
#----------------------------------------------------------------#
def normalize(v) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64)
    length = float(np.linalg.norm(v))
    return v / length if length > EPS else np.zeros_like(v)
#----------------------------------------------------------------#
def clamp(value, low, high):
    return max(low, min(high, value))
#----------------------------------------------------------------#
def lerp(a, b, t):
    return a + (b - a) * t
#----------------------------------------------------------------#
def euler_from_direction(direction) -> tuple:
    # direction -> (pitch, yaw) so that the node's forward (-Z) points along it.
    d = normalize(direction)
    pitch = math.asin(clamp(float(d[1]), -1.0, 1.0))
    yaw = math.atan2(-float(d[0]), -float(d[2]))
    return pitch, yaw
#============================================================#
# matrices (4x4, float64)
#============================================================#
def identity() -> np.ndarray:
    return np.eye(4, dtype=np.float64)
#----------------------------------------------------------------#
def translation(v) -> np.ndarray:
    m = identity()
    m[:3, 3] = vec3(v)
    return m
#----------------------------------------------------------------#
def scaling(v) -> np.ndarray:
    m = identity()
    m[0, 0], m[1, 1], m[2, 2] = vec3(v)
    return m
#----------------------------------------------------------------#
def rotation_x(a:float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    m = identity()
    m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c
    return m
#----------------------------------------------------------------#
def rotation_y(a:float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    m = identity()
    m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    return m
#----------------------------------------------------------------#
def rotation_z(a:float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    m = identity()
    m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c
    return m
#----------------------------------------------------------------#
def rotation_euler(pitch:float, yaw:float, roll:float=0.0) -> np.ndarray:
    return rotation_y(yaw) @ rotation_x(pitch) @ rotation_z(roll)
#----------------------------------------------------------------#
def compose(position, rotation, scale) -> np.ndarray:
    # T @ R @ S
    m = rotation_euler(rotation[0], rotation[1], rotation[2])
    m[:3, 0] *= scale[0]
    m[:3, 1] *= scale[1]
    m[:3, 2] *= scale[2]
    m[:3, 3] = position
    return m
#----------------------------------------------------------------#
def perspective(fov_deg:float, aspect:float, near:float, far:float) -> np.ndarray:
    f = 1.0 / math.tan(math.radians(fov_deg) / 2.0)
    m = np.zeros((4, 4), dtype=np.float64)
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = 2.0 * far * near / (near - far)
    m[3, 2] = -1.0
    return m
#----------------------------------------------------------------#
def orthographic(left:float, right:float, bottom:float, top:float, near:float, far:float) -> np.ndarray:
    m = identity()
    m[0, 0] = 2.0 / (right - left)
    m[1, 1] = 2.0 / (top - bottom)
    m[2, 2] = -2.0 / (far - near)
    m[0, 3] = -(right + left) / (right - left)
    m[1, 3] = -(top + bottom) / (top - bottom)
    m[2, 3] = -(far + near) / (far - near)
    return m
#----------------------------------------------------------------#
def look_at(eye, target, up=(0.0, 1.0, 0.0)) -> np.ndarray:
    eye, target, up = vec3(eye), vec3(target), vec3(up)
    f = normalize(target - eye)
    if float(np.linalg.norm(f)) < EPS:
        return identity()
    s = np.cross(f, up)
    if float(np.linalg.norm(s)) < EPS:          # looking straight along 'up'
        s = np.cross(f, np.array([0.0, 0.0, 1.0]))
    s = normalize(s)
    u = np.cross(s, f)
    m = identity()
    m[0, :3], m[1, :3], m[2, :3] = s, u, -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m
#----------------------------------------------------------------#
def normal_matrix(model:np.ndarray) -> np.ndarray:
    try:
        return np.linalg.inv(model[:3, :3]).T
    except np.linalg.LinAlgError:
        return np.eye(3)
#----------------------------------------------------------------#
def transform_point(m:np.ndarray, p) -> np.ndarray:
    p = vec3(p)
    return m[:3, :3] @ p + m[:3, 3]
#----------------------------------------------------------------#
def transform_direction(m:np.ndarray, d) -> np.ndarray:
    return m[:3, :3] @ vec3(d)
#----------------------------------------------------------------#
def max_scale(m:np.ndarray) -> float:
    return float(np.max(np.linalg.norm(m[:3, :3], axis=0)))
#----------------------------------------------------------------#
def to_gl(m:np.ndarray) -> bytes:
    # numpy is row-major, OpenGL expects column-major: write the transpose.
    return np.ascontiguousarray(m.T, dtype=np.float32).tobytes()
#============================================================#
# frustum
#============================================================#
def frustum_planes(view_proj:np.ndarray) -> np.ndarray:
    # 6 normalized planes (a, b, c, d); a point is inside when a*x + b*y + c*z + d >= 0.
    m = view_proj
    planes = np.stack([
        m[3] + m[0], m[3] - m[0],
        m[3] + m[1], m[3] - m[1],
        m[3] + m[2], m[3] - m[2],
    ])
    lengths = np.linalg.norm(planes[:, :3], axis=1, keepdims=True)
    return planes / np.maximum(lengths, EPS)
#----------------------------------------------------------------#
def sphere_in_frustum(planes:np.ndarray, center, radius:float) -> bool:
    distances = planes[:, :3] @ np.asarray(center, dtype=np.float64) + planes[:, 3]
    return bool(np.all(distances >= -radius))
#============================================================#
