import pygame as pg
from copy import deepcopy
#============================================================#
from engine.configs import configs
from engine.handlers.texture.sheet import SpriteSheet, Animator
from engine.utils.json import json_reader
from engine.utils.log import printlog
#============================================================#
# A game assets.json file.
#
# {
#     "textures": {
#         "hero": {"texture": "texture@pyk::characters.dave_sheet", "color": "blue", "colorkey": true},
#         "coin": {"texture": "texture@pyk::items.generic_survival", "frame": "star", "color": "yellow"}
#     },
#     "sounds": {"jump": {"sound": "sound@pyk::sfx.pling", "volume": 0.6, "channel": "sfx"}},
#     "music":  {"theme": {"music": "music@pyk::music.minecraft-theme", "volume": 0.4}}
# }
#
# The files remain in the engine asset directory; the game only defines aliases and selects color/frame/volume.
#============================================================#
class Manifest:
    #============================================================#
    def __init__(self, path:str, texture_handler, sound_handler):
        #------------------------------------------------------------#
        self.path:str = str(path)
        self.texture_handler = texture_handler
        self.sound_handler = sound_handler
        #------------------------------------------------------------#
        self.data:dict = json_reader(self.path, {})
        self.textures:dict = self.data.get("textures", {})
        self.sounds:dict = self.data.get("sounds", {})
        self.music:dict = self.data.get("music", {})
        #------------------------------------------------------------#
        self._sheets:dict = {}
        self._failed:set = set()
    #============================================================#
    # textures
    #============================================================#
    def texture(self, name:str, **overrides) -> pg.Surface:
        #------------------------------------------------------------#
        entry = self.textures.get(name)
        if entry is None:
            printlog.error(f"manifest {self.path} has no texture {name!r}")
            return self.texture_handler.error_texture.image
        #------------------------------------------------------------#
        parameters = {k: v for k, v in entry.items() if k not in ("texture", "sheet")}
        parameters.update(overrides)
        #------------------------------------------------------------#
        frame = parameters.pop("frame", None)
        if frame is not None:
            rect = self._frame_rect(name, frame)
            if rect is not None:
                parameters["rect"] = tuple(rect)
        #------------------------------------------------------------#
        return self.texture_handler.get(entry["texture"], parameters)
    #----------------------------------------------------------------#
    def sheet(self, name:str) -> SpriteSheet | None:
        #------------------------------------------------------------#
        if name in self._sheets:
            return self._sheets[name]
        #------------------------------------------------------------#
        entry = self.textures.get(name)
        if entry is None:
            return None
        #------------------------------------------------------------#
        # Load the texture to determine its size and read the engine-side sheet metadata.
        self.texture_handler.get(entry["texture"])
        texture_data = self.texture_handler.get_texture_data(entry["texture"])
        #------------------------------------------------------------#
        data = deepcopy(texture_data.meta.get("sheet", {})) if texture_data else {}
        for key, value in entry.get("sheet", {}).items():
            if key in ("frames", "animations"):
                data.setdefault(key, {}).update(value)
            else:
                data[key] = value
        #------------------------------------------------------------#
        sheet = None
        if data and texture_data is not None:
            sheet = SpriteSheet(texture_data.initial_image.get_size(), data)
        #------------------------------------------------------------#
        self._sheets[name] = sheet
        return sheet
    #----------------------------------------------------------------#
    def animator(self, name:str, animation:str|None=None) -> Animator | None:
        #------------------------------------------------------------#
        sheet = self.sheet(name)
        if sheet is None:
            printlog.error(f"texture {name!r} is not a sprite sheet")
            return None
        return Animator(sheet, animation) #type:ignore
    #----------------------------------------------------------------#
    def _frame_rect(self, name:str, frame) -> pg.Rect | None:
        #------------------------------------------------------------#
        sheet = self.sheet(name)
        if sheet is None:
            printlog.error(f"texture {name!r} is not a sprite sheet")
            return None
        #------------------------------------------------------------#
        rect = sheet.rect(frame)
        if rect is None:
            printlog.error(f"texture {name!r} has no frame {frame!r}")
        return rect
    #============================================================#
    # audio
    #============================================================#
    def play(self, name:str, volume:float|None=None):
        #------------------------------------------------------------#
        entry = self.sounds.get(name)
        if entry is None:
            return self._fail(f"sound {name!r}", "not in the manifest")
        #------------------------------------------------------------#
        volume = self._volume(entry, entry.get("channel", "sfx"), volume)#type:ignore
        try:
            return self.sound_handler.play(entry["sound"], volume=volume)
        except (FileNotFoundError, RuntimeError, ValueError, pg.error) as error:
            return self._fail(f"sound {name!r}", error)
    #----------------------------------------------------------------#
    def play_music(self, name:str, volume:float|None=None):
        #------------------------------------------------------------#
        entry = self.music.get(name)
        if entry is None:
            return self._fail(f"music {name!r}", "not in the manifest")
        #------------------------------------------------------------#
        volume = self._volume(entry, "music", volume)#type:ignore
        try:
            self.sound_handler.play_music(entry["music"], loops=entry.get("loops", -1), volume=volume)
            return True
        except (FileNotFoundError, RuntimeError, ValueError, pg.error) as error:
            return self._fail(f"music {name!r}", error)
    #----------------------------------------------------------------#
    def stop_music(self, fade_ms:int=0):
        self.sound_handler.stop_music(fade_ms)
    #----------------------------------------------------------------#
    def _volume(self, entry:dict, channel:str, volume:float|None=None) -> float:
        #------------------------------------------------------------#
        volumes = configs.settings.volume#type:ignore
        base = entry.get("volume", 1) if volume is None else volume
        return base * getattr(volumes, "master", 1) * getattr(volumes, channel, 1)
    #----------------------------------------------------------------#
    def _fail(self, what:str, reason):
        #------------------------------------------------------------#
        # Emit this warning only once to avoid flooding the terminal every frame.
        if what not in self._failed:
            self._failed.add(what)
            printlog.error(f"{what} could not be played: {reason}")
        return None
