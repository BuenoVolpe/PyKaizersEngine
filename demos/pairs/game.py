import math
import random
import pygame as pg
#============================================================#
import sys
from pathlib import Path
#------------------------------------------------------------#
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
#============================================================#
from demos.framework import Demo
#============================================================#
class Pairs(Demo):
    #============================================================#
    def start(self):
        #------------------------------------------------------------#
        r = self.rules
        self.cell:int = r["card_size"] + r["card_gap"]
        self.origin = tuple(r["grid_origin"])
        #------------------------------------------------------------#
        self.table = self.assets.texture("table")
        self.back = self.assets.texture("back")
        self.frame_colors = self.color_map.colors("gray")
        self.felt_colors = self.color_map.colors("blue")
        self.new_game()
    #----------------------------------------------------------------#

        self.game.console.register("demo.reset", lambda ctx: self.new_game(),
                                   "Start a new Pairs round", category="game")
        self.game.console.register("demo.score", lambda ctx, value: setattr(self, "score", value) or f"Score set to {value}",
                                   "Set the score", {"value": int}, category="game")
    def new_game(self):
        #------------------------------------------------------------#
        r = self.rules
        rng = random.Random(r["seed"])
        deck = list(range(len(r["cards"]))) * 2
        rng.shuffle(deck)
        #------------------------------------------------------------#
        self.cards:list = []
        for i, kind in enumerate(deck):
            self.cards.append({"kind": kind, "index": i, "flip": 0.0, "up": False, "matched": False})
        #------------------------------------------------------------#
        self.picked:list = []
        self.wait:float = 0
        self.moves:int = 0
        self.score:int = 0
        self.elapsed:float = 0
        self.won:bool = False
    #============================================================#
    def card_rect(self, index:int) -> pg.Rect:
        #------------------------------------------------------------#
        r = self.rules
        column, row = index % r["columns"], index // r["columns"]
        return pg.Rect(self.origin[0] + column * self.cell, self.origin[1] + row * self.cell, r["card_size"], r["card_size"])
    #----------------------------------------------------------------#
    def card_at(self, point) -> dict | None:
        for card in self.cards:
            if self.card_rect(card["index"]).collidepoint(point):
                return card
        return None
    #============================================================#
    def step(self, dt:float):
        #------------------------------------------------------------#
        if self.pressed("pairs.restart"):
            self.new_game()
            return
        #------------------------------------------------------------#
        if not self.won:
            self.elapsed += dt
        #------------------------------------------------------------#
        speed = 1 / self.rules["flip_time"]
        for card in self.cards:
            target = 1.0 if card["up"] else 0.0
            card["flip"] += max(-dt * speed, min(dt * speed, target - card["flip"]))
        #------------------------------------------------------------#
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                self.resolve()
    #----------------------------------------------------------------#
    def resolve(self):
        #------------------------------------------------------------#
        first, second = self.picked
        self.picked = []
        #------------------------------------------------------------#
        if first["kind"] == second["kind"]:
            first["matched"] = second["matched"] = True
            self.score += self.rules["match_score"]
            self.sfx("match")
            if all(card["matched"] for card in self.cards):
                self.won = True
                self.sfx("win")
            return
        #------------------------------------------------------------#
        first["up"] = second["up"] = False
        self.score = max(0, self.score - self.rules["mismatch_penalty"])
        self.sfx("miss")
    #----------------------------------------------------------------#
    def on_event(self, event):
        #------------------------------------------------------------#
        if event.type != pg.MOUSEBUTTONDOWN or event.button != 1:
            return
        if self.won or self.wait > 0 or len(self.picked) >= 2:
            return
        #------------------------------------------------------------#
        card = self.card_at(self.mouse)
        if card is None or card["up"] or card["matched"]:
            return
        #------------------------------------------------------------#
        card["up"] = True
        self.picked.append(card)
        self.sfx("flip")
        if len(self.picked) == 2:
            self.moves += 1
            self.wait = self.rules["mismatch_delay"]
    #============================================================#
    def draw_card(self, surface:pg.Surface, card:dict):
        #------------------------------------------------------------#
        rect = self.card_rect(card["index"])
        size = rect.w
        face = card["flip"] > 0.5
        #------------------------------------------------------------#
        image = pg.Surface((size, size), pg.SRCALPHA)
        if face:
            felt = self.felt_colors
            image.fill(felt[0] if card["matched"] else (235, 232, 220))
            entry = self.rules["cards"][card["kind"]]
            params = {"frame": entry["icon"]}
            if "color" in entry:
                params["color"] = entry["color"]
            icon = self.assets.texture("icons", **params)
            image.blit(icon, icon.get_rect(center=(size // 2, size // 2)))
        else:
            image.fill(self.frame_colors[5])
            image.blit(self.back, self.back.get_rect(center=(size // 2, size // 2)))
        pg.draw.rect(image, self.frame_colors[7], (0, 0, size, size), 2)
        #------------------------------------------------------------#
        # a carta "gira" encolhendo a largura ate o meio da animacao
        squeeze = abs(math.cos(card["flip"] * math.pi))
        width = max(2, int(size * squeeze))
        image = pg.transform.scale(image, (width, size))
        surface.blit(image, image.get_rect(center=rect.center))
        #------------------------------------------------------------#
        hover = self.card_at(self.mouse) is card and not card["up"] and not card["matched"]
        if hover:
            pg.draw.rect(surface, (255, 230, 120), rect.inflate(2, 2), 1)
    #----------------------------------------------------------------#
    def draw(self, surface:pg.Surface):
        #------------------------------------------------------------#
        for y in range(0, self.size[1], 32):
            for x in range(0, self.size[0], 32):
                surface.blit(self.table, (x, y))
        shade = pg.Surface(self.size, pg.SRCALPHA)
        shade.fill((18, 12, 30, 170))
        surface.blit(shade, (0, 0))
        #------------------------------------------------------------#
        for card in self.cards:
            self.draw_card(surface, card)
        #------------------------------------------------------------#
        self.text(surface, self.texts["title"], (20, 20), (255, 230, 120), font="title")
        self.text(surface, f"MOVES  {self.moves}", (20, 60))
        self.text(surface, f"TIME   {int(self.elapsed) // 60}:{int(self.elapsed) % 60:02d}", (20, 74))
        self.text(surface, f"SCORE  {self.score}", (20, 88))
        found = sum(card["matched"] for card in self.cards) // 2
        self.text(surface, f"PAIRS  {found}/{len(self.cards) // 2}", (20, 102))
        self.text(surface, self.texts["help"], (20, 150), (180, 190, 215))
        self.text(surface, self.texts["restart"], (20, 162), (180, 190, 215))
        #------------------------------------------------------------#
        if self.won:
            self.text(surface, self.texts["win"], (80, 128), (255, 230, 120), font="title", anchor="center")


#============================================================#
if __name__ == "__main__":
    #------------------------------------------------------------#
    from demos.framework import run
    #============================================================#
    run(Path(__file__).parent)
