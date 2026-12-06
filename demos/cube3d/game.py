import math
from demos.framework3d import Demo3D, pg, configs
#============================================================#
from engine.render3d.controllers import OrbitController
from engine.render3d.scene import PointLight, Fog
#============================================================#
class Cube3D(Demo3D):
    #============================================================#
    # Minimal 3D scene: three primitives, a floor, a moving point light and an orbit camera.
    #============================================================#
    def start(self):
        #------------------------------------------------------------#
        scene = self.scene
        scene.clear_color = (0.10, 0.12, 0.20)
        scene.ambient = (0.28, 0.30, 0.38)
        scene.sun.direction, scene.sun.intensity = (-0.5, -1.0, -0.35), 0.65
        scene.fog = Fog(color=(0.10, 0.12, 0.20), near=14, far=40, enabled=False)
        #------------------------------------------------------------#
        self.spawn("floor", "floor", "floor")
        self.crate = self.spawn("crate", "crate", "crate", position=(-3.0, 0.8, 0))
        self.ball = self.spawn("ball", "ball", "ball", position=(0, 0.8, 0))
        self.pillar = self.spawn("pillar", "pillar", "pillar", position=(3.0, 1.2, 0))
        self.spawn("house", "house", "house", position=(0, 0, -7.5))      # loaded from assets/engine/models/house.obj
        # a textured low-poly character: assets/engine/models/characters/hero.obj + hero.png (the PNG is its texture,
        # so the node needs no material). `height=1.8&ground=true` scales it to 1.8 m with the feet at y = 0.
        self.hero = self.spawn("hero", "hero", None, position=(0.0, 0.0, 3.6))
        self.lamp = self.spawn("lamp", "lamp", "lamp")
        self.light = scene.add_light(PointLight(color=(1.0, 0.8, 0.55), intensity=1.6, range=9.0))
        #------------------------------------------------------------#
        self.orbit = OrbitController(self.game, self.camera, target=(0, 1.0, 0), distance=self.rules["orbit_distance"],
                                     auto_rotate=self.rules["auto_rotate"])
        self.ps1 = False
        self.palette = False
    #============================================================#
    def step(self, dt:float):
        #------------------------------------------------------------#
        cfg = configs.render3d
        self.crate.rotation[1] += dt * 0.9
        self.crate.rotation[0] += dt * 0.35
        self.ball.position[1] = 0.8 + math.sin(self.time * 2.0) * 0.25
        self.pillar.rotation[1] -= dt * 0.5
        self.hero.rotation[1] += dt * 0.7
        #------------------------------------------------------------#
        angle = self.time * 1.3
        radius = self.rules["light_radius"]
        self.lamp.position = (math.cos(angle) * radius, 2.0 + math.sin(angle * 0.7) * 0.5, math.sin(angle) * radius)
        self.light.position = tuple(self.lamp.position)
        #------------------------------------------------------------#
        if self.hotkey("cube3d.ps1"):
            self.ps1 = not self.ps1
            cfg.ps1.vertex_snap = cfg.ps1.affine_textures = self.ps1
        if self.hotkey("cube3d.palette"):
            self.palette = not self.palette
            self.renderer.set_palette("gray" if self.palette else None)
            cfg.post.dither = 0.12 if self.palette else 0.0
        if self.hotkey("cube3d.wire"):
            self.renderer.wireframe = not self.renderer.wireframe
        if self.hotkey("cube3d.fog"):
            self.scene.fog.enabled = not self.scene.fog.enabled
        if self.hotkey("cube3d.grid"):
            self.renderer.show_grid = not self.renderer.show_grid
        #------------------------------------------------------------#
        self.orbit.update(dt)
    #============================================================#
    def draw(self, surface:pg.Surface):
        self.text(surface, self.texts["title"], (6, 4), (255, 230, 150), "title")
        self.text(surface, self.texts["help"], (6, 22), (200, 210, 230))
        self.text(surface, self.texts["keys"], (6, 168), (170, 190, 220), anchor="bottomleft")
#============================================================#
