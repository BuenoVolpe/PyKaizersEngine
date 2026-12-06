from demos.framework import Demo, run, boot, pg, configs
#============================================================#
from engine.render3d.camera import Camera3D
from engine.render3d.scene import Scene3D, Node3D
#============================================================#
class Demo3D(Demo):
    #============================================================#
    # Base class for 3D demos. A Demo with a Scene3D and helpers. Requires "engine": {"render_mode": "3d"} in game.json.
    #   self.scene     the active Scene3D (already registered in the renderer and the updater)
    #   self.camera    scene.camera
    #   self.debug     renderer.debug (immediate-mode debug lines)
    #   self.mesh(name) / self.material(name)    entries of the demo's assets.json ("meshes" / "materials")
    # The 2D `draw(surface)` of Demo is the HUD drawn over the 3D image (resolution = "engine.resolution").
    #============================================================#
    def __init__(self, game, folder, config):
        #------------------------------------------------------------#
        if getattr(game, "render_mode", "2d") != "3d":
            raise RuntimeError('Demo3D needs "engine": {"render_mode": "3d"} in game.json')
        cfg = configs.render3d
        self.renderer = game.renderer
        self.camera = Camera3D(cfg.fov, cfg.near, cfg.far)
        self.scene = Scene3D(self.camera, name=folder.name if hasattr(folder, "name") else "demo")
        self.renderer.set_scene(self.scene)
        self.debug = self.renderer.debug
        super().__init__(game, folder, config)        # calls start()
    #============================================================#
    def mesh(self, name:str, **overrides):
        return self.assets.mesh(name, **overrides)
    #----------------------------------------------------------------#
    def material(self, name:str):
        return self.assets.material(name)
    #----------------------------------------------------------------#
    def spawn(self, name:str, mesh=None, material=None, position=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), parent=None) -> Node3D:
        # mesh / material: manifest names (str without "@"), Resource Strings, or objects.
        if isinstance(mesh, str) and "@" not in mesh:
            mesh = self.mesh(mesh)
        if isinstance(material, str):
            material = self.material(material)
        return self.scene.add(Node3D(name, mesh, material, position, rotation, scale), parent)
    #----------------------------------------------------------------#
    def spawn_model(self, name:str, resource:str, position=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), parent=None, **parameters) -> Node3D:
        # A model file (.obj/.glb/.gltf) with all its materials: a pivot node + one child per part.
        parts = self.game.mesh_handler.get_model(resource, parameters or None)
        return self.scene.add(Node3D.from_model(name, parts, position, rotation, scale), parent)
    #----------------------------------------------------------------#
    @property
    def console_open(self) -> bool:
        return bool(self.game.console.visible)
    #----------------------------------------------------------------#
    def hotkey(self, action:str) -> bool:
        # key pressed this frame (ignored while the developer console is typing)
        return (not self.console_open) and self.pressed(action)
#============================================================#
