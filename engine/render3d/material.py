from dataclasses import dataclass, field
#============================================================#
def _color(value, default=(1.0, 1.0, 1.0, 1.0)) -> tuple:
    # accepts [r, g, b] or [r, g, b, a] in 0..1 or 0..255
    if value is None:
        return default
    value = [float(v) for v in value]
    if len(value) == 3:
        value.append(1.0 if max(value) <= 1.0 else 255.0)
    if max(value) > 1.0:
        value = [v / 255.0 for v in value]
    return tuple(value[:4])
#============================================================#
@dataclass
class Material:
    #============================================================#
    # How a mesh is shaded. `texture` can be:
    #   * a Resource String ("texture@pyk::dave", resolved by the TextureHandler, so color-map palettes work),
    #   * an ImageData (procedural / raw pixels),
    #   * None (flat color).
    #============================================================#
    name:str = "material"
    color:tuple = (1.0, 1.0, 1.0, 1.0)
    texture:object = None
    texture_params:dict = field(default_factory=dict)
    shader:str = "lit"
    unlit:bool = False
    transparent:bool = False
    alpha_cutoff:float = 0.0
    double_sided:bool = False
    uv_scale:tuple = (1.0, 1.0)
    uv_offset:tuple = (0.0, 0.0)
    filter:str = "nearest"            # "nearest" | "linear"
    #============================================================#
    @classmethod
    def from_dict(cls, data:dict, name:str="material") -> "Material":
        #------------------------------------------------------------#
        # {"texture": "texture@pyk::dave", "color": [255, 200, 200], "unlit": true, "uv_scale": [4, 4]}
        known = {"texture", "texture_params", "shader", "unlit", "transparent", "alpha_cutoff",
                 "double_sided", "filter"}
        values = {key: data[key] for key in known if key in data}
        material = cls(name=data.get("name", name), color=_color(data.get("color")), **values)
        if "uv_scale" in data: material.uv_scale = tuple(float(v) for v in data["uv_scale"])
        if "uv_offset" in data: material.uv_offset = tuple(float(v) for v in data["uv_offset"])
        if material.color[3] < 1.0:
            material.transparent = True
        return material
    #----------------------------------------------------------------#
    def copy(self, **changes) -> "Material":
        from dataclasses import replace
        return replace(self, **changes)
#============================================================#
DEFAULT_MATERIAL = Material(name="default")
#============================================================#
