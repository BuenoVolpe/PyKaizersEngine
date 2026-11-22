import json
from pathlib import Path
from typing import Any
#============================================================#
from engine.configs import configs
from engine.resource_string.resource_reference import ResourceReference
from engine.resource_string.parser import ResourceStringParser
from engine.object_registry import ObjectRegistry
#============================================================#
# Types that are also stored in the ObjectRegistry.
OBJECT_TYPES = {"object", "gameobject", "system", "handler"}
#============================================================#
class ResourceStringManager:
    #============================================================#
    def __init__(self, registry:ObjectRegistry=None):
        #------------------------------------------------------------#
        self.seps = configs.engine.resource_strings_seps
        self._parser = ResourceStringParser()
        self.registry = registry if registry is not None else ObjectRegistry()
        #------------------------------------------------------------#
        self._resources:dict = {}
        self._definitions:dict = {}
    #============================================================#
    def parse(self, resource_string:str) -> ResourceReference:
        return self._parser.parse(resource_string)
    #============================================================#
    def register(self, resource_string:str, value:Any, replace:bool=False) -> Any:
        #------------------------------------------------------------#
        reference = self.parse(resource_string)
        key = reference.resource_string
        #------------------------------------------------------------#
        if key in self._resources and self._resources[key] is not value and not replace:
            raise KeyError(f"Resource already registered: {key}")
        self._resources[key] = value
        #------------------------------------------------------------#
        if reference.type in OBJECT_TYPES:
            self.registry.register(key, value, replace=replace)
        return value
    #----------------------------------------------------------------#
    def unregister(self, resource_string:str) -> bool:
        #------------------------------------------------------------#
        reference = self.parse(resource_string)
        removed = self._resources.pop(reference.resource_string, None) is not None
        if reference.type in OBJECT_TYPES:
            self.registry.unregister(reference.resource_string)
        return removed
    #============================================================#
    def resolve(self, resource_string:str, default:Any=None) -> Any:
        return self._resolve(resource_string, default, set())
    #----------------------------------------------------------------#
    def _resolve(self, resource_string:str, default:Any, visited:set) -> Any:
        #------------------------------------------------------------#
        reference = self.parse(resource_string)
        key = reference.resource_string
        #------------------------------------------------------------#
        if key in visited:
            raise ValueError(f"Circular Resource String definition: {key}")
        if key in self._resources:
            return self._resources[key]
        #------------------------------------------------------------#
        target = self._definitions.get(key)
        if target:
            visited.add(key)
            return self._resolve(target, default, visited)
        #------------------------------------------------------------#
        if reference.type in OBJECT_TYPES:
            return self.registry.get(key, default)
        return default
    #----------------------------------------------------------------#
    def require(self, resource_string:str) -> Any:
        #------------------------------------------------------------#
        value = self.resolve(resource_string)
        if value is None:
            raise KeyError(f"Unresolved Resource String: {resource_string}")
        return value
    #============================================================#
    def define(self, alias:str, target:str, replace:bool=False):
        #------------------------------------------------------------#
        self.parse(alias)
        self.parse(target)
        #------------------------------------------------------------#
        if alias == target:
            raise ValueError("A Resource String cannot alias itself")
        if alias in self._definitions and not replace:
            raise KeyError(f"Resource definition already exists: {alias}")
        self._definitions[alias] = target
    #----------------------------------------------------------------#
    def load_definitions(self, path:str) -> int:
        #------------------------------------------------------------#
        # {"resources": {"resource@...": "resource@..."}}
        with Path(path).open("r", encoding="utf-8") as file:
            data = json.load(file)
        #------------------------------------------------------------#
        definitions = data.get("resources", data)
        if not isinstance(definitions, dict):
            raise ValueError("Resource definitions must be a JSON object")
        #------------------------------------------------------------#
        loaded = 0
        for alias, target in definitions.items():
            if isinstance(target, str):
                self.define(alias, target, replace=True)
                loaded += 1
        return loaded
    #============================================================#
    def items(self) -> tuple:
        return tuple(self._resources.items())
