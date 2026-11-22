import pygame as pg
from pathlib import Path
#-------------------------------------#
from engine.configs import configs
#-------------------------------------#
from engine.handlers.texture.atlas import TextureAtlas
from engine.handlers.texture.color_map import ColorMap
from engine.handlers.texture.loader import TextureLoader
from engine.handlers.texture.registry import TextureRegistry
from engine.handlers.texture.sheet import SpriteSheet, Animation, Animator
from engine.handlers.texture.texture_data import TextureData
from engine.handlers.texture.transformer import TextureTransformer, KEYS
#-------------------------------------#
from engine.resource_string.resource_reference import ResourceReference
#-------------------------------------#
from engine.utils.json import json_reader
from engine.utils.log import printlog
#-------------------------------------#
MAX_VARIANTS = 256
#=====================================#
class TextureHandler:
    #=====================================#
    def __init__(self, resource_manager=None):
        self.resource_manager = resource_manager
        if self.resource_manager is None:
            from game.globalclasses import globalclasses
            self.resource_manager = globalclasses.resource_string_manager
        if self.resource_manager is None:
            raise RuntimeError("TextureHandler requires a ResourceStringManager")
        #-------------------------------------#
        self.color_map:ColorMap = self._load_color_map()
        #-------------------------------------#
        self._atlas:TextureAtlas = TextureAtlas()
        self._registry:TextureRegistry = TextureRegistry(self._atlas, self.resource_manager)
        self._loader:TextureLoader = TextureLoader()
        self._transformer:TextureTransformer = TextureTransformer(self.color_map)
        #-------------------------------------#
        self._create_error_texture()
    #=====================================#
    def get(self, resource_string:str, parameters:dict=None) -> pg.Surface:
        #-------------------------------------#
        # parameters overrides values supplied by the Resource String (e.g. {"frame": 3, "color": "blue"}).
        resource:ResourceReference = self.resource_manager.parse(resource_string)
        string:str = resource.string
        #-------------------------------------#
        texture_data:TextureData = self._atlas.get(string)
        if texture_data is None:
            texture_data = self.register(resource_string)
        if texture_data is None:
            printlog.error(f"Cannot register texture {resource_string}; returning error image")
            return self.error_texture.image
        if texture_data.image is None:
            texture_data = self.load(resource_string)
        #-------------------------------------#
        if texture_data is None or texture_data.initial_image is None:
            return self.error_texture.image
        #-------------------------------------#
        final = dict(texture_data.parameters)
        final.update(resource.temporary_parameters)
        final.update(parameters or {})
        #-------------------------------------#
        key = self._variant_key(final)
        image = texture_data.variants.get(key)
        #-------------------------------------#
        if image is None:
            image = self._transformer.transform(texture_data, final)
            if len(texture_data.variants) >= MAX_VARIANTS:
                texture_data.variants.pop(next(iter(texture_data.variants)))
            texture_data.variants[key] = image
        #-------------------------------------#
        texture_data.image = image
        return image
    #=====================================#
    def get_sheet(self, resource_string:str) -> SpriteSheet | None:
        #-------------------------------------#
        texture_data:TextureData = self.get_texture_data(resource_string)
        if texture_data is None or texture_data.image is None:
            self.get(resource_string)
            texture_data = self.get_texture_data(resource_string)
        #-------------------------------------#
        if texture_data is None:
            return None
        return texture_data.sheet
    #=====================================#
    def get_texture_data(self, resource_string:str) -> TextureData | None:
        #-------------------------------------#
        string:str = self.resource_manager.parse(resource_string).string
        #-------------------------------------#
        return self._atlas.get(string)
    #=====================================#
    def register(self, resource_string:str) -> TextureData:
        return self._registry.register(resource_string)
    #=====================================#
    def add(self, texture_data:TextureData):
        self._atlas.add(texture_data)
    #=====================================#
    def load(self, resource_string:str) -> TextureData:
        #-------------------------------------#
        texture_data:TextureData = self.get_texture_data(resource_string)
        if texture_data is None:
            texture_data = self.register(resource_string)
        #-------------------------------------#
        if texture_data is None:
            return None
        texture_data = self._loader.load(texture_data)
        if texture_data is None:
            return None
        parameters = dict(texture_data.parameters)
        if texture_data.json_path:
            #-------------------------------------#
            for key, value in json_reader(texture_data.json_path, {}).items():
                parameters.setdefault(key, value)
        texture_data.parameters = parameters
        #-------------------------------------#
        if texture_data.sheet is None and "sheet" in texture_data.meta:
            texture_data.sheet = SpriteSheet(
                texture_data.initial_image.get_size(),
                texture_data.meta["sheet"]
            )
        #-------------------------------------#
        texture_data.image = self._transformer.transform(texture_data, parameters)
        #-------------------------------------#
        return texture_data
    #=====================================#
    def _variant_key(self, parameters:dict) -> tuple:
        #-------------------------------------#
        key = []
        for name in KEYS:
            value = parameters.get(name)
            if isinstance(value, list):
                value = tuple(value)
            key.append((name, value))
        return tuple(key)
    #=====================================#
    def _load_color_map(self) -> ColorMap | None:
        #-------------------------------------#
        # The game color map takes precedence over the engine color map.
        candidates = (
            (getattr(configs.paths, "game_color_map", None), getattr(configs.paths, "game_color_map_json", None)),
            (getattr(configs.paths, "engine_color_map", None), getattr(configs.paths, "engine_color_map_json", None)),
        )
        #-------------------------------------#
        for image_path, json_path in candidates:
            if not image_path or not Path(image_path).is_file():
                continue
            if json_path and not Path(json_path).is_file():
                json_path = None
            return ColorMap(image_path, json_path)
        #-------------------------------------#
        printlog.error("color_map.png not found, textures cannot be painted")
        return None
    #=====================================#
    def _create_error_texture(self):
        #-------------------------------------#
        try:
            image = pg.image.load(configs.paths.error_image).convert_alpha()
        except (FileNotFoundError, pg.error):
            image = pg.Surface((32, 32), pg.SRCALPHA)
            image.fill((255, 0, 255, 255))
        #-------------------------------------#
        texture = TextureData(
            resource=(
                f"{configs.engine.resource_type_marks.texture}"
                f"{configs.engine.resource_strings_seps.type}"
                f"{configs.engine.acronym}"
                f"{configs.engine.resource_strings_seps.namespace}"
                "error"
                ),
            path=configs.paths.error_image,
            image=image,
            initial_image=image.copy(),
            parameters={}
        )
        #-------------------------------------#
        self._atlas.add(texture)
        #-------------------------------------#
        self.error_texture = texture
    #=====================================#


# dave_width_30 = self.texture_handler.load("texture@pyk::dave?width=30")
# self.renderer.add_image(dict_to_class({
#     "image": dave_width_30.image,
#     "name": "texture@pyk::dave?width=30",
#     "priority": 0,
#     "position": [0, 0],
# }))
# dave_width_30 = self.texture_handler.load("texture@pyk::folder.dave?width=30")
# self.renderer.add_image(dict_to_class({
#     "image": dave_width_30.image,
#     "name": "texture@pyk::folder.dave?width=30",
#     "priority": 0,
#     "position": [0, 70],
# }))
# dave_width_50 = self.texture_handler.get("texture@pyk::folder.dave?#width=100")
# self.renderer.add_image(dict_to_class({
#     "image": dave_width_50,
#     "name": "texture@pyk::folder.dave?#width=30",
#     "priority": 0,
#     "position": [100, 0],
# }))

