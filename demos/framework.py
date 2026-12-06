import os
import sys
import importlib
from pathlib import Path
#============================================================#
# Engine configuration uses relative paths (assets/...), so demos run from the project root.
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
#============================================================#
import pygame as pg
#============================================================#
from main import Game
from engine.configs import configs
from engine.handlers.manifest import Manifest
from engine.utils.dict_to_class import dict_to_class
from engine.utils.json import json_reader
from engine.utils.log import printlog
#============================================================#
def apply_config(config:dict):
    #------------------------------------------------------------#
    # game.json -> engine configuration (direct assignment; nothing is written to assets/configs).
    engine:dict = config.get("engine", {})
    #------------------------------------------------------------#
    configs.game.window_title = config.get("title", "PyKaizers demo")
    configs.game.use_intro = engine.get("use_intro", False)
    #------------------------------------------------------------#
    width, height = engine.get("resolution", [320, 180])
    configs.game.base_window_size = [width, height]
    configs.game.base_window_width, configs.game.base_window_height = width, height
    configs.game.base_window_center = width // 2, height // 2
    configs.game.main_surface_background_color = engine.get("background", [20, 20, 28])
    #------------------------------------------------------------#
    configs.settings.window_size = engine.get("window_size", [width * 3, height * 3])
    configs.settings.do_limit_fps = True
    configs.settings.max_fps = engine.get("fps", 60)
    #------------------------------------------------------------#
    # [3D] "engine": {"render_mode": "3d", "render3d": {"fov": 75, "post": {"dither": 0.08}}}
    configs.game.render_mode = str(engine.get("render_mode", "2d")).lower()
    for key, value in engine.get("render3d", {}).items():
        target = getattr(configs.render3d, key, None)
        if isinstance(value, dict) and target is not None and hasattr(target, "__dict__"):
            for name, item in value.items():
                setattr(target, name, item)
        else:
            setattr(configs.render3d, key, value)
#============================================================#
def boot(folder:Path):
    #------------------------------------------------------------#
    # game.json identifies the game class: "scene": "tests.platformer.game:Platformer".
    folder = Path(folder)
    config = json_reader(folder / "game.json", {})
    apply_config(config)
    #------------------------------------------------------------#
    module_name, class_name = config["scene"].split(":")
    scene_class = getattr(importlib.import_module(module_name), class_name)
    #------------------------------------------------------------#
    game = Game()
    scene = scene_class(game, folder, config)
    return game, scene
#----------------------------------------------------------------#
def run(folder:Path):
    game, scene = boot(folder)
    game.run()
#============================================================#
class Demo:
    #============================================================#
    def __init__(self, game:Game, folder:Path, config:dict):
        #------------------------------------------------------------#
        self.game = game
        self.folder = Path(folder)
        self.config = config
        self.name = self.folder.name
        self.rules:dict = config.get("rules", {})
        self.texts:dict = config.get("texts", {})
        #------------------------------------------------------------#
        self.size:tuple = tuple(game.main_surface.get_size())
        self.screen_scale:float = self.size[0] / game.screen.get_width()
        self.mouse = pg.Vector2(self.size[0] / 2, self.size[1] / 2)
        #------------------------------------------------------------#
        self.assets = Manifest(self.folder / "assets.json", game.texture_handler, game.sound_handler, getattr(game, "mesh_handler", None))
        self.color_map = game.texture_handler.color_map
        controls = self.folder / "controls.json"
        if controls.is_file():
            game.input.add_file(controls)
        #------------------------------------------------------------#
        self.time:float = 0
        self.paused:bool = False
        self.fonts:dict = self._load_fonts(config.get("fonts", {}))
        #------------------------------------------------------------#
        self.canvas = pg.Surface(self.size, pg.SRCALPHA)
        game.renderer.add_image(dict_to_class({
            "image": self.canvas, "name": f"{self.name}.canvas",
            "priority": 10, "position": (0, 0)
        }))
        game.updater.add_object(dict_to_class({"object": self, "name": f"{self.name}.scene", "order": 0}))
        game.pyevents.add_object(dict_to_class({"obj": self, "name": f"{self.name}.events", "order": 0}))
        #------------------------------------------------------------#
        self.start()
    #============================================================#
    # Methods implemented by each demo.
    #============================================================#
    def start(self): ...
    def step(self, dt:float): ...
    def draw(self, surface:pg.Surface): ...
    def on_event(self, event:pg.event.Event): ...
    #============================================================#
    def update(self, delta_time:float):
        #------------------------------------------------------------#
        dt = min(delta_time, 1 / 20)
        self.time += dt
        if not self.paused:
            self.step(dt)
        #------------------------------------------------------------#
        self.canvas.fill((0, 0, 0, 0))
        self.draw(self.canvas)
    #----------------------------------------------------------------#
    def pyevents_handler(self, event:pg.event.Event):
        #------------------------------------------------------------#
        if event.type in (pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP):
            self.mouse.update(event.pos[0] * self.screen_scale, event.pos[1] * self.screen_scale)
        #------------------------------------------------------------#
        if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
            pg.event.post(pg.event.Event(pg.QUIT))
        #------------------------------------------------------------#
        self.on_event(event)
    #============================================================#
    # helpers
    #============================================================#
    def pressed(self, action:str) -> bool:
        return self.game.input.is_pressed(action)
    #----------------------------------------------------------------#
    def down(self, action:str) -> bool:
        return self.game.input.is_down(action)
    #----------------------------------------------------------------#
    def sfx(self, name:str):
        self.assets.play(name)
    #----------------------------------------------------------------#
    def _load_fonts(self, data:dict) -> dict:
        #------------------------------------------------------------#
        data = data or {
            "hud": {"file": "assets/engine/fonts/StepalangeShort.ttf", "size": 10},
            "title": {"file": "assets/engine/fonts/Ithaca.ttf", "size": 16},
        }
        fonts = {}
        for name, entry in data.items():
            try:
                fonts[name] = pg.font.Font(entry["file"], entry["size"])
            except (FileNotFoundError, OSError, pg.error):
                printlog.error(f"font {entry['file']} not found, using default")
                fonts[name] = pg.font.Font(None, entry["size"] + 4)
        return fonts
    #----------------------------------------------------------------#
    def text(self, surface:pg.Surface, string, pos, color=(240, 240, 240), font:str="hud", anchor:str="topleft", shadow:bool=True):
        #------------------------------------------------------------#
        image = self.fonts[font].render(str(string), False, color)
        rect = image.get_rect(**{anchor: (int(pos[0]), int(pos[1]))})
        if shadow:
            surface.blit(self.fonts[font].render(str(string), False, (10, 10, 20)), rect.move(1, 1))
        surface.blit(image, rect)
        return rect
    #----------------------------------------------------------------#
    def blit_center(self, surface:pg.Surface, image:pg.Surface, pos):
        surface.blit(image, image.get_rect(center=(int(pos[0]), int(pos[1]))))
