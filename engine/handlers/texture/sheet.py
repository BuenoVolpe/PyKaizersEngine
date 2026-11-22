import pygame as pg
#============================================================#
from engine.utils.log import printlog
#============================================================#
class Animation:
    #============================================================#
    def __init__(self, frames:list, fps:float=8, loop:bool=True):
        #------------------------------------------------------------#
        self.frames:list = list(frames)
        self.fps:float = float(fps)
        self.loop:bool = loop
    #============================================================#
    @property
    def duration(self) -> float:
        return len(self.frames) / self.fps if self.fps > 0 else 0
    #============================================================#
    def frame_at(self, time:float):
        #------------------------------------------------------------#
        if not self.frames:
            return None
        #------------------------------------------------------------#
        index = int(time * self.fps)
        if self.loop:
            return self.frames[index % len(self.frames)]
        return self.frames[min(index, len(self.frames) - 1)]
    #----------------------------------------------------------------#
    def is_finished(self, time:float) -> bool:
        return not self.loop and time >= self.duration
#============================================================#
class SpriteSheet:
    #============================================================#
    def __init__(self, size:tuple, data:dict=None):
        #------------------------------------------------------------#
        data = data or {}
        width, height = size
        #------------------------------------------------------------#
        self.margin:int = data.get("margin", 0)
        self.spacing:int = data.get("spacing", 0)
        usable_w = width - self.margin * 2
        usable_h = height - self.margin * 2
        #------------------------------------------------------------#
        columns = data.get("columns")
        rows = data.get("rows")
        frame_w = data.get("frame_width")
        frame_h = data.get("frame_height")
        #------------------------------------------------------------#
        if frame_w is None:
            frame_w = (usable_w - self.spacing * (columns - 1)) // columns if columns else usable_w
        if frame_h is None:
            frame_h = (usable_h - self.spacing * (rows - 1)) // rows if rows else frame_w
        #------------------------------------------------------------#
        self.frame_width:int = int(frame_w)
        self.frame_height:int = int(frame_h)
        self.columns:int = columns or max(1, (usable_w + self.spacing) // (self.frame_width + self.spacing))
        self.rows:int = rows or max(1, (usable_h + self.spacing) // (self.frame_height + self.spacing))
        #------------------------------------------------------------#
        self.size:tuple = (width, height)
        self.named:dict = {}
        self.animations:dict = {}
        #------------------------------------------------------------#
        for name, value in data.get("frames", {}).items():
            rect = self.rect(value)
            if rect is None:
                printlog.error(f"sheet frame {name!r} is outside the image: {value}")
                continue
            self.named[name] = rect
        #------------------------------------------------------------#
        for name, value in data.get("animations", {}).items():
            self.add_animation(name, value)
    #============================================================#
    @property
    def count(self) -> int:
        return self.columns * self.rows
    #============================================================#
    def rect(self, frame) -> pg.Rect | None:
        #------------------------------------------------------------#
        # frame can be an index, a name, [column, row], or [x, y, width, height].
        if isinstance(frame, str):
            return self.named.get(frame)
        #------------------------------------------------------------#
        if isinstance(frame, (list, tuple)):
            if len(frame) == 4:
                return pg.Rect(*frame)
            column, row = frame
        #------------------------------------------------------------#
        else:
            if frame < 0 or frame >= self.count:
                return None
            column, row = frame % self.columns, frame // self.columns
        #------------------------------------------------------------#
        if column < 0 or row < 0 or column >= self.columns or row >= self.rows:
            return None
        #------------------------------------------------------------#
        x = self.margin + column * (self.frame_width + self.spacing)
        y = self.margin + row * (self.frame_height + self.spacing)
        return pg.Rect(x, y, self.frame_width, self.frame_height)
    #============================================================#
    def add_animation(self, name:str, data) -> Animation:
        #------------------------------------------------------------#
        # {"frames":[0,1,2], "fps":8, "loop":true}  ou  {"row":2, "count":3}  ou  [0,1,2]
        if isinstance(data, (list, tuple)):
            data = {"frames": data}
        #------------------------------------------------------------#
        frames = data.get("frames")
        if frames is None:
            row = data.get("row", 0)
            start = data.get("start", 0)
            count = data.get("count", self.columns - start)
            frames = [row * self.columns + start + i for i in range(count)]
        #------------------------------------------------------------#
        animation = Animation(frames, data.get("fps", 8), data.get("loop", True))
        self.animations[name] = animation
        return animation
#============================================================#
class Animator:
    #============================================================#
    def __init__(self, sheet:SpriteSheet, name:str=None):
        #------------------------------------------------------------#
        self.sheet:SpriteSheet = sheet
        self.name:str = None
        self.time:float = 0
        self.speed:float = 1
        #------------------------------------------------------------#
        if name:
            self.play(name)
    #============================================================#
    def play(self, name:str, restart:bool=False):
        #------------------------------------------------------------#
        if name == self.name and not restart:
            return
        #------------------------------------------------------------#
        if name not in self.sheet.animations:
            printlog.error(f"animation {name!r} does not exist")
            return
        #------------------------------------------------------------#
        self.name = name
        self.time = 0
    #----------------------------------------------------------------#
    def update(self, delta_time:float):
        self.time += delta_time * self.speed
    #============================================================#
    @property
    def animation(self) -> Animation | None:
        return self.sheet.animations.get(self.name)
    #----------------------------------------------------------------#
    @property
    def frame(self):
        animation = self.animation
        return animation.frame_at(self.time) if animation else None
    #----------------------------------------------------------------#
    @property
    def finished(self) -> bool:
        animation = self.animation
        return animation is not None and animation.is_finished(self.time)
