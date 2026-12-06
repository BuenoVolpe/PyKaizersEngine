import math
import numpy as np
from demos.framework3d import Demo3D, pg, configs
from engine.utils.json import json_reader
from engine.utils.log import printlog
#============================================================#
from engine.physics3d import AABB, CollisionWorld
from engine.render3d import mesh as meshlib, math3d as m3
from engine.render3d.audio3d import PositionalSound
from engine.render3d.controllers import FPSController
from engine.render3d.scene import PointLight
#============================================================#
class Walk3D(Demo3D):
    #============================================================#
    # First-person walk through an ASCII map (levels.json): batched static walls, AABB collision,
    # torches (point lights), PS1-style rendering, collectible coins and positional ambient sound.
    #============================================================#
    def start(self):
        #------------------------------------------------------------#
        data = json_reader(self.folder / "levels.json", {})
        self.cell:float = float(data.get("cell", 2.0))
        self.wall_height:float = float(data.get("wall_height", 3.0))
        self.levels:list = data.get("levels", [])
        self.level_index = 0
        self.ps1, self.palette, self.show_boxes = True, False, False
        self.ambient_sound = None
        self.player = None
        self.build_level(self.level_index)
    #============================================================#
    def cell_center(self, cx:int, cz:int) -> np.ndarray:
        return np.array([(cx + 0.5) * self.cell, 0.0, (cz + 0.5) * self.cell])
    #----------------------------------------------------------------#
    def build_level(self, index:int):
        #------------------------------------------------------------#
        scene = self.scene
        for node in list(scene.nodes()):
            if node.parent is scene.root:
                scene.remove(node)
        scene.point_lights.clear()
        if self.ambient_sound is not None:
            self.ambient_sound.stop()
            self.ambient_sound = None
        #------------------------------------------------------------#
        rows = self.levels[index]["map"]
        depth, width = len(rows), max(len(r) for r in rows)
        cell, height = self.cell, self.wall_height
        scene.ambient = (0.16, 0.15, 0.20)
        scene.sun = None
        #------------------------------------------------------------#
        self.world = CollisionWorld(cell_size=cell * 2)
        self.world.add_box((width * cell / 2, -0.5, depth * cell / 2), (width * cell + 4, 1.0, depth * cell + 4), tag="floor")
        walls, start, torches, self.coins = [], (1, 1), [], []
        for cz, row in enumerate(rows):
            for cx, char in enumerate(row):
                center = self.cell_center(cx, cz)
                if char == "#":
                    walls.append((meshlib.cube((cell, height, cell)), m3.translation(center + (0, height / 2, 0))))
                    self.world.add_box(center + (0, height / 2, 0), (cell, height, cell), tag="wall")
                elif char == "P":
                    start = (cx, cz)
                elif char == "L":
                    torches.append(center)
                elif char == "o":
                    coin = self.spawn(f"coin.{cx}.{cz}", "coin", "coin", position=center + (0, 0.9, 0))
                    coin.tags.add("coin")
                    self.coins.append(coin)
        #------------------------------------------------------------#
        # ONE mesh for all walls = ONE draw call (MeshData.merge)
        self.spawn("walls", meshlib.MeshData.merge(walls, "walls"), "wall")
        size = (width * cell, depth * cell)
        mid = (width * cell / 2, 0.0, depth * cell / 2)
        self.spawn("floor", meshlib.plane(size, uv_scale=width), "floor", position=mid)
        self.spawn("ceiling", meshlib.plane(size, uv_scale=width), "ceiling", position=(mid[0], height, mid[2]), rotation=(math.pi, 0, 0))
        #------------------------------------------------------------#
        for position in torches:
            at = position + (0, 2.2, 0)
            self.spawn("torch", "torch", "torch", position=at)
            scene.add_light(PointLight(position=tuple(at), color=(1.0, 0.62, 0.30), intensity=1.5, range=self.rules["torch_range"]))
        self.torch_lights = list(scene.point_lights)
        self.player_light = scene.add_light(PointLight(color=(0.85, 0.85, 1.0), intensity=0.55, range=7.0))
        #------------------------------------------------------------#
        self.player = FPSController(self.game, self.camera, self.world, self.cell_center(*start), self.rules, yaw=0.0)
        self.start_position = self.cell_center(*start)
        self.score, self.total, self.won = 0, len(self.coins), False
        #------------------------------------------------------------#
        if torches:
            try:
                self.ambient_sound = PositionalSound(self.game.sound_handler, "sound@pyk::sfx.horro_ambience", torches[0] + (0, 1.5, 0),
                                                     volume=self.rules.get("ambient_volume", 0.6), ref_distance=3.0, max_distance=22.0)
            except Exception as error:                # no audio device, missing codec...
                printlog.error(f"ambient sound disabled: {error}")
        printlog.success(f"level {self.levels[index]['name']}: {len(self.world)} colliders, {self.total} coins")
    #============================================================#
    def step(self, dt:float):
        #------------------------------------------------------------#
        cfg = configs.render3d
        self.player.update(dt)
        self.player_light.position = tuple(self.player.eye)
        if self.ambient_sound is not None:
            self.ambient_sound.update(self.camera)
        #------------------------------------------------------------#
        for i, light in enumerate(self.torch_lights):             # torch flicker
            light.intensity = 1.35 + 0.18 * math.sin(self.time * 9.0 + i * 2.1) + 0.08 * math.sin(self.time * 23.0 + i)
        #------------------------------------------------------------#
        body = self.player.position + (0.0, 0.9, 0.0)
        for coin in list(self.coins):
            coin.rotation[1] += dt * 2.4
            coin.position[1] = 0.9 + math.sin(self.time * 3.0 + coin.position[0]) * 0.12
            if np.linalg.norm(coin.position - body) < self.rules["coin_radius"]:
                self.coins.remove(coin)
                self.scene.remove(coin)
                self.score += 1
                self.sfx("coin")
                if not self.coins:
                    self.won = True
                    self.sfx("win")
        #------------------------------------------------------------#
        if self.hotkey("walk3d.ps1"):
            self.ps1 = not self.ps1
            cfg.ps1.vertex_snap = cfg.ps1.affine_textures = self.ps1
        if self.hotkey("walk3d.palette"):
            self.palette = not self.palette
            self.renderer.set_palette("gray" if self.palette else None)
            cfg.post.dither = 0.12 if self.palette else 0.0
        if self.hotkey("walk3d.wire"):
            self.renderer.wireframe = not self.renderer.wireframe
        if self.hotkey("walk3d.fog"):
            cfg.fog.enabled = not cfg.fog.enabled
        if self.hotkey("walk3d.boxes"):
            self.show_boxes = not self.show_boxes
        if self.hotkey("walk3d.restart"):
            self.build_level(self.level_index)
        #------------------------------------------------------------#
        if self.show_boxes:
            probe = self.player.aabb.expanded(4.0)
            for box in self.world.overlap(probe):
                self.debug.box(box.aabb, (0.2, 1.0, 0.4))
            self.debug.box(self.player.aabb, (1.0, 0.4, 0.2))
    #============================================================#
    def draw(self, surface:pg.Surface):
        w, h = surface.get_size()
        self.text(surface, self.texts["title"], (6, 4), (255, 230, 150), "title")
        self.text(surface, f"{self.texts['coins']}: {self.score}/{self.total}", (w - 6, 6), (255, 215, 90), anchor="topright")
        self.text(surface, self.texts["help"], (6, h - 14), (180, 190, 210), anchor="bottomleft")
        pg.draw.rect(surface, (235, 235, 240), (w // 2 - 1, h // 2 - 1, 2, 2))          # crosshair
        if self.won:
            self.text(surface, self.texts["win"], (w // 2, h // 2 - 30), (255, 240, 160), "title", anchor="center")
#============================================================#
