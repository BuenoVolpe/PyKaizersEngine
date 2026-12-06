import numpy as np
#============================================================#
class ImageData:
    #============================================================#
    # RGBA8 pixels, row 0 = TOP (like an image file). The renderer flips it on upload.
    # Procedural textures are made with numpy only, so they never touch pygame.
    #============================================================#
    def __init__(self, width:int, height:int, rgba:bytes, name:str="image"):
        if len(rgba) != width * height * 4:
            raise ValueError("ImageData size mismatch")
        self.width, self.height, self.rgba, self.name = int(width), int(height), bytes(rgba), name
    #============================================================#
    @classmethod
    def from_array(cls, array:np.ndarray, name:str="image") -> "ImageData":
        array = np.asarray(array)
        if array.ndim == 2:
            array = np.stack([array] * 3, axis=-1)
        if array.shape[2] == 3:
            array = np.concatenate([array, np.full(array.shape[:2] + (1,), 255, array.dtype)], axis=2)
        h, w = array.shape[:2]
        return cls(w, h, np.ascontiguousarray(array, dtype=np.uint8).tobytes(), name)
    #----------------------------------------------------------------#
    @classmethod
    def from_file(cls, path, name:str|None=None) -> "ImageData":
        # PNG / JPG / ... through Pillow (already a dependency of the engine)
        from PIL import Image
        with Image.open(path) as image:
            return cls.from_pil(image, name or str(path))
    #----------------------------------------------------------------#
    @classmethod
    def from_bytes(cls, data:bytes, name:str="image") -> "ImageData":
        import io
        from PIL import Image
        with Image.open(io.BytesIO(data)) as image:
            return cls.from_pil(image, name)
    #----------------------------------------------------------------#
    @classmethod
    def from_pil(cls, image, name:str="image") -> "ImageData":
        rgba = image.convert("RGBA")
        return cls(rgba.width, rgba.height, rgba.tobytes(), name)
    #----------------------------------------------------------------#
    @classmethod
    def from_surface(cls, surface, name:str="surface") -> "ImageData":
        import pygame as pg
        convert = getattr(pg.image, "tobytes", None) or pg.image.tostring
        w, h = surface.get_size()
        return cls(w, h, convert(surface, "RGBA", False), name)
    #============================================================#
    def to_array(self) -> np.ndarray:
        return np.frombuffer(self.rgba, np.uint8).reshape(self.height, self.width, 4)
    #----------------------------------------------------------------#
    def gl_bytes(self) -> bytes:
        # OpenGL's (0, 0) is the bottom-left corner: flip rows.
        return np.ascontiguousarray(self.to_array()[::-1]).tobytes()
#============================================================#
# procedural textures
#============================================================#
def solid(color=(255, 255, 255), size:int=2) -> ImageData:
    return ImageData.from_array(np.full((size, size, 4), (*color[:3], 255), np.uint8), "solid")
#----------------------------------------------------------------#
def checker(size:int=64, cells:int=8, a=(200, 200, 200), b=(90, 90, 100)) -> ImageData:
    ys, xs = np.mgrid[0:size, 0:size]
    mask = ((xs * cells // size) + (ys * cells // size)) % 2 == 0
    image = np.where(mask[..., None], np.array(a, np.uint8), np.array(b, np.uint8))
    return ImageData.from_array(image, "checker")
#----------------------------------------------------------------#
def bricks(size:int=64, rows:int=4, brick=(150, 70, 55), mortar=(70, 62, 60), seed:int=1) -> ImageData:
    rng = np.random.default_rng(seed)
    image = np.zeros((size, size, 3), np.uint8)
    image[:] = mortar
    h = size // rows
    w = size // 2
    for r in range(rows):
        shift = (w // 2) if r % 2 else 0
        for c in range(-1, 3):
            x0 = c * w + shift
            tone = rng.integers(-18, 18)
            color = np.clip(np.array(brick, int) + tone, 0, 255)
            xa, xb = max(x0 + 1, 0), min(x0 + w - 1, size)
            if xb > xa:
                image[r * h + 1:(r + 1) * h - 1, xa:xb] = color
    return ImageData.from_array(image, "bricks")
#----------------------------------------------------------------#
def noise(size:int=64, base=(110, 110, 110), amount:int=30, seed:int=1) -> ImageData:
    rng = np.random.default_rng(seed)
    n = rng.integers(-amount, amount + 1, (size, size, 1))
    return ImageData.from_array(np.clip(np.array(base, int) + n, 0, 255).astype(np.uint8), "noise")
#----------------------------------------------------------------#
def gradient(size:int=64, top=(255, 255, 255), bottom=(0, 0, 0)) -> ImageData:
    t = np.linspace(0, 1, size)[:, None, None]
    image = np.array(top, float) * (1 - t) + np.array(bottom, float) * t
    return ImageData.from_array(np.repeat(image, size, axis=1).astype(np.uint8), "gradient")
#============================================================#
