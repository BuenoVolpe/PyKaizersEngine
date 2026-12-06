import inspect
from pathlib import Path
#-------------------------------------#
from engine.configs import configs
from engine.utils.log import printlog
#-------------------------------------#
from engine.render3d import mesh as meshlib
from engine.render3d.mesh import MeshData
from engine.render3d import gltf as gltflib
#=====================================#
class MeshHandler:
    #=====================================#
    # Resolves "mesh@..." Resource Strings into MeshData and caches them.
    #   mesh@pyk::cube?size=2            built-in primitive (cube, box, quad, plane, sphere, cylinder)
    #   mesh@pyk::house                  file assets/engine/models/house.obj
    #   mesh@game::ships.fighter?scale=0.1&flat=true     file assets/game/models/ships/fighter.obj  ("." = folder)
    #   handler.register("mesh@game::level", mesh_data)    a mesh created in code
    # Parameters of the string are passed to the primitive function / model loader
    # (files: scale, flat, center, height, ground).
    #=====================================#
    def __init__(self, resource_manager=None):
        #-------------------------------------#
        self.resource_manager = resource_manager
        if self.resource_manager is None:
            from game.globalclasses import globalclasses
            self.resource_manager = globalclasses.resource_string_manager
        if self.resource_manager is None:
            raise RuntimeError("MeshHandler requires a ResourceStringManager")
        #-------------------------------------#
        self._cache:dict = {}
        self._models:dict = {}
        self._custom:dict = {}
        self.error_mesh:MeshData = meshlib.cube(0.5).set_color((1.0, 0.0, 1.0, 1.0))
    #=====================================#
    def get(self, resource_string, parameters:dict=None) -> MeshData:
        #-------------------------------------#
        if isinstance(resource_string, MeshData):
            return resource_string
        parts = self.get_model(resource_string, parameters)
        if len(parts) == 1:
            return parts[0]
        key = ("merged", id(parts))
        if key not in self._cache:
            merged = MeshData.merge(parts, parts[0].name.split(".")[0])
            merged.default_material = max(parts, key=lambda p: p.vertex_count).default_material
            self._cache[key] = merged
        return self._cache[key]
    #-------------------------------------#
    def get_model(self, resource_string, parameters:dict=None) -> list:
        #-------------------------------------#
        # Every MeshData of a model (one per material), each with its own `default_material`.
        if isinstance(resource_string, MeshData):
            return [resource_string]
        reference = self.resource_manager.parse(resource_string)
        params = dict(reference.parameters)
        params.update(reference.temporary_parameters)
        params.update(parameters or {})
        #-------------------------------------#
        custom = self._custom.get(reference.string)
        if custom is not None:
            return [custom]
        #-------------------------------------#
        key = (reference.string, tuple(sorted(params.items())))
        parts = self._models.get(key)
        if parts is None:
            parts = self._build(reference, params)
            if not parts:
                printlog.error(f"Cannot load mesh {resource_string}; using the error mesh")
                return [self.error_mesh]
            self._models[key] = parts
        return parts
    #-------------------------------------#
    def register(self, resource_string:str, mesh:MeshData) -> MeshData:
        reference = self.resource_manager.parse(resource_string)
        self._custom[reference.string] = mesh
        return mesh
    #-------------------------------------#
    def clear(self):
        self._cache.clear()
        self._models.clear()
    #=====================================#
    def _build(self, reference, params:dict) -> list | None:
        #-------------------------------------#
        name = reference.path
        if reference.namespace == configs.engine.acronym and name in meshlib.PRIMITIVES:
            primitive = self._primitive(name, params)
            return [primitive] if primitive is not None else None
        #-------------------------------------#
        path = self._path(reference)
        if path is None:
            return None
        accepted = {"scale", "flat", "center", "height", "ground"}
        options = {k: v for k, v in params.items() if k in accepted}
        try:
            if path.suffix == ".obj":
                return [meshlib.load_obj(path, **options)]
            return gltflib.load_gltf(path, **options).parts
        except (OSError, ValueError, KeyError, IndexError) as error:
            printlog.error(f"failed to load {path}: {error}")
            return None
    #-------------------------------------#
    def _primitive(self, name:str, params:dict) -> MeshData | None:
        #-------------------------------------#
        function = meshlib.PRIMITIVES[name]
        accepted = inspect.signature(function).parameters
        unknown = [k for k in params if k not in accepted]
        if unknown:
            printlog.error(f"primitive {name!r} ignores unknown parameter(s): {', '.join(unknown)}")
        try:
            return function(**{k: v for k, v in params.items() if k in accepted})
        except (TypeError, ValueError) as error:
            printlog.error(f"primitive {name!r}: {error}")
            return None
    #-------------------------------------#
    def _path(self, reference) -> Path | None:
        #-------------------------------------#
        relative = reference.path.replace(".", "/")
        if reference.namespace == configs.engine.acronym:
            folder = Path(getattr(configs.paths.engine, "mesh", "assets/engine/models/"))
        elif reference.namespace == configs.game.acronym:
            folder = Path(getattr(configs.paths.game, "mesh", "assets/game/models/"))
        else:
            printlog.error(f"Unknown mesh namespace: {reference.namespace}")
            return None
        for extension in (".obj", ".glb", ".gltf"):
            candidate = folder / (relative + extension)
            if candidate.is_file():
                return candidate
        printlog.error(f"mesh file not found: {folder / relative}.obj/.glb/.gltf")
        return None
#=====================================#
