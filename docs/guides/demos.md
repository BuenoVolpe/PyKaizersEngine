# Playable demos

Run commands from the repository root.

| Demo | Genre | Demonstrates |
|---|---|---|
| `demos/platformer` | Platform game | Animated sprite sheet, color-map palettes, JSON tile/level data, camera behavior implemented by the demo |
| `demos/breakout` | Arcade | Brick palettes, JSON-defined levels, game-specific scoring and collision logic |
| `demos/pairs` | Memory puzzle | Mouse interaction, sprite-sheet icons, image tinting |

## Launch commands

```bash
python -m demos.platformer
python -m demos.breakout
python -m demos.pairs
```

## Typical demo folder

A demo may contain:

- `game.json`: window title, scene class identifier, resolution, background color, game rules, UI text, and optional smoke-test event script.
- `assets.json`: named aliases for textures, sound effects, and music.
- `controls.json`: additional bindings merged into the engine's default bindings.
- `levels.json`: data used by the demo for levels or tile maps.
- `game.py`: demo logic, commonly implemented as a subclass of `demos.framework.Demo`.
- `__main__.py`: module entry point.

These files are interpreted by the demo framework and individual demo. They are not all universal engine-level schemas.

## Asset example

```json
{
  "textures": {
    "hero": {"texture": "texture@pyk::characters.dave_sheet", "color": "blue", "colorkey": true},
    "coin": {"texture": "texture@pyk::items.generic_survival", "frame": "star", "color": "yellow"}
  },
  "sounds": {
    "coin": {"sound": "sound@pyk::sfx.collect", "volume": 0.6, "channel": "sfx"}
  },
  "music": {
    "theme": {"music": "music@pyk::music.minecraft-theme", "volume": 0.35}
  }
}
```

Typical helpers used by a demo:

```python
self.assets.texture("hero", frame=3)
self.assets.animator("hero", "walk_side")
self.sfx("coin")
```

The manifest combines per-entry volume with master and channel volume settings where those settings are configured by the manifest implementation.

## Demo-specific console commands

The active demo can register its own commands. The exact commands available depend on the active demo's Python code; they are not universal engine commands. Open the console with **F2** and use `help`.

## Headless smoke tests

`demos/smoke_test.py` starts configured demos in separate processes using `SDL_VIDEODRIVER=dummy`. It reads event scripts from each demo's `game.json` `smoke_test` entry and posts keyboard/mouse events.

```bash
python demos/smoke_test.py
python demos/smoke_test.py --shots out
```

A demo name can be passed to select a single configured demo:

```bash
python demos/smoke_test.py platformer
```

Headless mode is intended for automated checks. Audio or display-dependent features may be unavailable in this environment.
