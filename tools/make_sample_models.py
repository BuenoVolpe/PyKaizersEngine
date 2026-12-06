"""Generates the sample OBJ models in assets/engine/models/. Run from the repo root: python tools/make_sample_models.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
#============================================================#
import numpy as np
from engine.render3d import mesh as M, math3d as m3
#============================================================#
OUT = Path("assets/engine/models")
#============================================================#
def pyramid(base:float=1.0, height:float=1.0) -> M.MeshData:
    b = base / 2
    apex = (0, height, 0)
    corners = [(-b, 0, b), (b, 0, b), (b, 0, -b), (-b, 0, -b)]
    positions, uvs, indices = [apex], [(0.5, 1.0)], []
    for i, c in enumerate(corners):
        positions.append(c); uvs.append(((i % 2), 0.0))
    for i in range(4):
        a, c = 1 + i, 1 + (i + 1) % 4
        indices += [0, a, c]
    indices += [1, 3, 2, 1, 4, 3]                       # base (faces down)
    mesh = M.MeshData(positions, indices, None, uvs, name="pyramid")
    mesh.indices = M._fix_winding(mesh.positions, mesh.indices, M.MeshData(positions, indices).normals)
    return mesh.flat_shaded()
#----------------------------------------------------------------#
def house() -> M.MeshData:
    body = M.cube((2.0, 1.5, 2.0), 1.0)
    roof = pyramid(2.6, 1.0)
    door = M.cube((0.5, 0.9, 0.05), 1.0)
    return M.MeshData.merge([(body, m3.translation((0, 0.75, 0))), (roof, m3.translation((0, 1.5, 0))),
                             (door, m3.translation((0, 0.45, 1.01)))], "house")
#============================================================#
#============================================================#
# "Hero": a low-poly textured character (~1.95 m, 7 boxes = 84 triangles) with a hand-painted 64x64 atlas.
# Faces +Z. Saved as characters/hero.obj + characters/hero.png (the PNG next to an OBJ is its texture).
#============================================================#
ATLAS = 64
REGIONS = {                       # name: (x, y, w, h) in atlas pixels, origin top-left
    "head_front": (0, 0, 16, 16), "head_side": (16, 0, 16, 16), "head_top": (32, 0, 16, 16), "head_back": (48, 0, 16, 16),
    "torso_front": (0, 16, 16, 16), "torso_side": (16, 16, 16, 16), "torso_back": (32, 16, 16, 16), "torso_cap": (48, 16, 16, 16),
    "arm": (0, 32, 16, 16), "leg": (16, 32, 16, 16), "cap": (32, 32, 16, 16), "skin": (48, 32, 16, 16),
    "pack": (0, 48, 16, 16), "pants_cap": (16, 48, 16, 16),
}
#----------------------------------------------------------------#
def hero_atlas() -> np.ndarray:
    skin, hair = (232, 178, 140), (74, 46, 30)
    shirt, shirt_dark, gold = (58, 112, 196), (44, 86, 156), (244, 204, 84)
    pants, boot, belt = (52, 58, 92), (84, 52, 36), (96, 64, 40)
    red, white, pack = (204, 52, 52), (238, 238, 238), (128, 88, 52)
    image = np.zeros((ATLAS, ATLAS, 3), np.uint8)
    def fill(region, color):
        x, y, w, h = REGIONS[region]; image[y:y + h, x:x + w] = color
    def rect(region, x0, y0, x1, y1, color):                       # coordinates relative to the region
        x, y, _, _ = REGIONS[region]; image[y + y0:y + y1, x + x0:x + x1] = color
    #------------------------------------------------------------#
    for region in ("head_front", "head_side", "skin"): fill(region, skin)
    for region in ("head_top", "head_back"): fill(region, hair)
    rect("head_front", 0, 0, 16, 4, hair)                           # fringe
    rect("head_front", 3, 7, 6, 10, (255, 255, 255)); rect("head_front", 10, 7, 13, 10, (255, 255, 255))   # eyes
    rect("head_front", 4, 8, 6, 10, (30, 36, 60)); rect("head_front", 11, 8, 13, 10, (30, 36, 60))
    rect("head_front", 6, 12, 10, 13, (170, 72, 72))                # mouth
    rect("head_side", 0, 0, 16, 5, hair); rect("head_side", 11, 0, 16, 9, hair)
    #------------------------------------------------------------#
    for region in ("torso_front", "torso_side", "torso_back"): fill(region, shirt)
    rect("torso_front", 7, 0, 9, 12, shirt_dark)                    # jacket zip
    rect("torso_front", 3, 3, 6, 6, gold); rect("torso_front", 10, 3, 13, 6, gold)       # pockets/emblems
    for region in ("torso_front", "torso_side", "torso_back"): rect(region, 0, 12, 16, 16, belt)
    rect("torso_front", 6, 12, 10, 16, gold)                        # belt buckle
    fill("torso_cap", belt); fill("pants_cap", pants)
    #------------------------------------------------------------#
    fill("arm", shirt); rect("arm", 0, 0, 16, 2, shirt_dark); rect("arm", 0, 11, 16, 16, skin)
    fill("leg", pants); rect("leg", 0, 12, 16, 16, boot); rect("leg", 0, 11, 16, 12, (36, 38, 60))
    fill("cap", red); rect("cap", 0, 6, 16, 8, white)
    fill("pack", pack); rect("pack", 2, 2, 14, 5, (104, 70, 40)); rect("pack", 7, 5, 9, 9, gold)
    #------------------------------------------------------------#
    rng = np.random.default_rng(7)                                  # a little grain so it reads as painted
    grain = rng.integers(-7, 8, (ATLAS, ATLAS, 1))
    return np.clip(image.astype(int) + grain, 0, 255).astype(np.uint8)
#----------------------------------------------------------------#
def textured_box(center, size, faces:dict) -> M.MeshData:
    # faces: "+x" "-x" "+y" "-y" "+z" "-z" -> region name. UV = that atlas rectangle (shrunk by half a pixel).
    names = ("+x", "-x", "+y", "-y", "+z", "-z")
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    texcoords = ((0, 0), (1, 0), (1, 1), (0, 1))
    half = m3.vec3(size) / 2.0
    positions, normals, uvs, indices = [], [], [], []
    for name, (n, u, v) in zip(names, M._FACES):
        n, u, v = m3.vec3(n), m3.vec3(u), m3.vec3(v)
        x, y, w, h = REGIONS[faces[name]]
        base = len(positions)
        for (a, b), (tu, tv) in zip(corners, texcoords):
            positions.append(m3.vec3(center) + (n + u * a + v * b) * half)
            normals.append(n)
            uvs.append(((x + 0.5 + tu * (w - 1)) / ATLAS, 1.0 - (y + 0.5 + (1 - tv) * (h - 1)) / ATLAS))
        indices += [base, base + 1, base + 2, base, base + 2, base + 3]
    return M.MeshData(positions, indices, normals, uvs, name="part")
#----------------------------------------------------------------#
def hero() -> M.MeshData:
    def sides(front, back, side, top, bottom):
        return {"+z": front, "-z": back, "+x": side, "-x": side, "+y": top, "-y": bottom}
    parts = [
        textured_box((-0.13, 0.40, 0), (0.22, 0.80, 0.24), sides("leg", "leg", "leg", "pants_cap", "pants_cap")),
        textured_box((0.13, 0.40, 0), (0.22, 0.80, 0.24), sides("leg", "leg", "leg", "pants_cap", "pants_cap")),
        textured_box((0, 1.15, 0), (0.52, 0.70, 0.28), sides("torso_front", "torso_back", "torso_side", "torso_cap", "torso_cap")),
        textured_box((-0.365, 1.15, 0), (0.20, 0.70, 0.20), sides("arm", "arm", "arm", "skin", "skin")),
        textured_box((0.365, 1.15, 0), (0.20, 0.70, 0.20), sides("arm", "arm", "arm", "skin", "skin")),
        textured_box((0, 1.68, 0), (0.36, 0.36, 0.34), sides("head_front", "head_back", "head_side", "head_top", "skin")),
        textured_box((0, 1.90, 0), (0.38, 0.10, 0.36), sides("cap", "cap", "cap", "cap", "cap")),
        textured_box((0, 1.855, 0.20), (0.30, 0.03, 0.12), sides("cap", "cap", "cap", "cap", "cap")),
        textured_box((0, 1.20, -0.21), (0.36, 0.45, 0.14), sides("pack", "pack", "pack", "pack", "pack")),
    ]
    return M.MeshData.merge(parts, "hero")
#============================================================#
if __name__ == "__main__":
    from PIL import Image
    M.save_obj(pyramid(1.0, 1.0), OUT / "pyramid.obj")
    M.save_obj(house(), OUT / "house.obj")
    (OUT / "characters").mkdir(parents=True, exist_ok=True)
    M.save_obj(hero(), OUT / "characters" / "hero.obj")
    Image.fromarray(hero_atlas(), "RGB").save(OUT / "characters" / "hero.png")
    print("written:", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()))
