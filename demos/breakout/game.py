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
class Breakout(Demo):
    #============================================================#
    def start(self):
        #------------------------------------------------------------#
        data = json_reader(self.folder / "levels.json", {})
        self.legend:dict = data["legend"]
        self.levels:list = data["levels"]
        self.rng = random.Random(5)
        self.mouse_moved:bool = False
        #------------------------------------------------------------#
        self.brick_images:dict = {}
        for key, entry in self.legend.items():
            self.brick_images[key] = self.make_bricks(entry["color"])
        #------------------------------------------------------------#
        self.paddle_colors = self.color_map.colors("blue")
        self.assets.play_music("theme")
        self.new_game()
    #----------------------------------------------------------------#

        self.game.console.register("demo.reset", lambda ctx: self.new_game(),
                                   "Restart the Breakout demo", category="game")
        self.game.console.register("demo.score", lambda ctx, value: setattr(self, "score", value) or f"Score set to {value}",
                                   "Set the score", {"value": int}, category="game")
        self.game.console.register("demo.lives", lambda ctx, value: setattr(self, "lives", value) or f"Lives set to {value}",
                                   "Set the remaining lives", {"value": int}, category="game")
    def make_bricks(self, color:str) -> list:
        #------------------------------------------------------------#
        # Each brick has a number of hit points; damage darkens it using shades from the palette.
        palette = self.color_map.colors(color)
        w, h = self.rules["brick_size"]
        images = []
        for shade in range(3):
            base = palette[min(2 + shade * 2, len(palette) - 1)]
            light = palette[min(shade * 2, len(palette) - 1)]
            dark = palette[min(4 + shade * 2, len(palette) - 1)]
            image = pg.Surface((w, h), pg.SRCALPHA)
            image.fill(base)
            pg.draw.line(image, light, (0, 0), (w - 1, 0))
            pg.draw.line(image, dark, (0, h - 1), (w - 1, h - 1))
            pg.draw.rect(image, dark, (0, 0, w, h), 1)
            images.append(image)
        return images
    #----------------------------------------------------------------#
    def new_game(self):
        self.level_index:int = 0
        self.score:int = 0
        self.lives:int = self.rules["lives"]
        self.state:str = "ready"
        self.load_level()
    #----------------------------------------------------------------#
    def load_level(self):
        #------------------------------------------------------------#
        w, h = self.rules["brick_size"]
        gap = self.rules["brick_gap"]
        rows = self.levels[self.level_index]["rows"]
        left = (self.size[0] - len(rows[0]) * (w + gap) + gap) // 2
        #------------------------------------------------------------#
        self.bricks:list = []
        for r, line in enumerate(rows):
            for c, char in enumerate(line):
                if char in self.legend:
                    entry = self.legend[char]
                    rect = pg.Rect(left + c * (w + gap), self.rules["bricks_top"] + r * (h + gap), w, h)
                    self.bricks.append({"rect": rect, "key": char, "hp": entry["hp"], "max": entry["hp"]})
        #------------------------------------------------------------#
        self.drops:list = []
        self.wide_timer:float = 0
        self.reset_ball()
    #----------------------------------------------------------------#
    def reset_ball(self):
        self.paddle_x:float = self.size[0] / 2
        self.ball = pg.Vector2(self.paddle_x, self.rules["paddle_y"] - 6)
        self.vel = pg.Vector2()
        self.speed:float = self.rules["ball_speed"]
        self.state = "ready" if self.state != "won" else self.state
    #============================================================#
    @property
    def paddle_width(self) -> int:
        return self.rules["paddle_wide"] if self.wide_timer > 0 else self.rules["paddle_size"][0]
    #----------------------------------------------------------------#
    @property
    def paddle_rect(self) -> pg.Rect:
        w, h = self.paddle_width, self.rules["paddle_size"][1]
        return pg.Rect(int(self.paddle_x - w / 2), self.rules["paddle_y"], w, h)
    #============================================================#
    def step(self, dt:float):
        #------------------------------------------------------------#
        if self.state in ("won", "lost"):
            if self.pressed("breakout.restart"):
                self.new_game()
            return
        #------------------------------------------------------------#
        self.step_paddle(dt)
        self.wide_timer = max(0, self.wide_timer - dt)
        #------------------------------------------------------------#
        if self.state == "ready":
            self.ball.update(self.paddle_x, self.rules["paddle_y"] - 5)
            if self.pressed("breakout.launch") or self.pressed("mouse.primary"):
                self.vel = pg.Vector2(self.rng.choice((-0.4, 0.4)), -1).normalize() * self.speed
                self.state = "playing"
            return
        #------------------------------------------------------------#
        self.step_ball(dt)
        self.step_drops(dt)
    #----------------------------------------------------------------#
    def step_paddle(self, dt:float):
        #------------------------------------------------------------#
        direction = int(self.down("breakout.right")) - int(self.down("breakout.left"))
        if direction:
            self.paddle_x += direction * self.rules["paddle_speed"] * dt
        elif self.mouse_moved:
            self.paddle_x += max(-self.rules["paddle_speed"] * dt * 2, min(self.rules["paddle_speed"] * dt * 2, self.mouse.x - self.paddle_x))
        half = self.paddle_width / 2
        self.paddle_x = max(half, min(self.size[0] - half, self.paddle_x))
    #----------------------------------------------------------------#
    def step_ball(self, dt:float):
        #------------------------------------------------------------#
        size = self.rules["ball_size"]
        r = size / 2
        # Use small simulation steps so the ball cannot tunnel through a brick.
        steps = max(1, int(self.speed * dt / 3) + 1)
        for _ in range(steps):
            self.ball += self.vel * dt / steps
            if self.collide_walls(r) or self.collide_paddle(r) or self.collide_bricks(r):
                pass
        #------------------------------------------------------------#
        if self.ball.y > self.size[1] + 8:
            self.lives -= 1
            self.sfx("lose")
            if self.lives <= 0:
                self.state = "lost"
            else:
                self.state = "ready"
                self.reset_ball()
    #----------------------------------------------------------------#
    def collide_walls(self, r:float) -> bool:
        #------------------------------------------------------------#
        hit = False
        if self.ball.x < r:
            self.ball.x, self.vel.x, hit = r, abs(self.vel.x), True
        elif self.ball.x > self.size[0] - r:
            self.ball.x, self.vel.x, hit = self.size[0] - r, -abs(self.vel.x), True
        if self.ball.y < 16 + r:
            self.ball.y, self.vel.y, hit = 16 + r, abs(self.vel.y), True
        return hit
    #----------------------------------------------------------------#
    def collide_paddle(self, r:float) -> bool:
        #------------------------------------------------------------#
        paddle = self.paddle_rect
        if self.vel.y <= 0 or not paddle.inflate(r * 2, r * 2).collidepoint(self.ball):
            return False
        if self.ball.y > paddle.bottom:
            return False
        #------------------------------------------------------------#
        # The impact position on the paddle changes the bounce angle.
        offset = max(-1, min(1, (self.ball.x - paddle.centerx) / (paddle.width / 2)))
        angle = math.radians(offset * 60)
        self.vel = pg.Vector2(math.sin(angle), -math.cos(angle)) * self.speed
        self.ball.y = paddle.top - r
        self.sfx("paddle")
        return True
    #----------------------------------------------------------------#
    def collide_bricks(self, r:float) -> bool:
        #------------------------------------------------------------#
        for brick in self.bricks:
            rect = brick["rect"]
            if not rect.inflate(r * 2, r * 2).collidepoint(self.ball):
                continue
            #------------------------------------------------------------#
            overlap_x = (rect.w / 2 + r) - abs(self.ball.x - rect.centerx)
            overlap_y = (rect.h / 2 + r) - abs(self.ball.y - rect.centery)
            if overlap_x < overlap_y:
                self.vel.x = -self.vel.x
            else:
                self.vel.y = -self.vel.y
            #------------------------------------------------------------#
            brick["hp"] -= 1
            self.speed = min(self.rules["ball_speed_max"], self.speed + self.rules["ball_speed_gain"])
            self.vel.scale_to_length(self.speed)
            if brick["hp"] > 0:
                self.sfx("tough")
                return True
            #------------------------------------------------------------#
            self.bricks.remove(brick)
            self.score += self.legend[brick["key"]]["score"]
            self.sfx("brick")
            if self.rng.random() < self.rules["powerup_chance"]:
                kind = self.rng.choice(["heart", "wide"])
                self.drops.append({"pos": pg.Vector2(rect.center), "kind": kind})
            if not self.bricks:
                self.next_level()
            return True
        return False
    #----------------------------------------------------------------#
    def next_level(self):
        #------------------------------------------------------------#
        self.sfx("clear")
        self.level_index += 1
        if self.level_index >= len(self.levels):
            self.state = "won"
            return
        self.state = "ready"
        self.load_level()
    #----------------------------------------------------------------#
    def step_drops(self, dt:float):
        #------------------------------------------------------------#
        paddle = self.paddle_rect
        for drop in self.drops[:]:
            drop["pos"].y += self.rules["powerup_speed"] * dt
            if paddle.inflate(10, 10).collidepoint(drop["pos"]):
                self.drops.remove(drop)
                self.sfx("power")
                if drop["kind"] == "heart":
                    self.lives = min(self.lives + 1, 5)
                else:
                    self.wide_timer = self.rules["wide_time"]
            elif drop["pos"].y > self.size[1] + 8:
                self.drops.remove(drop)
    #============================================================#
    def on_event(self, event):
        if event.type == pg.MOUSEMOTION:
            self.mouse_moved = True
        elif event.type == pg.KEYDOWN and event.key in (pg.K_a, pg.K_d, pg.K_LEFT, pg.K_RIGHT):
            self.mouse_moved = False
    #============================================================#
    def draw(self, surface:pg.Surface):
        #------------------------------------------------------------#
        wall = self.assets.texture("wall")
        for y in range(16, self.size[1], 32):
            for x in range(0, self.size[0], 32):
                surface.blit(wall, (x, y))
        shade = pg.Surface(self.size, pg.SRCALPHA)
        shade.fill((8, 10, 28, 190))
        surface.blit(shade, (0, 0))
        #------------------------------------------------------------#
        for brick in self.bricks:
            damage = brick["max"] - brick["hp"]
            surface.blit(self.brick_images[brick["key"]][min(damage, 2)], brick["rect"])
        #------------------------------------------------------------#
        paddle = self.paddle_rect
        colors = self.paddle_colors
        pg.draw.rect(surface, colors[min(3, len(colors) - 1)], paddle, border_radius=2)
        pg.draw.rect(surface, colors[0], (paddle.x + 2, paddle.y + 1, paddle.w - 4, 2), border_radius=1)
        pg.draw.rect(surface, colors[min(6, len(colors) - 1)], paddle, 1, border_radius=2)
        #------------------------------------------------------------#
        for drop in self.drops:
            self.blit_center(surface, self.assets.texture(drop["kind"]), drop["pos"])
        self.blit_center(surface, self.assets.texture("ball"), self.ball)
        #------------------------------------------------------------#
        self.draw_hud(surface)
    #----------------------------------------------------------------#
    def draw_hud(self, surface:pg.Surface):
        #------------------------------------------------------------#
        pg.draw.rect(surface, (8, 8, 20, 220), (0, 0, self.size[0], 14))
        self.text(surface, f"SCORE {self.score:05d}", (6, 2))
        self.text(surface, f"LEVEL {self.level_index + 1}  {self.levels[min(self.level_index, len(self.levels) - 1)]['name']}", (100, 2))
        heart = self.assets.texture("heart", scale=0.75)
        for i in range(self.lives):
            surface.blit(heart, (self.size[0] - 14 - i * 12, 1))
        #------------------------------------------------------------#
        if self.state == "ready":
            self.text(surface, self.texts["launch"], (self.size[0] // 2, 128), anchor="midtop")
        if self.state in ("won", "lost"):
            shade = pg.Surface(self.size, pg.SRCALPHA)
            shade.fill((5, 5, 15, 170))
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
