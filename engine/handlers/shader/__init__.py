from pathlib import Path
#-------------------------------------#
from engine.configs import configs
from engine.utils.log import printlog
#=====================================#
class ShaderHandler:
    #=====================================#
    # Compiles GLSL programs from <shader dir>/<name>.vert + <name>.frag and caches them.
    #   handler.get("lit")                  engine shader  (assets/engine/shaders/lit.vert/.frag)
    #   handler.get("shader@game::water")   game shader    (assets/game/shaders/water.vert/.frag)
    # `reload()` recompiles from disk; a program that fails to compile keeps its previous version.
    #=====================================#
    def __init__(self, ctx, resource_manager=None):
        self.ctx = ctx
        self.resource_manager = resource_manager
        self._programs:dict = {}      # key -> program
        self._serials:dict = {}       # key -> int, increments on every (re)compile
        self._sources:dict = {}       # key -> (vertex path, fragment path)
    #=====================================#
    def get(self, name:str):
        key = self._key(name)
        program = self._programs.get(key)
        if program is None:
            program = self._compile(key)
            self._programs[key] = program
        return program
    #-------------------------------------#
    def serial(self, name:str) -> int:
        return self._serials.get(self._key(name), 0)
    #-------------------------------------#
    def reload(self, name:str|None=None) -> list:
        #-------------------------------------#
        # Returns a list of messages (one per shader).
        keys = [self._key(name)] if name else list(self._programs)
        messages = []
        for key in keys:
            try:
                program = self._compile(key)
            except Exception as error:                      # moderngl.Error, OSError...
                messages.append(f"{key}: FAILED\n{error}")
                printlog.error(f"shader {key} failed to compile; keeping the previous version\n{error}")
                continue
            old = self._programs.get(key)
            self._programs[key] = program
            if old is not None:
                try: old.release()
                except Exception: pass
            messages.append(f"{key}: reloaded")
        return messages
    #=====================================#
    def _key(self, name:str) -> str:
        #-------------------------------------#
        if "@" in name and self.resource_manager is not None:
            reference = self.resource_manager.parse(name)
            return f"{reference.namespace}::{reference.path}"
        return f"{configs.engine.acronym}::{name}"
    #-------------------------------------#
    def _directory(self, namespace:str) -> Path:
        if namespace == configs.game.acronym:
            return Path(getattr(configs.paths.game, "shader", "assets/game/shaders/"))
        return Path(getattr(configs.paths.engine, "shader", "assets/engine/shaders/"))
    #-------------------------------------#
    def _compile(self, key:str):
        #-------------------------------------#
        namespace, _, path = key.partition("::")
        base = self._directory(namespace) / path.replace(".", "/")
        vertex, fragment = base.with_suffix(".vert"), base.with_suffix(".frag")
        program = self.ctx.program(
            vertex_shader=vertex.read_text(encoding="utf-8"),
            fragment_shader=fragment.read_text(encoding="utf-8"),
        )
        self._serials[key] = self._serials.get(key, 0) + 1
        self._sources[key] = (vertex, fragment)
        return program
#=====================================#
