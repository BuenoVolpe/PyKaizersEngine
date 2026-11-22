import pygame as pg
#============================================================#
from engine.utils.json import json_reader
from engine.utils.log import printlog
#============================================================#
# color_map.png
#   Row 0      -> colors to be replaced (the sprites source colors).
#   Rows 1...  -> one palette per row, column by column, in the same order as row 0.
#
# (0, 255, 0) at the end of a row means that the palette does not define that color.
# A transparent palette pixel makes the corresponding source color transparent (magenta = color key).
#============================================================#
FILLER = (0, 255, 0)
#============================================================#
class ColorMap:
    #============================================================#
    def __init__(self, image_path:str, json_path:str=None):
        #------------------------------------------------------------#
        self.names:dict = {}
        self.unmapped:str = "clamp"
        #------------------------------------------------------------#
        self.sources:list = []
        self.palettes:dict = {}
        self._tables:dict = {}
        #------------------------------------------------------------#
        if json_path:
            data = json_reader(json_path, {})
            self.names = {str(k).lower(): int(v) for k, v in data.get("names", {}).items()}
            self.unmapped = data.get("unmapped", "clamp")
        #------------------------------------------------------------#
        self._read_image(image_path)
    #============================================================#
    def _read_image(self, path:str):
        #------------------------------------------------------------#
        image = pg.image.load(str(path))
        width, height = image.get_size()
        #------------------------------------------------------------#
        self.sources = [tuple(image.get_at((x, 0)))[:3] for x in range(width)]
        #------------------------------------------------------------#
        for y in range(1, height):
            #------------------------------------------------------------#
            cells = [tuple(image.get_at((x, y))) for x in range(width)]
            #------------------------------------------------------------#
            # Remove the unused padding at the end of the row.
            trailing = True
            for x in range(width - 1, -1, -1):
                r, g, b, a = cells[x]
                if a == 0:
                    continue
                if (r, g, b) == FILLER and trailing:
                    cells[x] = None
                    continue
                trailing = False
            #------------------------------------------------------------#
            if any(cell is not None and cell[3] > 0 for cell in cells):
                self.palettes[y] = cells
    #============================================================#
    def row_of(self, color) -> int | None:
        #------------------------------------------------------------#
        if isinstance(color, bool) or color is None:
            return None
        #------------------------------------------------------------#
        if isinstance(color, str):
            color = color.strip().lower()
            if color in self.names:
                return self.names[color]
            if color.isdigit():
                color = int(color)
            else:
                return None
        #------------------------------------------------------------#
        if isinstance(color, (int, float)) and int(color) in self.palettes:
            return int(color)
        return None
    #----------------------------------------------------------------#
    def has(self, color) -> bool:
        return self.row_of(color) is not None
    #----------------------------------------------------------------#
    def colors(self, color) -> list:
        #------------------------------------------------------------#
        row = self.row_of(color)
        if row is None:
            return []
        #------------------------------------------------------------#
        result = []
        for value in self._table(row, True).values():
            if value[3] > 0 and tuple(value) not in result:
                result.append(tuple(value))
        return result
    #============================================================#
    def _table(self, row:int, use_transparent:bool) -> dict:
        #------------------------------------------------------------#
        key = (row, use_transparent)
        if key in self._tables:
            return self._tables[key]
        #------------------------------------------------------------#
        cells = self.palettes[row]
        table = {}
        last = None
        #------------------------------------------------------------#
        for x, source in enumerate(self.sources):
            #------------------------------------------------------------#
            cell = cells[x] if x < len(cells) else None
            #------------------------------------------------------------#
            if cell is None:
                if self.unmapped == "clamp" and last is not None:
                    cell = last
                else:
                    continue
            #------------------------------------------------------------#
            elif cell[3] == 0:
                if not use_transparent:
                    continue
            else:
                last = cell
            #------------------------------------------------------------#
            key_bytes = bytes(source)
            if key_bytes not in table:
                table[key_bytes] = cell
        #------------------------------------------------------------#
        self._tables[key] = table
        return table
    #============================================================#
    def paint(self, surface:pg.Surface, color, use_transparent:bool=True) -> pg.Surface:
        #------------------------------------------------------------#
        row = self.row_of(color)
        if row is None:
            printlog.error(f"color_map has no color {color!r}")
            return surface
        #------------------------------------------------------------#
        table = self._table(row, use_transparent)
        width, height = surface.get_size()
        raw = pg.image.tobytes(surface, "RGBA")
        out = bytearray(raw)
        #------------------------------------------------------------#
        for i in range(0, len(raw), 4):
            new = table.get(raw[i:i + 3])
            if new is None:
                continue
            out[i:i + 3] = bytes(new[:3])
            if new[3] == 0:
                out[i + 3] = 0
        #------------------------------------------------------------#
        return pg.image.frombytes(bytes(out), (width, height), "RGBA").convert_alpha()
    #============================================================#
    def remove_colorkey(self, surface:pg.Surface) -> pg.Surface:
        # Colors from row 0 that become transparent in every palette.
        #------------------------------------------------------------#
        keys = set()
        for x, source in enumerate(self.sources):
            cells = [cells[x] for cells in self.palettes.values() if x < len(cells)]
            if cells and all(cell is not None and cell[3] == 0 for cell in cells):
                keys.add(bytes(source))
        #------------------------------------------------------------#
        if not keys:
            keys.add(bytes((255, 0, 255)))
        #------------------------------------------------------------#
        width, height = surface.get_size()
        raw = pg.image.tobytes(surface, "RGBA")
        out = bytearray(raw)
        for i in range(0, len(raw), 4):
            if raw[i:i + 3] in keys:
                out[i + 3] = 0
        #------------------------------------------------------------#
        return pg.image.frombytes(bytes(out), (width, height), "RGBA").convert_alpha()
