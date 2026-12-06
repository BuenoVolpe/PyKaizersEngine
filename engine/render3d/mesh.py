import math
from pathlib import Path
import numpy as np
#============================================================#
from engine.render3d import math3d as m3
from engine.render3d.math3d import vec3
#============================================================#
# Vertex layout sent to the GPU (interleaved float32): position(3) normal(3) uv(2) color(4) = 12 floats.
VERTEX_FLOATS = 12
VERTEX_FORMAT = "3f 3f 2f 4f"
VERTEX_ATTRIBUTES = ("in_position", "in_normal", "in_uv", "in_color")
#============================================================#
class MeshData:
    #============================================================#
    # CPU-side triangle mesh. Counter-clockwise triangles face outward (OpenGL default).
    # Change the arrays and call `touch()` so the renderer uploads the mesh again.
    #============================================================#
    def __init__(self, positions, indices, normals=None, uvs=None, colors=None, name:str="mesh"):
        #------------------------------------------------------------#
        self.name = name
        self.positions = np.asarray(positions, dtype=np.float32).reshape(-1, 3)
        self.indices = np.asarray(indices, dtype=np.uint32).reshape(-1)
        if len(self.indices) % 3:
            raise ValueError("MeshData indices must describe triangles (multiple of 3)")
        count = len(self.positions)
        if len(self.indices) and int(self.indices.max()) >= count:
            raise ValueError("MeshData index out of range")
        #------------------------------------------------------------#
        self.uvs = np.zeros((count, 2), np.float32) if uvs is None else np.asarray(uvs, np.float32).reshape(-1, 2)
        self.colors = np.ones((count, 4), np.float32) if colors is None else np.asarray(colors, np.float32).reshape(-1, 4)
        self.normals = np.zeros((count, 3), np.float32)
        if normals is None:
            self.compute_normals()
        else:
            self.normals = np.asarray(normals, np.float32).reshape(-1, 3)
        #------------------------------------------------------------#
        self.version:int = 0
        self._bounds = None
        self.default_material = None      # optional Material used when a Node3D has none (e.g. a model's own texture)
    #============================================================#
    @property
    def vertex_count(self) -> int: return len(self.positions)
    @property
    def triangle_count(self) -> int: return len(self.indices) // 3
    #----------------------------------------------------------------#
    def touch(self):
        self.version += 1
        self._bounds = None
    #============================================================#
    def vertex_data(self) -> bytes:
        data = np.concatenate([self.positions, self.normals, self.uvs, self.colors], axis=1)
        return np.ascontiguousarray(data, dtype=np.float32).tobytes()
    #----------------------------------------------------------------#
    def index_data(self) -> bytes:
        return np.ascontiguousarray(self.indices, dtype=np.uint32).tobytes()
    #============================================================#
    def triangles(self) -> np.ndarray:
        return self.positions[self.indices.reshape(-1, 3)]
    #----------------------------------------------------------------#
    def bounds(self) -> tuple:
        if self._bounds is None:
            if len(self.positions) == 0:
                self._bounds = (np.zeros(3), np.zeros(3))
            else:
                self._bounds = (self.positions.min(axis=0).astype(np.float64), self.positions.max(axis=0).astype(np.float64))
        return self._bounds
    #----------------------------------------------------------------#
    def bounding_sphere(self) -> tuple:
        low, high = self.bounds()
        center = (low + high) / 2.0
        return center, float(np.linalg.norm(high - center))
    #============================================================#
    def compute_normals(self, smooth:bool=True):
        #------------------------------------------------------------#
        # smooth=True averages the face normals that share a vertex.
        tri = self.indices.reshape(-1, 3)
        p = self.positions.astype(np.float64)
        face = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
        normals = np.zeros((len(p), 3), np.float64)
        for corner in range(3):
            np.add.at(normals, tri[:, corner], face)
        lengths = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = np.where(lengths > m3.EPS, normals / np.maximum(lengths, m3.EPS), np.array([0.0, 1.0, 0.0]))
        self.normals = normals.astype(np.float32)
        return self
    #----------------------------------------------------------------#
    def flat_shaded(self) -> "MeshData":
        # One vertex per triangle corner with the face normal: hard edges (faceted look).
        tri = self.indices
        mesh = MeshData(self.positions[tri], np.arange(len(tri)), None, self.uvs[tri], self.colors[tri], self.name)
        return mesh
    #----------------------------------------------------------------#
    def flip_winding(self) -> "MeshData":
        tri = self.indices.reshape(-1, 3)[:, [0, 2, 1]]
        self.indices = np.ascontiguousarray(tri.reshape(-1), dtype=np.uint32)
        self.normals = -self.normals
        self.touch()
        return self
    #----------------------------------------------------------------#
    def set_color(self, color) -> "MeshData":
        c = list(color) + [1.0] * (4 - len(color))
        self.colors[:] = np.array(c[:4], np.float32)
        self.touch()
        return self
    #============================================================#
    def transformed(self, matrix:np.ndarray) -> "MeshData":
        #------------------------------------------------------------#
        p = self.positions.astype(np.float64) @ matrix[:3, :3].T + matrix[:3, 3]
        n = self.normals.astype(np.float64) @ m3.normal_matrix(matrix).T
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), m3.EPS)
        indices = self.indices
        if np.linalg.det(matrix[:3, :3]) < 0:            # mirrored -> keep faces outward
            indices = self.indices.reshape(-1, 3)[:, [0, 2, 1]].reshape(-1)
        return MeshData(p, indices, n, self.uvs.copy(), self.colors.copy(), self.name)
    #----------------------------------------------------------------#
    @staticmethod
    def merge(parts, name:str="merged") -> "MeshData":
        # parts: iterable of MeshData or (MeshData, 4x4 matrix). Produces ONE mesh = ONE draw call.
        #------------------------------------------------------------#
        positions, normals, uvs, colors, indices = [], [], [], [], []
        offset = 0
        for part in parts:
            mesh, matrix = part if isinstance(part, tuple) else (part, None)
            if matrix is not None:
                mesh = mesh.transformed(matrix)
            positions.append(mesh.positions); normals.append(mesh.normals)
            uvs.append(mesh.uvs); colors.append(mesh.colors)
            indices.append(mesh.indices + offset)
            offset += mesh.vertex_count
        if not positions:
            return MeshData(np.zeros((0, 3)), np.zeros(0), name=name)
        return MeshData(np.concatenate(positions), np.concatenate(indices), np.concatenate(normals),
                        np.concatenate(uvs), np.concatenate(colors), name)
#============================================================#
def fit(mesh:MeshData, scale:float=1.0, center:bool=False, height:float|None=None, ground:bool=False) -> MeshData:
    #------------------------------------------------------------#
    # In-place placement helper used by the OBJ/glTF loaders (and available for your own meshes):
    #   scale   multiply all positions
    #   height  scale so the mesh is exactly this tall (Y extent), e.g. a character of 1.8 m
    #   center  move the bounding-box center to the origin
    #   ground  center X/Z on the origin and put the lowest point at y = 0 (feet on the floor)
    positions = mesh.positions.astype(np.float64) * float(scale)
    if height:
        extent = float(positions[:, 1].max() - positions[:, 1].min())
        if extent > m3.EPS:
            positions *= float(height) / extent
    if center:
        positions -= (positions.min(axis=0) + positions.max(axis=0)) / 2.0
    if ground:
        low, high = positions.min(axis=0), positions.max(axis=0)
        positions -= np.array([(low[0] + high[0]) / 2.0, low[1], (low[2] + high[2]) / 2.0])
    mesh.positions = positions.astype(np.float32)
    mesh.touch()
    return mesh
#============================================================#
# primitives
#============================================================#
def _fix_winding(positions, indices, normals) -> np.ndarray:
    # Swap triangles whose geometric normal disagrees with the vertex normals.
    tri = indices.reshape(-1, 3)
    p = positions.astype(np.float64)
    face = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    average = normals[tri].sum(axis=1)
    wrong = np.einsum("ij,ij->i", face, average) < 0
    tri = tri.copy()
    tri[wrong] = tri[wrong][:, [0, 2, 1]]
    return tri.reshape(-1)
#============================================================#
_FACES = (  # (normal, u, v) with u x v = normal
    ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    ((0, 1, 0), (1, 0, 0), (0, 0, -1)),
    ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
    ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
)
#----------------------------------------------------------------#
def cube(size=1.0, uv_scale:float=1.0, tile:float|None=None) -> MeshData:
    # Box centered at the origin. `size` is a number or (x, y, z). 24 vertices (hard edges).
    # uv_scale: texture repeats per face. tile: if given, UVs follow WORLD size instead (one texture
    # repeat every `tile` units), so big walls/floors are not stretched.
    #------------------------------------------------------------#
    size = vec3(size)
    positions, normals, uvs, indices = [], [], [], []
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    texcoords = ((0, 0), (1, 0), (1, 1), (0, 1))
    for n, u, v in _FACES:
        n, u, v = vec3(n), vec3(u), vec3(v)
        base = len(positions)
        su, sv = (float(np.abs(u) @ size) / tile, float(np.abs(v) @ size) / tile) if tile else (uv_scale, uv_scale)
        for (a, b), uv in zip(corners, texcoords):
            positions.append((n * 0.5 + u * (a * 0.5) + v * (b * 0.5)) * size)
            normals.append(n)
            uvs.append((uv[0] * su, uv[1] * sv))
        indices += [base, base + 1, base + 2, base, base + 2, base + 3]
    return MeshData(positions, indices, normals, uvs, name="cube")
#----------------------------------------------------------------#
def quad(width:float=1.0, height:float=1.0, uv_scale:float=1.0) -> MeshData:
    # Vertical quad facing +Z (use it for billboards, signs, water walls...).
    w, h = width / 2, height / 2
    return MeshData([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [0, 1, 2, 0, 2, 3],
                    [(0, 0, 1)] * 4, [(0, 0), (uv_scale, 0), (uv_scale, uv_scale), (0, uv_scale)], name="quad")
#----------------------------------------------------------------#
def plane(size=10.0, subdivisions:int=1, uv_scale:float=1.0) -> MeshData:
    # Horizontal plane centered at the origin facing +Y. size: number or (x, z). UVs tile `uv_scale` times.
    #------------------------------------------------------------#
    sx, sz = (size, size) if isinstance(size, (int, float)) else (size[0], size[1])
    n = max(1, int(subdivisions))
    positions, uvs, indices = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            fx, fz = i / n, j / n
            positions.append(((fx - 0.5) * sx, 0.0, (0.5 - fz) * sz))
            uvs.append((fx * uv_scale, fz * uv_scale))
    row = n + 1
    for j in range(n):
        for i in range(n):
            a = j * row + i
            indices += [a, a + 1, a + row + 1, a, a + row + 1, a + row]
    mesh = MeshData(positions, indices, [(0, 1, 0)] * len(positions), uvs, name="plane")
    mesh.indices = _fix_winding(mesh.positions, mesh.indices, mesh.normals)
    return mesh
#----------------------------------------------------------------#
def sphere(radius:float=0.5, segments:int=16, rings:int=12) -> MeshData:
    #------------------------------------------------------------#
    segments, rings = max(3, int(segments)), max(2, int(rings))
    positions, normals, uvs, indices = [], [], [], []
    for r in range(rings + 1):
        theta = math.pi * r / rings
        for s in range(segments + 1):
            phi = 2.0 * math.pi * s / segments
            n = (math.sin(theta) * math.cos(phi), math.cos(theta), math.sin(theta) * math.sin(phi))
            positions.append(tuple(c * radius for c in n))
            normals.append(n)
            uvs.append((s / segments, 1.0 - r / rings))
    row = segments + 1
    for r in range(rings):
        for s in range(segments):
            a = r * row + s
            indices += [a, a + row, a + 1, a + 1, a + row, a + row + 1]
    mesh = MeshData(positions, indices, normals, uvs, name="sphere")
    mesh.indices = _fix_winding(mesh.positions, mesh.indices, mesh.normals)
    return mesh
#----------------------------------------------------------------#
def cylinder(radius:float=0.5, height:float=1.0, segments:int=16) -> MeshData:
    # Along the Y axis, centered at the origin, with flat caps.
    #------------------------------------------------------------#
    segments = max(3, int(segments))
    h = height / 2
    positions, normals, uvs, indices = [], [], [], []
    for s in range(segments + 1):                          # side
        phi = 2.0 * math.pi * s / segments
        c, sn = math.cos(phi), math.sin(phi)
        for y, v in ((-h, 0.0), (h, 1.0)):
            positions.append((c * radius, y, sn * radius)); normals.append((c, 0, sn)); uvs.append((s / segments, v))
    for s in range(segments):
        a = s * 2
        indices += [a, a + 2, a + 1, a + 1, a + 2, a + 3]
    for y, ny in ((h, 1.0), (-h, -1.0)):                   # caps
        base = len(positions)
        positions.append((0, y, 0)); normals.append((0, ny, 0)); uvs.append((0.5, 0.5))
        for s in range(segments + 1):
            phi = 2.0 * math.pi * s / segments
            positions.append((math.cos(phi) * radius, y, math.sin(phi) * radius)); normals.append((0, ny, 0))
            uvs.append((0.5 + 0.5 * math.cos(phi), 0.5 + 0.5 * math.sin(phi)))
        for s in range(segments):
            indices += [base, base + 1 + s, base + 2 + s]
    mesh = MeshData(positions, indices, normals, uvs, name="cylinder")
    mesh.indices = _fix_winding(mesh.positions, mesh.indices, mesh.normals)
    return mesh
#============================================================#
PRIMITIVES = {"cube": cube, "box": cube, "quad": quad, "plane": plane, "sphere": sphere, "cylinder": cylinder}
#============================================================#
# Wavefront OBJ
#============================================================#
def load_obj(path, scale:float=1.0, flat:bool=False, center:bool=False, height:float|None=None, ground:bool=False) -> MeshData:
    # Supports v (with optional r g b), vt, vn, f (any polygon, negative indices), ignores groups/materials.
    #------------------------------------------------------------#
    path = Path(path)
    v, vt, vn, vc = [], [], [], []
    vertices:dict = {}
    positions, uvs, normals, colors, indices = [], [], [], [], []
    have_normals = True
    #------------------------------------------------------------#
    def resolve(index:str, length:int):
        if not index:
            return None
        i = int(index)
        return i - 1 if i > 0 else length + i
    #------------------------------------------------------------#
    with path.open("r", encoding="utf-8", errors="replace") as file:
        for raw in file:
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            tag = parts[0]
            #------------------------------------------------------------#
            if tag == "v" and len(parts) >= 4:
                v.append([float(x) for x in parts[1:4]])
                vc.append([float(x) for x in parts[4:7]] + [1.0] if len(parts) >= 7 else [1.0, 1.0, 1.0, 1.0])
            elif tag == "vt" and len(parts) >= 3:
                vt.append([float(parts[1]), float(parts[2])])
            elif tag == "vn" and len(parts) >= 4:
                vn.append([float(x) for x in parts[1:4]])
            #------------------------------------------------------------#
            elif tag == "f" and len(parts) >= 4:
                face = []
                for token in parts[1:]:
                    fields = token.split("/")
                    vi = resolve(fields[0], len(v))
                    ti = resolve(fields[1], len(vt)) if len(fields) > 1 and fields[1] else None
                    ni = resolve(fields[2], len(vn)) if len(fields) > 2 and fields[2] else None
                    key = (vi, ti, ni)
                    if key not in vertices:
                        vertices[key] = len(positions)
                        positions.append(v[vi])
                        uvs.append(vt[ti] if ti is not None else (0.0, 0.0))
                        colors.append(vc[vi])
                        if ni is None:
                            have_normals = False
                            normals.append((0.0, 1.0, 0.0))
                        else:
                            normals.append(vn[ni])
                    face.append(vertices[key])
                for k in range(1, len(face) - 1):                  # triangle fan
                    indices += [face[0], face[k], face[k + 1]]
    #------------------------------------------------------------#
    if not positions:
        raise ValueError(f"OBJ has no faces: {path}")
    mesh = MeshData(np.array(positions, np.float64), indices, normals if have_normals else None, uvs, colors, name=path.stem)
    fit(mesh, scale, center, height, ground)
    mesh = mesh.flat_shaded() if flat else mesh
    #------------------------------------------------------------#
    # a PNG/JPG with the same name next to the .obj becomes the mesh's own texture
    for suffix in (".png", ".jpg", ".jpeg"):
        texture = path.with_suffix(suffix)
        if texture.is_file():
            from engine.render3d.material import Material
            from engine.render3d.textures import ImageData
            mesh.default_material = Material(name=path.stem, texture=ImageData.from_file(texture))
            break
    return mesh
#----------------------------------------------------------------#
def save_obj(mesh:MeshData, path) -> None:
    # Minimal exporter (positions, uvs, normals) - handy to generate sample assets and for debugging.
    lines = [f"# PyKaizersEngine export: {mesh.name}", f"o {mesh.name}"]
    lines += [f"v {x:.6f} {y:.6f} {z:.6f}" for x, y, z in mesh.positions]
    lines += [f"vt {u:.6f} {w:.6f}" for u, w in mesh.uvs]
    lines += [f"vn {x:.6f} {y:.6f} {z:.6f}" for x, y, z in mesh.normals]
    for a, b, c in mesh.indices.reshape(-1, 3) + 1:
        lines.append(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
#============================================================#
