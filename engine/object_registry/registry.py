from threading import RLock
from typing import Any
#============================================================#
class ObjectRegistry:
    #============================================================#
    def __init__(self):
        #------------------------------------------------------------#
        self._objects:dict = {}
        self._lock = RLock()
    #============================================================#
    @staticmethod
    def _key(identifier:str) -> str:
        #------------------------------------------------------------#
        key = str(identifier).strip()
        if not key:
            raise ValueError("Object identifier cannot be empty")
        return key
    #============================================================#
    def register(self, identifier:str, obj:Any, replace:bool=False) -> Any:
        #------------------------------------------------------------#
        key = self._key(identifier)
        if obj is None:
            raise ValueError("Cannot register None as an object")
        #------------------------------------------------------------#
        with self._lock:
            if key in self._objects and self._objects[key] is not obj and not replace:
                raise KeyError(f"Object identifier already registered: {key}")
            self._objects[key] = obj
        return obj
    #============================================================#
    def get(self, identifier:str, default:Any=None) -> Any:
        with self._lock:
            return self._objects.get(self._key(identifier), default)
    #----------------------------------------------------------------#
    def require(self, identifier:str) -> Any:
        #------------------------------------------------------------#
        value = self.get(identifier)
        if value is None:
            raise KeyError(f"Unknown object: {identifier}")
        return value
    #============================================================#
    def unregister(self, identifier:str) -> bool:
        with self._lock:
            return self._objects.pop(self._key(identifier), None) is not None
    #----------------------------------------------------------------#
    def contains(self, identifier:str) -> bool:
        with self._lock:
            return self._key(identifier) in self._objects
    #----------------------------------------------------------------#
    def items(self) -> tuple:
        with self._lock:
            return tuple(self._objects.items())
    #----------------------------------------------------------------#
    def clear(self):
        with self._lock:
            self._objects.clear()
    #----------------------------------------------------------------#
    def __len__(self) -> int:
        with self._lock:
            return len(self._objects)
#============================================================#
# Global registry, for callers that do not need one registry per Game instance.
object_registry = ObjectRegistry()
