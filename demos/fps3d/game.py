import math
import numpy as np
from demos.framework3d import Demo3D, pg, configs
#============================================================#
from engine.physics3d import AABB, CollisionWorld, ray_aabb
from engine.render3d import mesh as meshlib, math3d as m3
from engine.render3d.blocks import BlockBuilder
from engine.render3d.controllers import FPSController
from engine.render3d.scene import PointLight
#============================================================#
SPAWN = (0.0, 0.0, 16.0)
TARGETS = [                                   # centers; spread over every height of the map
    (-17.0, 4.2, -14.0), (0.0, 4.2, -16.0), (17.0, 4.2, -12.0),      # mezzanine (y = 3)
    (15.0, 8.2, -17.0), (9.0, 8.8, -15.0),                            # tower (y = 7)
    (10.0, -1.4, 12.0),                                               # sunken pit (y = -2.5)
    (-7.2, 2.6, 2.8), (2.2, 2.6, -1.0), (-14.0, 2.0, 12.0),           # around the cover
    (0.0, 6.0, 8.0),                                                  # floating over the arena
]
#============================================================#
class FPS3D(Demo3D):
    #============================================================#
    # A small first-person shooter arena focused on VERTICALITY:
    #   * stairs up to a mezzanine (y=3) and from there to a tower (y=7);
    #   * a jump-crate route (1 m, 2 m, 3 m) to the mezzanine;
    #   * a sunken pit (y=-2.5) with a staircase going down;
    #   * hitscan shooting (CollisionWorld.raycast + ray_aabb) against floating targets.
    # The whole level is built with BlockBuilder: boxes + stairs give both the collision and the (batched) meshes.
    #============================================================#
    def start(self):
        #------------------------------------------------------------#
        scene = self.scene
        scene.clear_color = (0.05, 0.07, 0.12)
        scene.ambient = (0.22, 0.24, 0.32)
        scene.sun.direction, scene.sun.color, scene.sun.intensity = (-0.35, -1.0, -0.5), (0.7, 0.8, 1.0), 0.45
        #------------------------------------------------------------#
        self.world = CollisionWorld(cell_size=4.0)
        self.build_level()
        self.build_gun()
        self.player = FPSController(self.game, self.camera, self.world, SPAWN, self.rules, yaw=0.0)
        self.targets, self.tracers, self.flashes = [], [], []
        self.ps1 = self.palette = self.show_boxes = False
        self.reset_run()
    #============================================================#
    def build_level(self):
        #------------------------------------------------------------#
        m = {name: self.material(name) for name in ("floor", "wall", "stairs", "platform", "crate", "parapet", "pillar", "lamp")}
        b = BlockBuilder(self.world, chunk_size=10.0, tile=2.0)
        #------------------------------------------------------------#
        # ground with a sunken pit (x 6..14, z 6..14, floor at y = -2.5); the slabs are thick so they also form the pit walls
        b.box((-20, -3.5, -20), (6, 0, 20), m["floor"])
        b.box((14, -3.5, -20), (20, 0, 20), m["floor"])
        b.box((6, -3.5, -20), (14, 0, 6), m["floor"])
        b.box((6, -3.5, 14), (14, 0, 20), m["floor"])
        b.box((6, -3.5, 6), (14, -2.5, 14), m["floor"])
        #------------------------------------------------------------#
        # arena walls
        b.box((-21, -3.5, -21), (21, 11, -20), m["wall"])
        b.box((-21, -3.5, 20), (21, 11, 21), m["wall"])
        b.box((-21, -3.5, -20), (-20, 11, 20), m["wall"])
        b.box((20, -3.5, -20), (21, 11, 20), m["wall"])
        #------------------------------------------------------------#
        # mezzanine (top y = 3) on pillars, with a parapet that has gaps for the stairs and the crate route
        b.box((-19, 2.5, -19), (19, 3.0, -9), m["platform"])
        for x in (-18.0, -6.0, 6.0, 18.0):
            b.box_center((x, 1.25, -9.5), (1, 2.5, 1), m["pillar"])
        for x0, x1 in ((-19, -18), (-16, 14.5), (17.5, 19)):
            b.box((x0, 3.0, -9.3), (x1, 3.9, -9.0), m["parapet"])
        # west stairs: floor -> mezzanine (12 steps of 0.25 m)
        b.stairs((-17, 0, -3), "-z", 12, 0.25, 0.5, 2.0, m["stairs"])
        # jump route on the east side: crates 1 m, 2 m, 3 m tall (each needs a jump)
        b.box((15, 0, -5), (17, 1.0, -3), m["crate"])
        b.box((15, 0, -7), (17, 2.0, -5), m["crate"])
        b.box((15, 0, -9), (17, 3.0, -7), m["crate"])
        #------------------------------------------------------------#
        # tower (top y = 7), reached by a long stair that starts on the mezzanine
        b.box((11, 6.5, -19), (19, 7.0, -11), m["platform"])
        for x, z in ((11.5, -11.5), (18.5, -11.5), (11.5, -18.5), (18.5, -18.5)):
            b.box_center((x, 3.25, z), (1, 6.5, 1), m["pillar"])
        b.stairs((3, 3.0, -15), "+x", 16, 0.25, 0.5, 2.0, m["stairs"])
        b.box((11, 7.0, -11.3), (19, 7.9, -11.0), m["parapet"])
        b.box((11, 7.0, -19), (11.3, 7.9, -16), m["parapet"])
        b.box((11, 7.0, -14), (11.3, 7.9, -11.3), m["parapet"])
        #------------------------------------------------------------#
        # the pit: stairs DOWN along its west wall (descending=True, fill_to = pit floor)
        b.stairs((6, 0, 9), "+x", 9, 0.25, 0.5, 2.0, m["stairs"], descending=True, fill_to=-2.5)
        b.box((10, -2.5, 11), (12, -1.5, 13), m["crate"])
        #------------------------------------------------------------#
        # cover in the arena
        for lo, hi in (((-8, 0, 2), (-6.5, 1.5, 3.5)), ((-3, 0, 8), (-1.5, 1.2, 9.5)), ((0, 0, -2), (1.5, 1.5, -0.5)),
                       ((3, 0, 3), (5, 1.0, 5)), ((-13, 0, 6), (-11, 2.0, 8)), ((12, 0, 0), (14, 1.2, 2))):
            b.box(lo, hi, m["crate"])
        for x, z in ((-10, 12), (9, -3), (-4, -6)):
            b.box_center((x, 2.0, z), (1, 4, 1), m["pillar"])
        #------------------------------------------------------------#
        b.build(self.scene, "level")
        self.block_count = b.box_count
        #------------------------------------------------------------#
        # lights (more than 4 is fine: each mesh chunk uses the 4 nearest)
        for position, color, intensity, radius in (
                ((0, 4.5, 0), (1.0, 0.9, 0.75), 1.2, 17), ((-12, 2.0, -14), (1.0, 0.7, 0.45), 1.3, 11),
                ((12, 2.0, -14), (1.0, 0.7, 0.45), 1.3, 11), ((15, 9.0, -15), (0.6, 0.8, 1.0), 1.4, 13),
                ((10, -1.0, 10), (1.0, 0.6, 0.35), 1.4, 9), ((-10, 3.5, 10), (0.9, 0.9, 1.0), 1.1, 13)):
            self.scene.add_light(PointLight(position=position, color=color, intensity=intensity, range=radius))
            self.spawn("lamp", "lamp", m["lamp"], position=position)
    #----------------------------------------------------------------#
    def build_gun(self):
        #------------------------------------------------------------#
        body = meshlib.MeshData.merge([
            (meshlib.cube((0.07, 0.09, 0.34)), m3.translation((0, 0, 0))),
            (meshlib.cube((0.035, 0.035, 0.26)), m3.translation((0, 0.02, -0.28))),
            (meshlib.cube((0.06, 0.14, 0.07)), m3.translation((0, -0.1, 0.08))),
        ], "gun")
        self.gun = self.spawn("gun", body, "gun", position=(0.19, -0.18, -0.48), scale=(0.72, 0.72, 0.72))
        self.gun.transform.parent = self.camera.transform          # a viewmodel: follows the camera
        self.gun_rest = np.array([0.19, -0.18, -0.48])
        self.recoil = 0.0
    #============================================================#
    def reset_run(self):
        #------------------------------------------------------------#
        for target in self.targets:
            self.scene.remove(target["node"])
        self.targets = []
        for i, position in enumerate(TARGETS):
            node = self.spawn(f"target.{i}", "target", "target", position=position)
            self.targets.append({"node": node, "base": np.array(position, float), "phase": i * 0.9})
        self.player.teleport(SPAWN, 0.0)
        self.player.pitch = 0.0
        self.total, self.destroyed = len(self.targets), 0
        self.clock, self.won, self.fire_cooldown, self.hit_marker = 0.0, False, 0.0, 0.0
    #============================================================#
    def aim(self) -> tuple:
        return self.camera.position, self.camera.transform.forward
    #----------------------------------------------------------------#
    def fire(self):
        #------------------------------------------------------------#
        origin, direction = self.aim()
        wall = self.world.raycast(origin, direction, self.rules["range"])           # what do we hit in the level?
        limit = wall.distance if wall else self.rules["range"]
        best = None
        for target in self.targets:                                                 # targets are in front of the wall?
            box = AABB.from_center_size(target["node"].transform.position, (0.9, 0.9, 0.9))
            hit = ray_aabb(origin, direction, box, limit)
            if hit and (best is None or hit[0] < best[0]):
                best = (hit[0], target)
        end = origin + direction * (best[0] if best else limit)
        #------------------------------------------------------------#
        self.tracers.append([self.gun.transform.world_position + direction * 0.4, end, 0.06])
        self.flashes.append([self.scene.add_light(PointLight(position=tuple(origin + direction * 1.2), color=(1.0, 0.85, 0.5), intensity=2.2, range=7.0)), 0.05])
        self.recoil, self.player.pitch = 1.0, self.player.pitch + 0.012
        self.sfx("shot")
        if best is not None:
            self.scene.remove(best[1]["node"])
            self.targets.remove(best[1])
            self.destroyed += 1
            self.hit_marker = 0.18
            self.sfx("hit")
            if not self.targets:
                self.won = True
                self.sfx("win")
        return best is not None
    #============================================================#
    def step(self, dt:float):
        #------------------------------------------------------------#
        self.player.update(dt)
        if not self.won:
            self.clock += dt
        #------------------------------------------------------------#
        for target in self.targets:                                                  # bob and spin
            node = target["node"]
            node.position = target["base"] + (0.0, math.sin(self.time * 2.0 + target["phase"]) * 0.25, 0.0)
            node.rotation[1] += dt * 1.6
        #------------------------------------------------------------#
        self.fire_cooldown -= dt
        if not self.console_open and self.game.input.is_down("mouse.primary") and self.fire_cooldown <= 0.0:
            self.fire_cooldown = self.rules["fire_delay"]
            self.fire()
        #------------------------------------------------------------#
        self.recoil = max(0.0, self.recoil - dt * 9.0)
        self.gun.position = self.gun_rest + (0.0, 0.0, 0.07 * self.recoil)
        self.hit_marker = max(0.0, self.hit_marker - dt)
        for tracer in self.tracers[:]:
            tracer[2] -= dt
            self.debug.line(tracer[0], tracer[1], (1.0, 0.92, 0.55))
            if tracer[2] <= 0.0: self.tracers.remove(tracer)
        for flash in self.flashes[:]:
            flash[1] -= dt
            if flash[1] <= 0.0:
                self.scene.point_lights.remove(flash[0]); self.flashes.remove(flash)
        #------------------------------------------------------------#
        cfg = configs.render3d
        if self.hotkey("fps3d.ps1"):
            self.ps1 = not self.ps1
            cfg.ps1.vertex_snap = cfg.ps1.affine_textures = self.ps1
        if self.hotkey("fps3d.palette"):
            self.palette = not self.palette
            self.renderer.set_palette("gray" if self.palette else None)
            cfg.post.dither = 0.12 if self.palette else 0.0
        if self.hotkey("fps3d.wire"):
            self.renderer.wireframe = not self.renderer.wireframe
        if self.hotkey("fps3d.fog"):
            cfg.fog.enabled = not cfg.fog.enabled
        if self.hotkey("fps3d.boxes"):
            self.show_boxes = not self.show_boxes
        if self.hotkey("fps3d.restart"):
            self.reset_run()
        if self.show_boxes:
            for box in self.world.overlap(self.player.aabb.expanded(5.0)):
                self.debug.box(box.aabb, (0.2, 1.0, 0.4))
            self.debug.box(self.player.aabb, (1.0, 0.4, 0.2))
    #============================================================#
    def draw(self, surface:pg.Surface):
        #------------------------------------------------------------#
        w, h = surface.get_size()
        self.text(surface, self.texts["title"], (6, 4), (255, 230, 150), "title")
        self.text(surface, f"{self.texts['targets']}: {self.destroyed}/{self.total}", (w - 6, 6), (255, 170, 90), anchor="topright")
        self.text(surface, f"{self.texts['altitude']}: {self.player.position[1]:+.1f} m", (w - 6, 22), (170, 210, 255), anchor="topright")
        self.text(surface, f"{self.clock:5.1f}s", (w - 6, 38), (200, 200, 210), anchor="topright")
        self.text(surface, self.texts["help"], (6, h - 22), (180, 190, 210), anchor="bottomleft")
        self.text(surface, self.texts["keys"], (6, h - 8), (140, 155, 180), anchor="bottomleft")
        cx, cy = w // 2, h // 2
        color = (255, 90, 70) if self.hit_marker > 0 else (235, 235, 240)
        for dx, dy in ((-5, 0), (3, 0), (0, -5), (0, 3)):
            pg.draw.rect(surface, color, (cx + dx, cy + dy, 3 if dy == 0 else 1, 3 if dx == 0 else 1))
        if self.won:
            self.text(surface, self.texts["win"], (cx, cy - 34), (255, 240, 160), "title", anchor="center")
            self.text(surface, f"{self.clock:.1f}s  -  R", (cx, cy - 18), (220, 220, 230), anchor="center")
#============================================================#
