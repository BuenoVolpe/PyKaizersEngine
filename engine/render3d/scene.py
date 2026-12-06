import itertools
from dataclasses import dataclass, field
import numpy as np
#============================================================#
from engine.render3d import math3d as m3
from engine.render3d.math3d import vec3
from engine.render3d.transform import Transform
from engine.render3d.camera import Camera3D
#============================================================#
_counter = itertools.count(1)
#============================================================#
class Node3D:
    #============================================================#
    # A scene-graph node: a Transform (+ children) and, optionally, a mesh and a material.
    #   mesh     -> MeshData | Resource String ("mesh@pyk::cube?size=2") | None
    #   material -> Material | None (default material)
    # Subclass it and override `update(dt)` for behavior; Scene3D.update() calls it every frame.
    #============================================================#
    def __init__(self, name:str|None=None, mesh=None, material=None, position=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1)):
        #------------------------------------------------------------#
        self.name:str = name or f"{type(self).__name__}.{next(_counter)}"
        self.transform = Transform(position, rotation, scale)
        self.mesh = mesh
        self.material = material
        self.visible:bool = True
        self.parent:Node3D|None = None
        self.children:list = []
        self.tags:set = set()
        self.data:dict = {}
    #============================================================#
    position = property(lambda self: self.transform.position, lambda self, v: setattr(self.transform, "position", v))
    rotation = property(lambda self: self.transform.rotation, lambda self, v: setattr(self.transform, "rotation", v))
    scale = property(lambda self: self.transform.scale, lambda self, v: setattr(self.transform, "scale", v))
    #============================================================#
    def add(self, child:"Node3D") -> "Node3D":
        if child.parent is not None:
            child.parent.remove(child)
        child.parent = self
        child.transform.parent = self.transform
        self.children.append(child)
        return child
    #----------------------------------------------------------------#
    def remove(self, child:"Node3D") -> bool:
        if child in self.children:
            self.children.remove(child)
            child.parent = None
            child.transform.parent = None
            return True
        return False
    #----------------------------------------------------------------#
    def walk(self):
        # depth-first: this node, then all descendants
        yield self
        for child in self.children[:]:
            yield from child.walk()
    #----------------------------------------------------------------#
    def is_visible(self) -> bool:
        node = self
        while node is not None:
            if not node.visible:
                return False
            node = node.parent
        return True
    #----------------------------------------------------------------#
    def update(self, delta_time:float):
        ...
    #----------------------------------------------------------------#
    @classmethod
    def from_model(cls, name:str, parts:list, position=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1)) -> "Node3D":
        # A pivot node with one child per model part (MeshHandler.get_model): each part keeps its own material.
        root = cls(name, None, None, position, rotation, scale)
        for index, mesh in enumerate(parts):
            root.add(cls(f"{name}.{index}", mesh, None))
        return root
#============================================================#
@dataclass
class DirectionalLight:
    direction:tuple = (-0.4, -1.0, -0.3)      # the way the light travels
    color:tuple = (1.0, 1.0, 1.0)
    intensity:float = 0.8
    #----------------------------------------------------------------#
    def unit_direction(self) -> np.ndarray:
        return m3.normalize(self.direction)
#----------------------------------------------------------------#
@dataclass
class PointLight:
    position:tuple = (0.0, 2.0, 0.0)
    color:tuple = (1.0, 0.9, 0.7)
    intensity:float = 1.0
    range:float = 10.0
    enabled:bool = True
#----------------------------------------------------------------#
@dataclass
class Fog:
    color:tuple = (0.04, 0.05, 0.08)
    near:float = 12.0
    far:float = 60.0
    enabled:bool = True
#============================================================#
class Scene3D:
    #============================================================#
    def __init__(self, camera:Camera3D|None=None, name:str="scene"):
        #------------------------------------------------------------#
        self.name = name
        self.root = Node3D("root")
        self.camera:Camera3D = camera or Camera3D()
        self.sun:DirectionalLight|None = DirectionalLight()
        self.point_lights:list = []
        self.ambient:tuple = (0.25, 0.25, 0.30)
        self.clear_color:tuple|None = None        # None -> configs.render3d.clear_color
        self.fog:Fog|None = None                  # None -> configs.render3d.fog
    #============================================================#
    def add(self, node:Node3D, parent:Node3D|None=None) -> Node3D:
        return (parent or self.root).add(node)
    #----------------------------------------------------------------#
    def remove(self, node:Node3D) -> bool:
        return node.parent.remove(node) if node.parent is not None else False
    #----------------------------------------------------------------#
    def add_light(self, light:PointLight) -> PointLight:
        self.point_lights.append(light)
        return light
    #============================================================#
    def nodes(self):
        for node in self.root.walk():
            if node is not self.root:
                yield node
    #----------------------------------------------------------------#
    def find(self, name:str) -> Node3D|None:
        return next((n for n in self.nodes() if n.name == name), None)
    #----------------------------------------------------------------#
    def find_tag(self, tag:str) -> list:
        return [n for n in self.nodes() if tag in n.tags]
    #----------------------------------------------------------------#
    def renderables(self):
        # visible nodes that have a mesh
        for node in self.nodes():
            if node.mesh is not None and node.is_visible():
                yield node
    #============================================================#
    def update(self, delta_time:float):
        for node in list(self.nodes()):
            node.update(delta_time)
    #----------------------------------------------------------------#
    def dump(self) -> str:
        lines = []
        def visit(node, depth):
            mesh = node.mesh if isinstance(node.mesh, str) else getattr(node.mesh, "name", None)
            lines.append("  " * depth + f"{node.name}" + (f"  [{mesh}]" if mesh else "") + ("" if node.visible else "  (hidden)"))
            for child in node.children:
                visit(child, depth + 1)
        for child in self.root.children:
            visit(child, 0)
        return "\n".join(lines) or "(empty scene)"
#============================================================#
