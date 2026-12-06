"""Minimal glTF 2.0 loader (.glb and .gltf) producing MeshData with its own texture.

Supported: triangle primitives, node hierarchy transforms, POSITION / NORMAL / TEXCOORD_0 / COLOR_0,
embedded or external images (PNG/JPG), baseColorFactor / baseColorTexture, alphaMode, doubleSided,
and skinned meshes (JOINTS_0 / WEIGHTS_0) shown in their REST pose (no animation yet).
Not supported: morph targets, sparse accessors, animations, extra UV sets, KHR extensions.
Pure numpy + Pillow (for images): no OpenGL needed, so it is unit-testable.
"""
import base64
import json
import struct
from dataclasses import dataclass
from pathlib import Path
import numpy as np
#============================================================#
from engine.render3d import math3d as m3
from engine.render3d.material import Material
from engine.render3d.mesh import MeshData, fit
from engine.render3d.textures import ImageData
#============================================================#
_DTYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_COMPONENTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
_NORMALIZERS = {np.int8: 127.0, np.uint8: 255.0, np.int16: 32767.0, np.uint16: 65535.0}
#============================================================#
@dataclass
class GltfModel:
    parts:list                 # list of MeshData, one per material (each with .default_material)
    path:str = ""
    #----------------------------------------------------------------#
    def merged(self, name:str="model") -> MeshData:
        # All parts as ONE mesh. With several materials only the largest part's material is kept.
        if len(self.parts) == 1:
            return self.parts[0]
        mesh = MeshData.merge(self.parts, name)
        mesh.default_material = max(self.parts, key=lambda p: p.vertex_count).default_material
        return mesh
#============================================================#
class _Document:
    #============================================================#
    def __init__(self, path:Path):
        #------------------------------------------------------------#
        self.path = path
        self.binary:bytes|None = None
        raw = path.read_bytes()
        if raw[:4] == b"glTF":                                     # .glb container
            version, length = struct.unpack_from("<II", raw, 4)       # bytes 4..12: version, total length
            if version != 2:
                raise ValueError(f"{path.name}: glTF version {version} is not supported")
            offset, self.json = 12, None
            while offset < min(length, len(raw)):
                size, kind = struct.unpack_from("<II", raw, offset)
                body = raw[offset + 8: offset + 8 + size]
                if kind == 0x4E4F534A:   self.json = json.loads(body.decode("utf-8"))
                elif kind == 0x004E4942: self.binary = bytes(body)
                offset += 8 + size
            if self.json is None:
                raise ValueError(f"{path.name}: GLB without a JSON chunk")
        else:
            self.json = json.loads(raw.decode("utf-8"))
        self._buffers:dict = {}
    #============================================================#
    def uri_bytes(self, uri:str) -> bytes:
        if uri.startswith("data:"):
            return base64.b64decode(uri.split(",", 1)[1])
        from urllib.parse import unquote
        return (self.path.parent / unquote(uri)).read_bytes()
    #----------------------------------------------------------------#
    def buffer(self, index:int) -> bytes:
        if index not in self._buffers:
            spec = self.json["buffers"][index]
            if "uri" in spec:
                self._buffers[index] = self.uri_bytes(spec["uri"])
            elif self.binary is not None:
                self._buffers[index] = self.binary
            else:
                raise ValueError("glTF buffer without data")
        return self._buffers[index]
    #----------------------------------------------------------------#
    def view_bytes(self, index:int) -> bytes:
        view = self.json["bufferViews"][index]
        start = view.get("byteOffset", 0)
        return self.buffer(view["buffer"])[start:start + view["byteLength"]]
    #============================================================#
    def accessor(self, index:int, as_float:bool=False) -> np.ndarray:
        #------------------------------------------------------------#
        # -> (count, components) array. Normalized integers become floats in 0..1 / -1..1.
        spec = self.json["accessors"][index]
        if "sparse" in spec:
            raise ValueError("sparse accessors are not supported")
        dtype = np.dtype(_DTYPES[spec["componentType"]])
        width, count = _COMPONENTS[spec["type"]], spec["count"]
        if "bufferView" not in spec:
            return np.zeros((count, width), dtype)
        view = self.json["bufferViews"][spec["bufferView"]]
        data = self.buffer(view["buffer"])
        offset = view.get("byteOffset", 0) + spec.get("byteOffset", 0)
        stride = view.get("byteStride") or dtype.itemsize * width
        array = np.ndarray((count, width), dtype=dtype, buffer=data, offset=offset, strides=(stride, dtype.itemsize))
        if spec.get("normalized") or as_float:
            scale = _NORMALIZERS.get(dtype.type)
            array = array.astype(np.float64) / scale if (scale and spec.get("normalized")) else array.astype(np.float64)
            if spec.get("normalized") and dtype.kind == "i":
                array = np.maximum(array, -1.0)
        return np.array(array)
    #============================================================#
    def image(self, texture_index:int) -> ImageData | None:
        #------------------------------------------------------------#
        textures = self.json.get("textures", [])
        if texture_index >= len(textures) or "source" not in textures[texture_index]:
            return None
        spec = self.json["images"][textures[texture_index]["source"]]
        try:
            data = self.view_bytes(spec["bufferView"]) if "bufferView" in spec else self.uri_bytes(spec["uri"])
            return ImageData.from_bytes(data, spec.get("name", f"image{texture_index}"))
        except Exception as error:
            print(f"[gltf] could not decode image {texture_index} of {self.path.name}: {error}")
            return None
#============================================================#
def _quaternion_matrix(x:float, y:float, z:float, w:float) -> np.ndarray:
    n = x * x + y * y + z * z + w * w
    s = 2.0 / n if n > 0 else 0.0
    m = np.eye(4)
    m[0, 0], m[0, 1], m[0, 2] = 1 - s * (y * y + z * z), s * (x * y - z * w), s * (x * z + y * w)
    m[1, 0], m[1, 1], m[1, 2] = s * (x * y + z * w), 1 - s * (x * x + z * z), s * (y * z - x * w)
    m[2, 0], m[2, 1], m[2, 2] = s * (x * z - y * w), s * (y * z + x * w), 1 - s * (x * x + y * y)
    return m
#----------------------------------------------------------------#
def _local_matrix(node:dict) -> np.ndarray:
    if "matrix" in node:
        return np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T          # column-major -> row-major
    t = np.array(node.get("translation", (0, 0, 0)), dtype=np.float64)
    s = np.array(node.get("scale", (1, 1, 1)), dtype=np.float64)
    q = node.get("rotation", (0, 0, 0, 1))
    return m3.translation(t) @ _quaternion_matrix(*q) @ m3.scaling(s)
#----------------------------------------------------------------#
def _world_matrices(doc:_Document) -> dict:
    nodes = doc.json.get("nodes", [])
    scenes = doc.json.get("scenes", [])
    if scenes:
        roots = scenes[doc.json.get("scene", 0)].get("nodes", [])
    else:
        children = {c for n in nodes for c in n.get("children", [])}
        roots = [i for i in range(len(nodes)) if i not in children]
    world:dict = {}
    def visit(index:int, parent:np.ndarray):
        world[index] = parent @ _local_matrix(nodes[index])
        for child in nodes[index].get("children", []):
            visit(child, world[index])
    for root in roots:
        visit(root, np.eye(4))
    return world
#============================================================#
def _material(doc:_Document, index:int|None, cache:dict) -> Material:
    #------------------------------------------------------------#
    if index in cache:
        return cache[index]
    spec = doc.json["materials"][index] if index is not None and index < len(doc.json.get("materials", [])) else {}
    pbr = spec.get("pbrMetallicRoughness", {})
    color = tuple(pbr.get("baseColorFactor", (1.0, 1.0, 1.0, 1.0)))
    texture = None
    info = pbr.get("baseColorTexture")
    if info is not None:
        texture = doc.image(info["index"])
    mode = spec.get("alphaMode", "OPAQUE")
    material = Material(name=spec.get("name", f"material{index}"), color=color, texture=texture,
                        double_sided=bool(spec.get("doubleSided", False)),
                        transparent=(mode == "BLEND"), alpha_cutoff=float(spec.get("alphaCutoff", 0.5)) if mode == "MASK" else 0.0)
    cache[index] = material
    return material
#============================================================#
def load_gltf(path, scale:float=1.0, center:bool=False, height:float|None=None, ground:bool=False, flat:bool=False) -> GltfModel:
    #------------------------------------------------------------#
    # One MeshData per material. `scale/center/height/ground` work as in mesh.fit(); they are applied to ALL
    # parts together so the model keeps its proportions. glTF models face +Z (our camera looks down -Z).
    path = Path(path)
    doc = _Document(path)
    nodes = doc.json.get("nodes", [])
    world = _world_matrices(doc)
    skin_cache:dict = {}
    materials:dict = {}
    groups:dict = {}                                            # material index -> lists of arrays
    #------------------------------------------------------------#
    for node_index, matrix in world.items():
        node = nodes[node_index]
        if "mesh" not in node:
            continue
        for primitive in doc.json["meshes"][node["mesh"]].get("primitives", []):
            if primitive.get("mode", 4) != 4 or "POSITION" not in primitive["attributes"]:
                continue                                         # only triangle lists
            attributes = primitive["attributes"]
            positions = doc.accessor(attributes["POSITION"], True)
            count = len(positions)
            normals = doc.accessor(attributes["NORMAL"], True) if "NORMAL" in attributes else None
            uvs = doc.accessor(attributes["TEXCOORD_0"], True) if "TEXCOORD_0" in attributes else np.zeros((count, 2))
            uvs = np.column_stack([uvs[:, 0], 1.0 - uvs[:, 1]])      # glTF's V runs top-down
            colors = np.ones((count, 4))
            if "COLOR_0" in attributes:
                c = doc.accessor(attributes["COLOR_0"], True)
                colors[:, :c.shape[1]] = c
            indices = doc.accessor(primitive["indices"]).reshape(-1).astype(np.uint32) if "indices" in primitive else np.arange(count, dtype=np.uint32)
            #------------------------------------------------------------#
            if "skin" in node and "JOINTS_0" in attributes and "WEIGHTS_0" in attributes:
                skin = doc.json["skins"][node["skin"]]
                joints_nodes = skin["joints"]
                if "inverseBindMatrices" in skin:
                    ibm = doc.accessor(skin["inverseBindMatrices"], True).reshape(-1, 4, 4).transpose(0, 2, 1)
                else:
                    ibm = np.tile(np.eye(4), (len(joints_nodes), 1, 1))
                joint_matrices = np.array([world.get(j, np.eye(4)) @ ibm[i] for i, j in enumerate(joints_nodes)])
                joints = doc.accessor(attributes["JOINTS_0"]).astype(np.int64)
                weights = doc.accessor(attributes["WEIGHTS_0"], True)
                weights = weights / np.maximum(weights.sum(axis=1, keepdims=True), 1e-9)
                blended = np.einsum("nk,nkij->nij", weights, joint_matrices[joints])      # rest-pose skinning
                homogeneous = np.column_stack([positions, np.ones(count)])
                positions = np.einsum("nij,nj->ni", blended, homogeneous)[:, :3]
                if normals is not None:
                    normals = np.einsum("nij,nj->ni", blended[:, :3, :3], normals)
            else:
                positions = positions @ matrix[:3, :3].T + matrix[:3, 3]
                if normals is not None:
                    normals = normals @ m3.normal_matrix(matrix).T
            if normals is not None:
                normals = normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
            #------------------------------------------------------------#
            tri = indices.reshape(-1, 3)
            if np.linalg.det(matrix[:3, :3]) < 0 and "skin" not in node:                   # mirrored node: keep faces outward
                tri = tri[:, [0, 2, 1]]
            group = groups.setdefault(primitive.get("material"), [])
            group.append((positions, normals, uvs, colors, tri.reshape(-1)))
    #------------------------------------------------------------#
    if not groups:
        raise ValueError(f"{path.name}: no triangle meshes found")
    parts = []
    for material_index, items in groups.items():
        offset, P, N, UV, C, I = 0, [], [], [], [], []
        have_normals = all(item[1] is not None for item in items)
        for positions, normals, uvs, colors, indices in items:
            P.append(positions); UV.append(uvs); C.append(colors); I.append(indices + offset)
            if have_normals: N.append(normals)
            offset += len(positions)
        mesh = MeshData(np.concatenate(P), np.concatenate(I), np.concatenate(N) if have_normals else None,
                        np.concatenate(UV), np.concatenate(C), name=f"{path.stem}.{material_index}")
        mesh.default_material = _material(doc, material_index, materials)
        parts.append(mesh)
    #------------------------------------------------------------#
    # place all parts together (one shared transform)
    all_positions = np.concatenate([p.positions for p in parts]).astype(np.float64) * float(scale)
    factor = 1.0
    if height:
        extent = float(all_positions[:, 1].max() - all_positions[:, 1].min())
        factor = float(height) / extent if extent > m3.EPS else 1.0
    all_positions *= factor
    shift = np.zeros(3)
    if center:
        shift = (all_positions.min(axis=0) + all_positions.max(axis=0)) / 2.0
    if ground:
        low, high = all_positions.min(axis=0), all_positions.max(axis=0)
        shift = np.array([(low[0] + high[0]) / 2.0, low[1], (low[2] + high[2]) / 2.0])
    for part in parts:
        part.positions = ((part.positions.astype(np.float64) * float(scale) * factor) - shift).astype(np.float32)
        part.touch()
    if flat:
        flats = []
        for part in parts:
            f = part.flat_shaded(); f.default_material = part.default_material; flats.append(f)
        parts = flats
    return GltfModel(parts, str(path))
#============================================================#
