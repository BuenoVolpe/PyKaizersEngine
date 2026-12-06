import json
import pygame as pg
from pathlib import Path
#============================================================#
DEFAULT_CONTROLS = {
    "movement": {
        "forward": ["W", "UP"], "backward": ["S", "DOWN"],
        "left": ["A", "LEFT"], "right": ["D", "RIGHT"],
    },
    "actions": {"jump": ["SPACE"], "interact": ["E"]},
    "engine": {"toggle_console": ["F2"]},
    "mouse": {"primary": ["BUTTON1"], "secondary": ["BUTTON3"]},
}
#============================================================#
class InputManager:
    #============================================================#
    def __init__(self, config_path:str="assets/configs/default/controls.json"):
        #------------------------------------------------------------#
        self.config_path:Path = Path(config_path)
        self.bindings:dict = {}
        #------------------------------------------------------------#
        self._keys_down:set = set()
        self._keys_pressed:set = set()
        self._keys_released:set = set()
        #------------------------------------------------------------#
        self._mouse_down:set = set()
        self._mouse_pressed:set = set()
        self._mouse_released:set = set()
        #------------------------------------------------------------#
        # mouse look (3D): movement and wheel accumulated during the frame, plus pointer capture.
        self._mouse_rel:list = [0, 0]
        self._wheel:float = 0
        self._ignore_motion:int = 0
        self.mouse_pos:tuple = (0, 0)
        self.mouse_captured:bool = False
        #------------------------------------------------------------#
        self.load()
    #============================================================#
    def load(self):
        #------------------------------------------------------------#
        data = self._merge(DEFAULT_CONTROLS, self._read(self.config_path))
        self.bindings = {}
        self._add_bindings(data)
    #----------------------------------------------------------------#
    def add_file(self, path:str):
        # Merge a game-specific controls file on top of the existing bindings.
        self._add_bindings(self._read(Path(path)))
    #----------------------------------------------------------------#
    def _read(self, path:Path) -> dict:
        #------------------------------------------------------------#
        if not path.exists():
            return {}
        #------------------------------------------------------------#
        try:
            with path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            raise ValueError(f"Could not load controls from {path}: {error}") from error
    #----------------------------------------------------------------#
    def _add_bindings(self, data:dict):
        #------------------------------------------------------------#
        for group, actions in data.items():
            if not isinstance(actions, dict):
                continue
            for action, keys in actions.items():
                values = keys if isinstance(keys, list) else [keys]
                self.bindings[f"{group}.{action}"] = [str(value).upper() for value in values]
    #----------------------------------------------------------------#
    @staticmethod
    def _merge(base:dict, override:dict) -> dict:
        #------------------------------------------------------------#
        result = dict(base)
        for key, value in override.items():
            if isinstance(value, dict) and isinstance(result.get(key), dict):
                result[key] = InputManager._merge(result[key], value)
            else:
                result[key] = value
        return result
    #============================================================#
    def save(self):
        #------------------------------------------------------------#
        data:dict = {}
        for action, keys in self.bindings.items():
            group, _, name = action.partition(".")
            data.setdefault(group, {})[name] = keys
        #------------------------------------------------------------#
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with self.config_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
    #----------------------------------------------------------------#
    def set_binding(self, action:str, keys, save:bool=False):
        #------------------------------------------------------------#
        values = keys if isinstance(keys, list) else [keys]
        self.bindings[action] = [str(value).upper() for value in values]
        if save:
            self.save()
    #============================================================#
    def process_event(self, event:pg.event.Event):
        #------------------------------------------------------------#
        if event.type == pg.KEYDOWN:
            if event.key not in self._keys_down:
                self._keys_pressed.add(event.key)
            self._keys_down.add(event.key)
        #------------------------------------------------------------#
        elif event.type == pg.KEYUP:
            self._keys_down.discard(event.key)
            self._keys_released.add(event.key)
        #------------------------------------------------------------#
        elif event.type == pg.MOUSEBUTTONDOWN:
            if event.button not in self._mouse_down:
                self._mouse_pressed.add(event.button)
            self._mouse_down.add(event.button)
        #------------------------------------------------------------#
        elif event.type == pg.MOUSEBUTTONUP:
            self._mouse_down.discard(event.button)
            self._mouse_released.add(event.button)
        #------------------------------------------------------------#
        elif event.type == pg.MOUSEMOTION:
            self.mouse_pos = tuple(event.pos)
            if self._ignore_motion > 0:
                self._ignore_motion -= 1
            else:
                self._mouse_rel[0] += event.rel[0]
                self._mouse_rel[1] += event.rel[1]
        #------------------------------------------------------------#
        elif event.type == pg.MOUSEWHEEL:
            self._wheel += event.y
    #----------------------------------------------------------------#
    @property
    def mouse_delta(self) -> tuple:
        # pointer movement (pixels) since the last frame; only meaningful with the mouse captured.
        return (self._mouse_rel[0], self._mouse_rel[1])
    #----------------------------------------------------------------#
    @property
    def mouse_wheel(self) -> float:
        return self._wheel
    #----------------------------------------------------------------#
    def set_mouse_capture(self, captured:bool):
        # Hides the cursor and keeps it inside the window (relative mode) for mouse look.
        #------------------------------------------------------------#
        captured = bool(captured)
        if captured == self.mouse_captured:
            return
        pg.event.set_grab(captured)
        pg.mouse.set_visible(not captured)
        self.mouse_captured = captured
        self._mouse_rel = [0, 0]
        self._ignore_motion = 2        # SDL can report a large jump right after grabbing
    #----------------------------------------------------------------#
    def end_frame(self):
        self._mouse_rel[0] = self._mouse_rel[1] = 0
        self._wheel = 0
        self._keys_pressed.clear()
        self._keys_released.clear()
        self._mouse_pressed.clear()
        self._mouse_released.clear()
    #============================================================#
    @staticmethod
    def _key_code(name:str) -> int | None:
        #------------------------------------------------------------#
        if name.startswith("BUTTON"):
            return None
        # o pygame tem K_SPACE e K_UP, mas as letras sao minusculas (K_w)
        code = getattr(pg, f"K_{name.upper()}", None)
        if code is None:
            code = getattr(pg, f"K_{name.lower()}", None)
        return code
    #----------------------------------------------------------------#
    def _state(self, action:str, state:str) -> bool:
        #------------------------------------------------------------#
        mouse = {"down": self._mouse_down, "pressed": self._mouse_pressed, "released": self._mouse_released}[state]
        keys = {"down": self._keys_down, "pressed": self._keys_pressed, "released": self._keys_released}[state]
        #------------------------------------------------------------#
        for name in self.bindings.get(action, []):
            #------------------------------------------------------------#
            if name.startswith("BUTTON"):
                try:
                    button = int(name[6:])
                except ValueError:
                    continue
                if button in mouse:
                    return True
            #------------------------------------------------------------#
            else:
                code = self._key_code(name)
                if code is not None and code in keys:
                    return True
        #------------------------------------------------------------#
        return False
    #============================================================#
    def is_down(self, action:str) -> bool:
        return self._state(action, "down")
    #----------------------------------------------------------------#
    def is_pressed(self, action:str) -> bool:
        return self._state(action, "pressed")
    #----------------------------------------------------------------#
    def is_released(self, action:str) -> bool:
        return self._state(action, "released")
