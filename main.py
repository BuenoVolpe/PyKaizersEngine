import pygame as pg
import time
from sys import exit
#=====================================#
from engine.configs import configs
from engine.utils.dict_to_class import dict_to_class
#=====================================#
from engine.resource_string import ResourceStringManager
from engine.object_registry import ObjectRegistry
from engine.input import InputManager
#-------------------------------------#
from engine.handlers.texture import TextureHandler
from engine.handlers.intro import IntroHandler
from engine.handlers.sound import SoundHandler
from engine.devtools import DeveloperConsole
#-------------------------------------#
from engine.signalbus import signalbus
#-------------------------------------#
from engine.utils.log import printlog
from game.globalclasses import globalclasses
#=====================================#
from game.main.display import Display
from game.main.pyevents import PyEvents
from game.main.renderer import Renderer
from game.main.updater import Updater
#=====================================#
pg.init()
#=====================================#
class Game:
    #=====================================#
    def __init__(self):
        self._load()
        #-------------------------------------#
    def _load(self):
        #-------------------------------------#
        self.prev_time:float = time.perf_counter() 
        self.time:float = 0 
        #-------------------------------------#
        self.object_registry = ObjectRegistry()
        self.input = InputManager()
        self.resource_string_manager:ResourceStringManager = ResourceStringManager(self.object_registry)
        self.debug_enabled = False
        self.object_registry.register("object@pyk::game", self)
        self.resource_string_manager.register("object@pyk::game", self)
        signalbus.set_resource_manager(self.resource_string_manager)
        # self.resource_string_manager.parse("type@pyk::context$path!extra?par='value'&#temppar='value2'")
        #-------------------------------------#
        globalclasses.resource_string_manager = self.resource_string_manager
        globalclasses.signalbus = signalbus # type: ignore
        #-------------------------------------#
        self.display:Display= Display()
        self.pyevents:PyEvents= PyEvents()
        self.pyevents.game = self # type: ignore
        self.resource_string_manager.register("object@pyk::display", self.display)
        self.resource_string_manager.register("object@pyk::pyevents", self.pyevents)
        # self.loader:Loader= Loader()
        # [3D] render_mode "3d" swaps the 2D surface renderer for the OpenGL one (engine/render3d).
        self.render_mode:str = self.display.render_mode
        if self.render_mode == "3d":
            from engine.render3d.renderer3d import Renderer3D
            self.renderer:Renderer= Renderer3D(self.display, self.resource_string_manager)
        else:
            self.renderer:Renderer= Renderer()
        self.updater:Updater= Updater()
        self.resource_string_manager.register("object@pyk::updater", self.updater)
        #-------------------------------------#
        self.texture_handler:TextureHandler= TextureHandler(self.resource_string_manager)
        self.sound_handler:SoundHandler = SoundHandler(self.resource_string_manager)
        console_key_names = self.input.bindings.get("engine.toggle_console", ["F2"])
        console_keys = {self.input._key_code(name) or pg.K_F2 for name in console_key_names}
        console_key = next(iter(console_keys), pg.K_F2)
        self.console:DeveloperConsole = DeveloperConsole(self, console_key)
        self.console.toggle_keys = console_keys or {pg.K_F2}
        self.object_registry.register("object@pyk::console", self.console)
        self.resource_string_manager.register("object@pyk::console", self.console)
        self.object_registry.register("object@pyk::renderer", self.renderer)
        self.object_registry.register("object@pyk::input", self.input)
        self.object_registry.register("object@pyk::texture_handler", self.texture_handler)
        self.object_registry.register("object@pyk::sound_handler", self.sound_handler)
        self.resource_string_manager.register("object@pyk::renderer", self.renderer)
        self.resource_string_manager.register("object@pyk::input", self.input)
        self.resource_string_manager.register("object@pyk::texture_handler", self.texture_handler)
        self.resource_string_manager.register("object@pyk::sound_handler", self.sound_handler)
        commands_path = "assets/configs/default/commands.json"
        try:
            self.console.load_definitions(commands_path)
        except FileNotFoundError:
            pass
        try:
            self.resource_string_manager.load_definitions("assets/configs/default/resources.json")
        except FileNotFoundError:
            pass
        self.renderer.console = self.console # type: ignore
        #-------------------------------------#
        # [3D] mesh/shader handlers live in the renderer (they need the OpenGL context).
        self.mesh_handler = None
        self.shader_handler = None
        if self.render_mode == "3d":
            self.renderer.attach(self) # type: ignore
            self.mesh_handler = self.renderer.mesh_handler # type: ignore
            self.shader_handler = self.renderer.shader_handler # type: ignore
            self.resource_string_manager.register("object@pyk::renderer3d", self.renderer, replace=True)
        #-------------------------------------#
        self.screen = self.display.screen
        self.main_surface = self.display.main_surface
        #-------------------------------------#
        self.clock = pg.time.Clock()
        #-------------------------------------#
        self.intro_handler:IntroHandler|None = None
        if configs.game.use_intro: # type: ignore
            self.intro_handler = IntroHandler(
                    surface=self.screen,
                    gif_path=configs.game.intro.gif_path, # type: ignore
                    sound_path=configs.game.intro.audio_path, # type: ignore
                    present=(lambda: self.renderer.present_surface(self.screen)) if self.render_mode == "3d" else None # type: ignore
                )
            self.resource_string_manager.register("object@pyk::intro_handler", self.intro_handler)
        #-------------------------------------#
        # signalbus.subscribe("signal@pyk::test.print", lambda : print("hello"))
    #=====================================#
    def get_delta_time(self) -> float:
        now:float = time.perf_counter()
        dt:float = now - self.prev_time
        self.prev_time:float = now
        return dt
    #-------------------------------------#
    def pass_time(self, dt:float) -> float:
        self.time += dt * 1000
        return self.time
    #=====================================#
    def display_update(self):
        #-------------------------------------#
        if self.display.is_gl: # [3D] an OPENGL window is presented with flip()
            pg.display.flip()
        else:
            pg.display.update()
        #-------------------------------------#
        if configs.settings.show_fps_in_title:
            pg.display.set_caption(f"{configs.game.window_title} | {self.clock.get_fps():.0f}")
        #-------------------------------------#
        if configs.settings.do_limit_fps: # type: ignore
            self.clock.tick(configs.settings.max_fps)
        #-------------------------------------#
        else:
            self.clock.tick()
    #=====================================#
    def step(self, delta_time:float) -> bool:
        # One frame: events -> update -> render. Returns False when the game requests shutdown.
        #-------------------------------------#
        results:dict = self.pyevents.handle(delta_time=delta_time)
        if results.get("quit"):
            return False
        self.updater.update(delta_time=delta_time)
        self.input.end_frame()
        self.renderer.draw(self.main_surface, self.screen, delta_time=delta_time)
        return True
    #=====================================#
    def shutdown(self):
        if hasattr(self, "sound_handler"): self.sound_handler.shutdown()
        pg.quit()

    def run(self):
        #-------------------------------------#
        try:
            #-------------------------------------#
            if self.intro_handler is not None:
                if not self.intro_handler.play():
                    return
            #-------------------------------------#
            running = True
            #-------------------------------------#
            while running:
                #-------------------------------------#
                delta_time:float = self.get_delta_time()
                #-------------------------------------#
                self.pass_time(delta_time)
                #-------------------------------------#
                running = self.step(delta_time)
                #-------------------------------------#
                self.display_update()
                #-------------------------------------#
        finally:
            self.shutdown()
#=====================================#
if __name__ == "__main__":
    #-------------------------------------#
    game:Game = Game()
    game.run()
    #-------------------------------------#

