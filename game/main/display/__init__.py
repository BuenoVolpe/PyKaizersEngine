#============================================================#
import pygame as pg
import os
#============================================================#
from engine.configs import configs
#============================================================#
from engine.signalbus import signalbus
from game.enums.signals import signals
from game.enums.signals_order import signals_order
#============================================================#
class Display:
    #============================================================#
    def __init__(self):
        self._load_screen()
    #============================================================#
    def _load_screen(self):
        window_title:str = configs.game.window_title
        #============================================================#
        RES:list[int, int] = self.get_screen_resolution()
        MIN_RES:list[int, int] = configs.game.base_window_size
        #------------------------------------------------------------#
        flags = pg.FULLSCREEN if configs.settings.full_screen else 0
        #------------------------------------------------------------#
        # [3D] render_mode "3d": the window is an OpenGL context. `screen` becomes a window-sized
        # transparent overlay Surface (console, intro) and `main_surface` the HUD layer; both are
        # drawn over the 3D image by engine.render3d.renderer3d.Renderer3D.
        self.render_mode:str = str(getattr(configs.game, "render_mode", "2d")).lower()
        self.is_gl:bool = self.render_mode == "3d"
        if self.is_gl:
            self._set_gl_attributes()
            pg.display.set_mode(RES, flags | pg.OPENGL | pg.DOUBLEBUF)
            self.screen = pg.Surface(RES, pg.SRCALPHA)
        else:
            self.screen = pg.display.set_mode(RES, flags)
        self.main_surface = pg.Surface(MIN_RES, pg.SRCALPHA)
        #------------------------------------------------------------#
        pg.display.set_caption(window_title)
        pg.scrap.init()
        #------------------------------------------------------------#
    #============================================================#
    def _set_gl_attributes(self):
        #------------------------------------------------------------#
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MAJOR_VERSION, 3)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_MINOR_VERSION, 3)
        pg.display.gl_set_attribute(pg.GL_CONTEXT_PROFILE_MASK, pg.GL_CONTEXT_PROFILE_CORE)
        try: # required on macOS, harmless elsewhere
            pg.display.gl_set_attribute(pg.GL_CONTEXT_FLAGS, pg.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG)
        except (AttributeError, pg.error):
            pass
    #============================================================#
    def get_screen_resolution(self) -> list[int, int]:
        #------------------------------------------------------------#
        RES:list[int, int] = configs.settings.window_size
        #------------------------------------------------------------#
        use_full_screen:bool = bool(configs.settings.full_screen)
        #------------------------------------------------------------#
        if use_full_screen:
            #------------------------------#
            os.environ["SDL_VIDEO_CENTERED"] = "1"
            info = pg.display.Info()
            #------------------------------#
            WIDTH:int = info.current_w
            HEIGHT:int = info.current_h
            RES:list[int, int] = [WIDTH, HEIGHT]
            configs.settings.window_width, configs.settings.window_height = configs.settings.window_size = RES
            configs.settings.window_center = RES[0]//2, RES[1]//2
            #------------------------------#
            p:str = configs.engine.resource_strings_seps.parameters
            signalbus.emit(f"{signals.DISPLAY_BUILDED_SCREEN}{p}once=true", ctxt={
            "RES": RES,
            "MIN_RES": configs.game.base_window_size})
        #------------------------------#
        return RES
    