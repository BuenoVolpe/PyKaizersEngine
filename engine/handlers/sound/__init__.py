import pygame as pg
from pathlib import Path
#============================================================#
from engine.configs import configs
from engine.utils.log import printlog
#============================================================#
# Extensions tried when the Resource String does not specify a file extension.
FALLBACK_EXTENSIONS = ("wav", "ogg", "mp3")
#============================================================#
class SoundHandler:
    #============================================================#
    def __init__(self, resource_manager=None, mixer_frequency:int=44100, buffer:int=512):
        #------------------------------------------------------------#
        self.resource_manager = resource_manager
        self._sounds:dict = {}
        self._music_path:Path = None
        self._owns_mixer:bool = False
        #------------------------------------------------------------#
        if not pg.mixer.get_init():
            try:
                pg.mixer.init(frequency=mixer_frequency, buffer=buffer)
                self._owns_mixer = True
            except pg.error as error:
                printlog.error(f"Audio mixer could not be initialized: {error}")
    #============================================================#
    def resolve(self, source) -> Path:
        #------------------------------------------------------------#
        # "sound@pyk::sfx.hit" -> assets/engine/audio/sfx/hit.(wav|ogg|mp3)
        if not (isinstance(source, (str, Path)) and "@" in str(source) and self.resource_manager):
            return Path(source)
        #------------------------------------------------------------#
        reference = self.resource_manager.parse(str(source))
        relative = reference.path.replace(".", "/")
        #------------------------------------------------------------#
        if reference.namespace == configs.engine.acronym:
            folder = Path(configs.paths.engine.audio)
        elif reference.namespace == configs.game.acronym:
            folder = Path(configs.paths.game.audio)
        else:
            raise ValueError(f"Unknown sound namespace: {reference.namespace}")
        #------------------------------------------------------------#
        extensions = [configs.engine.extensions.audio] + [e for e in FALLBACK_EXTENSIONS if e != configs.engine.extensions.audio]
        for extension in extensions:
            path = folder / f"{relative}.{extension}"
            if path.is_file():
                return path
        #------------------------------------------------------------#
        return folder / f"{relative}.{extensions[0]}"
    #============================================================#
    def exists(self, source) -> bool:
        try:
            return self.resolve(source).is_file()
        except ValueError:
            return False
    #============================================================#
    def load(self, source, name:str=None) -> pg.mixer.Sound:
        #------------------------------------------------------------#
        key = str(name or source)
        if key in self._sounds:
            return self._sounds[key]
        #------------------------------------------------------------#
        if not pg.mixer.get_init():
            raise RuntimeError("Pygame mixer is unavailable")
        #------------------------------------------------------------#
        path = self.resolve(source)
        if not path.is_file():
            raise FileNotFoundError(path)
        #------------------------------------------------------------#
        sound = pg.mixer.Sound(str(path))
        self._sounds[key] = sound
        return sound
    #============================================================#
    def play(self, source, name:str=None, loops:int=0, maxtime:int=0, fade_ms:int=0, volume:float=None):
        #------------------------------------------------------------#
        sound = source if isinstance(source, pg.mixer.Sound) else self.load(source, name=name)
        if volume is not None:
            sound.set_volume(self._clamp(volume))
        return sound.play(loops=loops, maxtime=maxtime, fade_ms=fade_ms)
    #============================================================#
    def play_music(self, source, loops:int=-1, start:float=0.0, fade_ms:int=0, volume:float=None):
        #------------------------------------------------------------#
        if not pg.mixer.get_init():
            raise RuntimeError("Pygame mixer is unavailable")
        #------------------------------------------------------------#
        path = self.resolve(source)
        if not path.is_file():
            raise FileNotFoundError(path)
        #------------------------------------------------------------#
        pg.mixer.music.load(str(path))
        self._music_path = path
        if volume is not None:
            pg.mixer.music.set_volume(self._clamp(volume))
        pg.mixer.music.play(loops=loops, start=start, fade_ms=fade_ms)
    #============================================================#
    def stop_music(self, fade_ms:int=0):
        #------------------------------------------------------------#
        if not pg.mixer.get_init():
            return
        if fade_ms:
            pg.mixer.music.fadeout(fade_ms)
        else:
            pg.mixer.music.stop()
    #----------------------------------------------------------------#
    def pause_music(self):
        if pg.mixer.get_init():
            pg.mixer.music.pause()
    #----------------------------------------------------------------#
    def resume_music(self):
        if pg.mixer.get_init():
            pg.mixer.music.unpause()
    #----------------------------------------------------------------#
    def set_music_volume(self, volume:float):
        if pg.mixer.get_init():
            pg.mixer.music.set_volume(self._clamp(volume))
    #----------------------------------------------------------------#
    def set_sound_volume(self, volume:float):
        for sound in self._sounds.values():
            sound.set_volume(self._clamp(volume))
    #============================================================#
    def stop_all(self):
        if pg.mixer.get_init():
            pg.mixer.stop()
            pg.mixer.music.stop()
    #----------------------------------------------------------------#
    def unload(self, name:str) -> bool:
        return self._sounds.pop(name, None) is not None
    #----------------------------------------------------------------#
    def clear(self):
        self.stop_all()
        self._sounds.clear()
    #----------------------------------------------------------------#
    def shutdown(self):
        self.clear()
        if self._owns_mixer and pg.mixer.get_init():
            pg.mixer.quit()
    #============================================================#
    @staticmethod
    def _clamp(volume:float) -> float:
        return max(0.0, min(1.0, float(volume)))
