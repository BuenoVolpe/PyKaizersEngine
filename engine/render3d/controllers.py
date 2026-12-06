import math
import numpy as np
#============================================================#
from engine.render3d import math3d as m3
from engine.render3d.math3d import vec3
from engine.physics3d import AABB, CollisionWorld
#============================================================#
PITCH_LIMIT = math.radians(89.0)
#============================================================#
class _MouseLook:
    #============================================================#
    # Shared mouse-look logic. Captures the cursor while the console is closed and the controller is enabled.
    #============================================================#
    def __init__(self, game, sensitivity:float=0.0022, invert_y:bool=False, capture:bool=True):
        self.game = game
        self.sensitivity = sensitivity
        self.invert_y = invert_y
        self.capture = capture
        self.enabled = True
    #----------------------------------------------------------------#
    @property
    def console_open(self) -> bool:
        console = getattr(self.game, "console", None)
        return bool(console is not None and console.visible)
    #----------------------------------------------------------------#
    @property
    def active(self) -> bool:
        return self.enabled and not self.console_open
    #----------------------------------------------------------------#
    def sync_capture(self):
        self.game.input.set_mouse_capture(self.capture and self.active)
    #----------------------------------------------------------------#
    def delta(self) -> tuple:
        if not self.active or not self.game.input.mouse_captured:
            return 0.0, 0.0
        dx, dy = self.game.input.mouse_delta
        return dx * self.sensitivity, dy * self.sensitivity * (-1.0 if self.invert_y else 1.0)
    #----------------------------------------------------------------#
    def release(self):
        self.game.input.set_mouse_capture(False)
#============================================================#
class FlyController:
    #============================================================#
    # Free camera: WASD (movement.*), jump = up, crouch = down, sprint = fast. Mouse look.
    #============================================================#
    def __init__(self, game, camera, speed:float=6.0, fast_multiplier:float=3.0, sensitivity:float=0.0022, capture:bool=True):
        self.game, self.camera = game, camera
        self.speed, self.fast_multiplier = speed, fast_multiplier
        self.look = _MouseLook(game, sensitivity, capture=capture)
    #----------------------------------------------------------------#
    def update(self, dt:float):
        #------------------------------------------------------------#
        self.look.sync_capture()
        rotation = self.camera.transform.rotation
        dx, dy = self.look.delta()
        rotation[1] -= dx
        rotation[0] = m3.clamp(rotation[0] - dy, -PITCH_LIMIT, PITCH_LIMIT)
        #------------------------------------------------------------#
        if not self.look.active:
            return
        inp = self.game.input
        move = vec3(
            float(inp.is_down("movement.right")) - float(inp.is_down("movement.left")),
            float(inp.is_down("actions.jump")) - float(inp.is_down("actions.crouch")),
            float(inp.is_down("movement.backward")) - float(inp.is_down("movement.forward")),
        )
        speed = self.speed * (self.fast_multiplier if inp.is_down("actions.sprint") else 1.0)
        local = vec3(move[0], 0.0, move[2])
        self.camera.transform.move_local(local * speed * dt)
        self.camera.transform.position[1] += move[1] * speed * dt
#============================================================#
class OrbitController:
    #============================================================#
    # Orbit around `target`. Hold the `button` action (default right mouse) and drag; wheel zooms.
    #============================================================#
    def __init__(self, game, camera, target=(0, 0, 0), distance:float=6.0, yaw:float=0.6, pitch:float=0.4,
                 min_distance:float=1.5, max_distance:float=60.0, sensitivity:float=0.006,
                 button:str="mouse.secondary", auto_rotate:float=0.0):
        self.game, self.camera = game, camera
        self.target = vec3(target)
        self.distance, self.yaw, self.pitch = distance, yaw, pitch
        self.min_distance, self.max_distance = min_distance, max_distance
        self.sensitivity, self.button, self.auto_rotate = sensitivity, button, auto_rotate
        self.apply()
    #----------------------------------------------------------------#
    def update(self, dt:float):
        #------------------------------------------------------------#
        console = getattr(self.game, "console", None)
        if not (console is not None and console.visible):
            inp = self.game.input
            if inp.is_down(self.button):
                dx, dy = inp.mouse_delta
                self.yaw -= dx * self.sensitivity
                self.pitch = m3.clamp(self.pitch + dy * self.sensitivity, -PITCH_LIMIT, PITCH_LIMIT)
            wheel = inp.mouse_wheel
            if wheel:
                self.distance = m3.clamp(self.distance * (0.9 ** wheel), self.min_distance, self.max_distance)
        self.yaw += self.auto_rotate * dt
        self.apply()
    #----------------------------------------------------------------#
    def apply(self):
        offset = vec3(math.cos(self.pitch) * math.sin(self.yaw), math.sin(self.pitch), math.cos(self.pitch) * math.cos(self.yaw))
        self.camera.transform.position = self.target + offset * self.distance
        self.camera.look_at(self.target)
#============================================================#
class FPSController:
    #============================================================#
    # First-person character: AABB vs CollisionWorld, gravity, jump (coyote time + input buffer), sprint.
    # `position` is the FEET position. Tune it with the `rules` dict (all optional):
    #   height, radius, eye_height, walk_speed, sprint_speed, acceleration, air_control, gravity,
    #   jump_speed, max_fall, coyote_time, jump_buffer, bob, step_height, kill_y
    #============================================================#
    DEFAULTS = {
        "height": 1.8, "radius": 0.3, "eye_height": 1.62,
        "walk_speed": 4.2, "sprint_speed": 7.0, "acceleration": 45.0, "air_control": 0.35,
        "gravity": 24.0, "jump_speed": 8.0, "max_fall": 40.0,
        "coyote_time": 0.1, "jump_buffer": 0.1, "bob": 0.035,
        "step_height": 0.45,          # automatically walks up steps / curbs up to this height (0 = off)
        "kill_y": -40.0,              # falling below this respawns the player at the spawn point
    }
    #----------------------------------------------------------------#
    def __init__(self, game, camera, world:CollisionWorld, position=(0, 0, 0), rules:dict|None=None,
                 sensitivity:float=0.0022, capture:bool=True, yaw:float=0.0):
        #------------------------------------------------------------#
        self.game, self.camera, self.world = game, camera, world
        self.rules = {**self.DEFAULTS, **(rules or {})}
        self.look = _MouseLook(game, sensitivity, capture=capture)
        #------------------------------------------------------------#
        self.position = vec3(position)
        self.spawn_position = self.position.copy()
        self.spawn_yaw = yaw
        self.velocity = np.zeros(3)
        self.yaw, self.pitch = yaw, 0.0
        self.on_ground:bool = False
        self._coyote:float = 0.0
        self._buffer:float = 0.0
        self._walked:float = 0.0
        self.apply_camera()
    #============================================================#
    @property
    def aabb(self) -> AABB:
        r, h = self.rules["radius"], self.rules["height"]
        return AABB.from_center_size(self.position + (0.0, h / 2.0, 0.0), (r * 2, h, r * 2))
    #----------------------------------------------------------------#
    @property
    def eye(self) -> np.ndarray:
        return self.position + (0.0, self.rules["eye_height"], 0.0)
    #----------------------------------------------------------------#
    def teleport(self, position, yaw:float|None=None):
        self.position = vec3(position)
        self.velocity[:] = 0.0
        if yaw is not None:
            self.yaw = yaw
        self.apply_camera()
    #============================================================#
    def update(self, dt:float):
        #------------------------------------------------------------#
        rules = self.rules
        self.look.sync_capture()
        dx, dy = self.look.delta()
        self.yaw -= dx
        self.pitch = m3.clamp(self.pitch - dy, -PITCH_LIMIT, PITCH_LIMIT)
        #------------------------------------------------------------#
        wish = np.zeros(3)
        want_jump = False
        speed = rules["walk_speed"]
        if self.look.active:
            inp = self.game.input
            forward = vec3(-math.sin(self.yaw), 0.0, -math.cos(self.yaw))
            right = vec3(math.cos(self.yaw), 0.0, -math.sin(self.yaw))
            wish = (forward * (float(inp.is_down("movement.forward")) - float(inp.is_down("movement.backward")))
                    + right * (float(inp.is_down("movement.right")) - float(inp.is_down("movement.left"))))
            wish = m3.normalize(wish)
            if inp.is_down("actions.sprint"):
                speed = rules["sprint_speed"]
            want_jump = inp.is_pressed("actions.jump")
        #------------------------------------------------------------#
        # horizontal: accelerate toward the wished velocity (less control in the air)
        control = 1.0 if self.on_ground else rules["air_control"]
        target = wish * speed
        change = target[[0, 2]] - self.velocity[[0, 2]]
        step = rules["acceleration"] * control * dt
        length = float(np.linalg.norm(change))
        if length > step:
            change *= step / length
        self.velocity[0] += change[0]
        self.velocity[2] += change[1]
        #------------------------------------------------------------#
        # vertical: gravity, coyote time, jump buffer
        self.velocity[1] = max(self.velocity[1] - rules["gravity"] * dt, -rules["max_fall"])
        self._coyote = rules["coyote_time"] if self.on_ground else self._coyote - dt
        self._buffer = rules["jump_buffer"] if want_jump else self._buffer - dt
        if self._buffer > 0.0 and self._coyote > 0.0:
            self.velocity[1] = rules["jump_speed"]
            self._buffer = self._coyote = 0.0
        #------------------------------------------------------------#
        was_grounded = self.on_ground
        #------------------------------------------------------------#
        # horizontal movement (with automatic step-up), then vertical movement
        horizontal = np.array([self.velocity[0] * dt, 0.0, self.velocity[2] * dt])
        center, blocked_x, blocked_z = self._move_horizontal(horizontal, was_grounded)
        if blocked_x: self.velocity[0] = 0.0
        if blocked_z: self.velocity[2] = 0.0
        #------------------------------------------------------------#
        box = AABB.from_center_size(center, self.aabb.size)
        vertical = self.world.move_and_slide(box, (0.0, self.velocity[1] * dt, 0.0))
        center = vertical.position
        if vertical.hit_y:
            self.velocity[1] = 0.0
        self.on_ground = vertical.on_ground
        #------------------------------------------------------------#
        # stick to the ground when walking down steps/ramps instead of bouncing off them
        step = rules["step_height"]
        if was_grounded and not self.on_ground and self.velocity[1] <= 0.0 and step > 0.0:
            snap = self.world.move_and_slide(AABB.from_center_size(center, box.size), (0.0, -step, 0.0))
            if snap.on_ground:
                center, self.on_ground, self.velocity[1] = snap.position, True, 0.0
        self.position = center - (0.0, rules["height"] / 2.0, 0.0)
        #------------------------------------------------------------#
        if self.position[1] < rules["kill_y"]:                      # fell out of the world
            self.teleport(self.spawn_position, self.spawn_yaw)
        #------------------------------------------------------------#
        if self.on_ground:
            self._walked += float(np.linalg.norm(self.velocity[[0, 2]])) * dt
        self.apply_camera()
    #----------------------------------------------------------------#
    def _move_horizontal(self, delta, grounded:bool) -> tuple:
        #------------------------------------------------------------#
        # Returns (new center, blocked_x, blocked_z). When a wall stops us while on the ground, try the same
        # movement raised by `step_height`; if that gets further, walk up and drop back onto the step.
        box = self.aabb
        result = self.world.move_and_slide(box, delta)
        blocked = result.hit_x or result.hit_z
        step = self.rules["step_height"]
        if not blocked or not grounded or step <= 0.0 or not np.any(delta):
            return result.position, result.hit_x, result.hit_z
        #------------------------------------------------------------#
        raised = box.translated((0.0, step, 0.0))
        if self.world.overlap(raised, solid_only=True):               # no headroom to step up
            return result.position, result.hit_x, result.hit_z
        up = self.world.move_and_slide(raised, delta)
        gained = float(np.linalg.norm((up.position - raised.center)[[0, 2]]))
        normal = float(np.linalg.norm((result.position - box.center)[[0, 2]]))
        if gained <= normal + 1e-4:                                    # stepping up does not help (a real wall)
            return result.position, result.hit_x, result.hit_z
        drop = self.world.move_and_slide(AABB.from_center_size(up.position, box.size), (0.0, -step, 0.0))
        if not drop.on_ground:                                         # nothing to land on
            return result.position, result.hit_x, result.hit_z
        return drop.position, False, False
    #----------------------------------------------------------------#
    def apply_camera(self):
        bob = math.sin(self._walked * 2.6) * self.rules["bob"] if self.on_ground else 0.0
        self.camera.transform.position = self.eye + (0.0, bob, 0.0)
        self.camera.transform.rotation = (self.pitch, self.yaw, 0.0)
#============================================================#
