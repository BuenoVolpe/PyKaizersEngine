import pygame as pg
#=====================================#
class TextureData:
    #-------------------------------------#
    def __init__(self, resource:str, path:str, json_path:str=None, image:pg.Surface=None, initial_image:pg.Surface=None, parameters:dict=None):
        #-------------------------------------#
        self.resource:str = resource
        self.path:str = path
        self.json_path:str = json_path
        #-------------------------------------#
        self.image:pg.Surface = image
        self.initial_image:pg.Surface = initial_image or image
        #-------------------------------------#
        self.parameters:dict = dict(parameters or {})
        #-------------------------------------#
        self.meta:dict = {}         # Metadata loaded from the texture JSON file.
        self.sheet = None           # SpriteSheet instance, when the texture is a sprite sheet.
        self.variants:dict = {}     # Cached transformed images (frame, color, size, etc.).
        self.warned:set = set()
        #-------------------------------------#
        self._data:dict = {
            'resource': resource,
            'path': path,
            'json_path': json_path,
            'image': image,
            'initial_image': initial_image,
            'parameters': parameters,
        }
