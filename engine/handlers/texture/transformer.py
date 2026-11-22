import pygame as pg
#=====================================#
from engine.utils.log import printlog
#=====================================#
# Parameters that change the image (only these are included in the cache key).
KEYS = ("rect", "frame", "color", "colorkey", "flip_x", "flip_y", "scale", "width", "height", "angle")
#=====================================#
class TextureTransformer:
    #=====================================#
    def __init__(self, color_map=None):
        self.color_map = color_map
    #=====================================#
    def transform(self, texture_data, parameters:dict):
        #=====================================#
        if texture_data.initial_image is None:
            return None
        #-------------------------------------#
        image = texture_data.initial_image
        #-------------------------------------#
        image = self._apply_frame(image, texture_data, parameters)
        image = self._apply_color(image, texture_data, parameters)
        image = self._apply_flip(image, parameters)
        #-------------------------------------#
        scale = parameters.get("scale", 1)
        width = parameters.get("width", int(image.get_width() * scale))
        height = parameters.get("height", int(image.get_height() * scale))
        angle = parameters.get("angle", 0)
        #-------------------------------------#
        image = self._apply_size(image, width, height)
        image = self._apply_angle(image, angle)
        #-------------------------------------#
        return image
    #=====================================#
    def _apply_frame(self, image:pg.Surface, texture_data, parameters:dict) -> pg.Surface:
        #-------------------------------------#
        rect = parameters.get("rect")
        #-------------------------------------#
        if rect is None and parameters.get("frame") is not None:
            #-------------------------------------#
            if texture_data.sheet is None:
                printlog.error(f"{texture_data.resource} is not a sprite sheet")
                return image
            #-------------------------------------#
            rect = texture_data.sheet.rect(parameters["frame"])
            if rect is None:
                printlog.error(f"{texture_data.resource} has no frame {parameters['frame']!r}")
                return image
        #-------------------------------------#
        if rect is None:
            return image
        #-------------------------------------#
        rect = pg.Rect(rect).clip(image.get_rect())
        if rect.width == 0 or rect.height == 0:
            return image
        return image.subsurface(rect).copy()
    #=====================================#
    def _apply_color(self, image:pg.Surface, texture_data, parameters:dict) -> pg.Surface:
        #-------------------------------------#
        color = parameters.get("color")
        use_colorkey = parameters.get("colorkey", texture_data.meta.get("use_colorkey", False))
        #-------------------------------------#
        if self.color_map is None:
            return image
        #-------------------------------------#
        if color is None:
            return self.color_map.remove_colorkey(image) if use_colorkey else image
        #-------------------------------------#
        allowed = texture_data.meta.get("colors")
        if allowed and self.color_map.row_of(color) not in [self.color_map.row_of(name) for name in allowed]:
            #-------------------------------------#
            if color not in texture_data.warned:
                texture_data.warned.add(color)
                printlog.error(f"{texture_data.resource} cannot be painted {color!r}, allowed: {allowed}")
            return image
        #-------------------------------------#
        use_transparent = texture_data.meta.get("use_colorkey_on_color_map", True)
        return self.color_map.paint(image, color, use_transparent)
    #=====================================#
    def _apply_flip(self, image:pg.Surface, parameters:dict) -> pg.Surface:
        #-------------------------------------#
        flip_x = bool(parameters.get("flip_x", False))
        flip_y = bool(parameters.get("flip_y", False))
        #-------------------------------------#
        if flip_x or flip_y:
            image = pg.transform.flip(image, flip_x, flip_y)
        #-------------------------------------#
        return image
    #=====================================#
    def _apply_size(self, image:pg.Surface, width:int, height:int) -> pg.Surface:
        #-------------------------------------#
        if (width != image.get_width() or height != image.get_height()):
            image = pg.transform.scale(image,(width, height))
        #-------------------------------------#
        return image
    #=====================================#
    def _apply_angle(self, image:pg.Surface, angle:float) -> pg.Surface:
        #-------------------------------------#
        if angle != 0:
            #-------------------------------------#
            image = pg.transform.rotate(
                image,
                angle
            )
        #-------------------------------------#
        return image
