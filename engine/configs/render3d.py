from engine.configs.base import ConfigsBase
#================================#
# Defaults used when assets/configs/render3d.json (or its default file) omits a key.
DEFAULTS = {
    "fov": 70.0, "near": 0.1, "far": 300.0,
    "resolution": None, "render_scale": 1.0,
    "clear_color": [0.04, 0.05, 0.08],
    "cull_face": True, "frustum_culling": True,
    "post": {"palette": None, "color_levels": 0, "dither": 0.0},
    "ps1": {"vertex_snap": False, "affine_textures": False},
    "fog": {"enabled": False, "color": [0.04, 0.05, 0.08], "near": 12.0, "far": 60.0},
}
#================================#
class Render3D(ConfigsBase):
    def __init__(self, path:str="assets/configs/render3d.json"):
        super().__init__(path)
    #================================#
    def set_essential_values(self):
        """fill the 3D renderer defaults that are missing from the JSON"""
        for key, default in DEFAULTS.items():
            #--------------------------------#
            if isinstance(default, dict):
                current = getattr(self, key, None)
                if isinstance(current, ConfigsBase):
                    for name, value in default.items():
                        if not hasattr(current, name):
                            setattr(current, name, value)
                else:
                    data = dict(default)
                    if isinstance(current, dict):
                        data.update(current)
                    self.create_subclass(data, key)
            #--------------------------------#
            elif not hasattr(self, key):
                setattr(self, key, default)
#================================#
