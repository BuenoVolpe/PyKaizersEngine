import math
import random
import pygame as pg
#============================================================#
import sys
from pathlib import Path
#------------------------------------------------------------#
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
#============================================================#
from engine.utils.json import json_reader
from demos.framework import Demo
#============================================================#
class Platformer(Demo):
    #============================================================#
    def start(self):
        #------------------------------------------------------------#
        self.tile:int = self.rules["tile"]
        self.level = json_reader(self.folder / "levels.json", {})["levels"][0]
        self.hero_anim = self.assets.animator("hero", "idle_front")
        #------------------------------------------------------------#
        self.palette = self.color_map.colors("gray")
        self.assets.play_music("theme")
        self.lives:int = self.rules["lives"]
        self.score:int = 0
        self.coins:int = 0
        self.load_level()
    #============================================================#

        self.game.console.register("demo.restart", lambda ctx: self.load_level() or "Level restarted",
                                   "Restart the current level", category="game")
        self.game.console.register("demo.score", lambda ctx, value: setattr(self, "score", value) or f"Score set to {value}",
                                   "Set the score", {"value": int}, category="game")
        self.game.console.register("demo.lives", lambda ctx, value: setattr(self, "lives", value) or f"Lives set to {value}",
                                   "Set the remaining lives", {"value": int}, category="game")
    def load_level(self):
        #------------------------------------------------------------#
        rows = self.level["tiles"]
        self.rows, self.cols = len(rows), len(rows[0])
        self.solid:dict = {}
        self.coin_list:list = []
        self.heart_list:list = []
        self.spikes:list = []
        self.enemies:list = []
        self.goal = None
        T = self.tile
        #------------------------------------------------------------#
        for r, line in enumerate(rows):
            for c, char in enumerate(line):
                kind = {"#": "ground", "=": "platform"}.get(char)
                if kind:
                    self.solid[(c, r)] = kind
                elif char == "o":
                    self.coin_list.append(pg.Vector2(c * T + 8, r * T + 8))
                elif char == "h":
                    self.heart_list.append(pg.Vector2(c * T + 8, r * T + 8))
                elif char == "^":
                    self.spikes.append(pg.Rect(c * T + 2, r * T + 8, T - 4, 8))
                elif char == "e":
                    self.enemies.append({"pos": pg.Vector2(c * T + 1, r * T + 2), "vel": pg.Vector2(-self.rules["enemy_speed"], 0), "alive": True})
                elif char == "P":
                    self.start_pos = pg.Vector2(c * T + 3, r * T + 2)
                elif char == "K":
                    self.goal = pg.Rect(c * T - 2, (r + 1) * T - 31, 19, 31)
        #------------------------------------------------------------#
        box = self.rules["player_box"]
        self.box:tuple = (box[0], box[1])
        self.pos = self.start_pos.copy()
        self.vel = pg.Vector2()
        self.on_ground:bool = False
        self.facing:int = 1
        self.coyote:float = 0
        self.buffer:float = 0
        self.invulnerable:float = 0
        self.state:str = "playing"
        #------------------------------------------------------------#
        # rng = random.Random(7)
        # self.decor = [(rng.randrange(0, self.cols * T), rng.choice(["bush", "shrub"])) for _ in range(self.cols // 5)]
        self.decor = []
    #============================================================#
    # Physics.
    #============================================================#
    def overlapping(self, pos, size):
        #------------------------------------------------------------#
        T = self.tile
        for c in range(int(pos.x // T), int((pos.x + size[0] - 0.01) // T) + 1):
            for r in range(int(pos.y // T), int((pos.y + size[1] - 0.01) // T) + 1):
                if (c, r) in self.solid:
                    yield c, r
    #----------------------------------------------------------------#
    def collides(self, pos, size, c, r) -> bool:
        T = self.tile
        return pos.x < (c + 1) * T and pos.x + size[0] > c * T and pos.y < (r + 1) * T and pos.y + size[1] > r * T
    #----------------------------------------------------------------#
    def move(self, pos, vel, size, dt):
        #------------------------------------------------------------#
        T = self.tile
        hit_x = False
        on_ground = False
        #------------------------------------------------------------#
        pos.x += vel.x * dt
        for c, r in list(self.overlapping(pos, size)):
            if not self.collides(pos, size, c, r):
                continue
            pos.x = c * T - size[0] if vel.x > 0 else (c + 1) * T
            hit_x = True
        if hit_x:
            vel.x = 0
        #------------------------------------------------------------#
        pos.y += vel.y * dt
        for c, r in list(self.overlapping(pos, size)):
            if not self.collides(pos, size, c, r):
                continue
            if vel.y > 0:
                pos.y = r * T - size[1]
                on_ground = True
            else:
                pos.y = (r + 1) * T
            vel.y = 0
        #------------------------------------------------------------#
        pos.x = max(0, min(pos.x, self.cols * T - size[0]))
        return hit_x, on_ground
    #============================================================#
    def step(self, dt:float):
        #------------------------------------------------------------#
        if self.pressed("platformer.restart") and self.state != "playing":
            self.lives, self.score, self.coins = self.rules["lives"], 0, 0
            self.load_level()
            return
        if self.state != "playing":
            return
        #------------------------------------------------------------#
        self.step_player(dt)
        self.step_enemies(dt)
        self.step_pickups()
        self.invulnerable = max(0, self.invulnerable - dt)
    #----------------------------------------------------------------#
    def step_player(self, dt:float):
        #------------------------------------------------------------#
        r = self.rules
        self.direction = int(self.down("platformer.right")) - int(self.down("platformer.left"))
        #------------------------------------------------------------#
        if self.direction:
            self.vel.x += self.direction * r["acceleration"] * dt
            self.vel.x = max(-r["run_speed"], min(r["run_speed"], self.vel.x))
            self.facing = self.direction
        else:
            slow = r["friction"] * dt
            self.vel.x = 0 if abs(self.vel.x) <= slow else self.vel.x - math.copysign(slow, self.vel.x)
        #------------------------------------------------------------#
        self.coyote = r["coyote_time"] if self.on_ground else self.coyote - dt
        self.buffer = r["jump_buffer"] if self.pressed("platformer.jump") else self.buffer - dt
        #------------------------------------------------------------#
        self.jumping = False
        if self.buffer > 0 and self.coyote > 0:
            self.vel.y = -r["jump_speed"]
            self.buffer = self.coyote = 0
            self.sfx("jump")
            self.jumping = True
        #------------------------------------------------------------#
        if self.vel.y < 0 and not self.down("platformer.jump"):
            self.vel.y += r["gravity"] * 1.6 * dt     # Jump released: reduce upward velocity.
        self.vel.y = min(self.vel.y + r["gravity"] * dt, r["max_fall"])
        #------------------------------------------------------------#
        _, self.on_ground = self.move(self.pos, self.vel, self.box, dt)
        #------------------------------------------------------------#
        if self.pos.y > self.rows * self.tile + 24:
            self.hurt(respawn=True)
        #------------------------------------------------------------#
        moving = abs(self.vel.x) > 8
        if not self.on_ground:
            pass
        elif moving:
            # print(self.direction)
            self.hero_anim.play("walk_right") # type: ignore
            # if self.direction == 1:
            #     self.hero_anim.play("walk_right") # type: ignore
            # elif self.direction == -1:
            #     self.hero_anim.play("walk_left") # type: ignore
        else:
            self.hero_anim.play("idle_front") # type: ignore
        #----------------------------------------------------------------#
        if self.jumping: self.hero_anim.play("jump") # type: ignore
        #----------------------------------------------------------------#
        self.hero_anim.update(dt) # type: ignore
    #----------------------------------------------------------------#
    def step_enemies(self, dt:float):
        #------------------------------------------------------------#
        size = (14, 14)
        player = pg.Rect(int(self.pos.x), int(self.pos.y), *self.box)
        T = self.tile
        #------------------------------------------------------------#
        for enemy in self.enemies:
            if not enemy["alive"]:
                continue
            #------------------------------------------------------------#
            speed = self.rules["enemy_speed"]
            enemy["vel"].y = min(enemy["vel"].y + self.rules["gravity"] * dt, self.rules["max_fall"])
            hit_x, grounded = self.move(enemy["pos"], enemy["vel"], size, dt)
            #------------------------------------------------------------#
            direction = 1 if enemy["vel"].x >= 0 else -1
            ahead = enemy["pos"].x + (size[0] + 1 if direction > 0 else -1)
            edge = grounded and (int(ahead // T), int((enemy["pos"].y + size[1] + 1) // T)) not in self.solid
            if hit_x or edge:
                direction = -direction
            enemy["vel"].x = direction * speed
            #------------------------------------------------------------#
            rect = pg.Rect(int(enemy["pos"].x), int(enemy["pos"].y), *size)
            if not rect.colliderect(player):
                continue
            #------------------------------------------------------------#
            if self.vel.y > 0 and player.bottom - rect.top < 10:
                enemy["alive"] = False
                self.vel.y = -self.rules["stomp_bounce"]
                self.score += self.rules["enemy_score"]
                self.sfx("stomp")
            elif self.invulnerable <= 0:
                self.hurt()
    #----------------------------------------------------------------#
    def step_pickups(self):
        #------------------------------------------------------------#
        player = pg.Rect(int(self.pos.x), int(self.pos.y), *self.box)
        #------------------------------------------------------------#
        for coin in self.coin_list[:]:
            if player.collidepoint(coin) or player.inflate(6, 6).collidepoint(coin):
                self.coin_list.remove(coin)
                self.coins += 1
                self.score += self.rules["coin_score"]
                self.sfx("coin")
        #------------------------------------------------------------#
        for heart in self.heart_list[:]:
            if player.inflate(6, 6).collidepoint(heart):
                self.heart_list.remove(heart)
                self.lives = min(self.lives + 1, self.rules["max_lives"])
                self.sfx("heart")
        #------------------------------------------------------------#
        if self.invulnerable <= 0 and any(player.colliderect(spike) for spike in self.spikes):
            self.hurt()
        #------------------------------------------------------------#
        if self.goal and player.colliderect(self.goal):
            self.state = "won"
            self.sfx("win")
    #----------------------------------------------------------------#
    def hurt(self, respawn:bool=False):
        #------------------------------------------------------------#
        self.lives -= 1
        self.sfx("hurt")
        #------------------------------------------------------------#
        if self.lives <= 0:
            self.state = "lost"
            return
        #------------------------------------------------------------#
        self.invulnerable = self.rules["invulnerable_time"]
        if respawn:
            self.pos = self.start_pos.copy()
            self.vel.update(0, 0)
        else:
            self.vel.update(-self.facing * 90, -150)
    #============================================================#
    def on_event(self, event):
        pass
    #============================================================#
    # Rendering.
    #============================================================#
    def draw(self, surface:pg.Surface):
        #------------------------------------------------------------#
        T = self.tile
        width = self.size[0]
        cam = max(0, min(self.pos.x + self.box[0] / 2 - width / 2, self.cols * T - width))
        cam = int(cam)
        #------------------------------------------------------------#
        for x, kind in self.decor:
            image = self.assets.texture(kind)
            px = int(x - cam * 0.5)
            surface.blit(image, (px, 9 * T - image.get_height() + 4))
        #------------------------------------------------------------#
        for (c, r), kind in self.solid.items():
            if c * T + T < cam or c * T > cam + width:
                continue
            if kind == "platform":
                name = "tile_platform"
            else:
                name = "tile_ground" if (c, r - 1) in self.solid else "tile_top"
            surface.blit(self.assets.texture(name), (c * T - cam, r * T))
        #------------------------------------------------------------#
        for spike in self.spikes:
            x, y, w, h = spike.x - cam, spike.y, spike.w, spike.h
            color = self.palette[1]
            for i in range(2):
                pg.draw.polygon(surface, color, [(x + i * 6, y + h), (x + i * 6 + 3, y), (x + i * 6 + 6, y + h)])
        #------------------------------------------------------------#
        bob = int(math.sin(self.time * 5) * 2)
        for coin in self.coin_list:
            self.blit_center(surface, self.assets.texture("coin"), (coin.x - cam, coin.y + bob))
        for heart in self.heart_list:
            self.blit_center(surface, self.assets.texture("heart"), (heart.x - cam, heart.y + bob))
        #------------------------------------------------------------#
        if self.goal:
            surface.blit(self.assets.texture("king"), (self.goal.x - cam, self.goal.y))
        #------------------------------------------------------------#
        for enemy in self.enemies:
            if enemy["alive"]:
                image = self.assets.texture("enemy", flip_x=enemy["vel"].x > 0)
                surface.blit(image, (int(enemy["pos"].x) - 2 - cam, int(enemy["pos"].y) - 2))
        #------------------------------------------------------------#
        blink = self.invulnerable > 0 and int(self.time * 12) % 2 == 0
        if not blink and self.state != "lost":
            if self.on_ground:
                frame = self.hero_anim.frame  # type: ignore
            else:
                frame = "jump"
            image = self.assets.texture("hero", frame=frame, flip_x=self.facing < 0)
            surface.blit(image, (int(self.pos.x + self.box[0] / 2 - 8) - cam, int(self.pos.y + self.box[1] - 16)))
        #------------------------------------------------------------#
        self.draw_hud(surface)
    #----------------------------------------------------------------#
    def draw_hud(self, surface:pg.Surface):
        #------------------------------------------------------------#
        pg.draw.rect(surface, (10, 14, 30, 190), (0, 0, self.size[0], 14))
        self.text(surface, f"SCORE {self.score:05d}", (6, 2))
        self.text(surface, f"COINS {self.coins}", (110, 2))
        heart = self.assets.texture("heart", scale=0.75)
        for i in range(self.lives):
            surface.blit(heart, (self.size[0] - 14 - i * 12, 1))
        #------------------------------------------------------------#
        if self.state == "playing":
            if self.time < 6:
                self.text(surface, self.texts["controls"], (self.size[0] // 2, 24), (255, 255, 255), anchor="midtop")
            return
        #------------------------------------------------------------#
        shade = pg.Surface(self.size, pg.SRCALPHA)
        shade.fill((5, 8, 20, 170))
        surface.blit(shade, (0, 0))
        title = self.texts["win"] if self.state == "won" else self.texts["lose"]
        self.text(surface, title, (self.size[0] // 2, 70), (255, 230, 120), font="title", anchor="center")
        self.text(surface, f"SCORE {self.score}", (self.size[0] // 2, 94), anchor="center")
        self.text(surface, self.texts["restart"], (self.size[0] // 2, 112), anchor="center")


#============================================================#
if __name__ == "__main__":
    #------------------------------------------------------------#
    from demos.framework import run
    #============================================================#
    run(Path(__file__).parent)
