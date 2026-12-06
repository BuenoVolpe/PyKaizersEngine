import os
import subprocess
import sys
from pathlib import Path
#============================================================#
HERE = Path(__file__).resolve().parent
#============================================================#
# python tests/smoke_test.py                    all demos, each in a separate process
# python tests/smoke_test.py platformer         one demo only
# python tests/smoke_test.py --shots pasta      save one screenshot per demo
#
# Each demo script is configured in game.json > smoke_test: [frame, "keydown"|"keyup"|"click"|"mousedown"|"mouseup"|"move", argument].
#============================================================#
def demos() -> list:
    # 3D demos (engine.render_mode == "3d") need a real OpenGL window; the dummy video driver cannot run them.
    # Their logic is covered by `python -m tests.test_demos_headless`.
    import json
    def is_3d(folder:Path) -> bool:
        try:
            return json.loads((folder / "game.json").read_text(encoding="utf-8")).get("engine", {}).get("render_mode", "2d") == "3d"
        except (OSError, ValueError):
            return False
    return sorted(p.name for p in HERE.iterdir() if (p / "game.json").is_file() and not is_3d(p))
#============================================================#
def to_window(game, point) -> tuple:
    # The JSON script uses game-space coordinates (320x180), while events use window coordinates.
    k = game.screen.get_width() / game.main_surface.get_width()
    return int(point[0] * k), int(point[1] * k)
#============================================================#
def run_one(name:str, shots:str=None):
    #------------------------------------------------------------#
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    #------------------------------------------------------------#
    from Demos.framework import boot, pg
    from engine.input import InputManager
    from engine.utils.json import json_reader
    #------------------------------------------------------------#
    folder = HERE / name
    game, scene = boot(folder)
    smoke = json_reader(folder / "game.json", {}).get("smoke_test", {})
    script = smoke.get("script", [])
    frames = smoke.get("frames", 300)
    #------------------------------------------------------------#
    for frame in range(frames):
        for when, kind, arg in script:
            if when != frame:
                continue
            if kind in ("keydown", "keyup"):
                pg.event.post(pg.event.Event(pg.KEYDOWN if kind == "keydown" else pg.KEYUP, key=InputManager._key_code(arg)))
            elif kind == "click":
                pos = to_window(game, arg)
                pg.event.post(pg.event.Event(pg.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0)))
                pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=pos, button=1))
                pg.event.post(pg.event.Event(pg.MOUSEBUTTONUP, pos=pos, button=1))
            elif kind in ("mousedown", "mouseup"):
                pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN if kind == "mousedown" else pg.MOUSEBUTTONUP, pos=to_window(game, arg), button=1))
            elif kind == "shot" and shots:
                Path(shots).mkdir(parents=True, exist_ok=True)
                pg.image.save(game.screen, str(Path(shots) / f"{name}_{arg}.png"))
            elif kind == "move":
                pg.event.post(pg.event.Event(pg.MOUSEMOTION, pos=to_window(game, arg), rel=(0, 0), buttons=(0, 0, 0)))
        game.pass_time(1 / 60)
        game.step(1 / 60)
    #------------------------------------------------------------#
    if shots:
        Path(shots).mkdir(parents=True, exist_ok=True)
        pg.image.save(game.screen, str(Path(shots) / f"{name}.png"))
    print(f"[ok] {name}: {frames} frames")
#============================================================#
if __name__ == "__main__":
    #------------------------------------------------------------#
    args = sys.argv[1:]
    shots = None
    if "--shots" in args:
        index = args.index("--shots")
        shots = args[index + 1]
        del args[index:index + 2]
    #------------------------------------------------------------#
    if args:
        sys.path.insert(0, str(HERE.parent))
        run_one(args[0], shots)
        sys.exit(0)
    #------------------------------------------------------------#
    failed = []
    for name in demos():
        command = [sys.executable, str(Path(__file__)), name] + (["--shots", shots] if shots else [])
        if subprocess.run(command, cwd=HERE.parent).returncode != 0:
            failed.append(name)
    #------------------------------------------------------------#
    print("FAILED: " + ", ".join(failed) if failed else "all demos ran")
    sys.exit(1 if failed else 0)
