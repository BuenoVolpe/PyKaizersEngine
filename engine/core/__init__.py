from dataclasses import dataclass
from typing import Any
#============================================================#
@dataclass
class EngineContext:
    configs: Any = None
    resource_manager: Any = None
    signal_bus: Any = None
    resource_manager_assets: Any = None
    backend: Any = None
#============================================================#
class EngineLifecycle:
    #============================================================#
    def __init__(self):
        self._shutdown_callbacks:list = []
        self.started:bool = False
    #============================================================#
    def add_shutdown_callback(self, callback):
        self._shutdown_callbacks.append(callback)
    #----------------------------------------------------------------#
    def start(self):
        self.started = True
    #----------------------------------------------------------------#
    def shutdown(self):
        #------------------------------------------------------------#
        if not self.started:
            return
        #------------------------------------------------------------#
        for callback in reversed(self._shutdown_callbacks):
            callback()
        self.started = False
