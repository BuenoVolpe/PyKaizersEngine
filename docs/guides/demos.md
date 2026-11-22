# Playable demos

Run every command from the repository root.

| Demo | Genre | Main features |
|---|---|---|
| `demos/platformer` | Platform game | Animated sprite sheet, color-map palettes, JSON tile map, camera |
| `demos/breakout` | Arcade | Brick palettes from the color map, JSON-defined levels |
| `demos/pairs` | Memory puzzle | Mouse interaction, tinted sprite-sheet icons |

## Launch commands

```bash
python -m demos.platformer
python -m demos.arena
python -m demos.breakout
python -m demos.pairs
```

## Demo folder structure

A typical demo contains:

- `game.json`: window title, scene class (`scene`), resolution, background color, game `rules`, UI `texts`, and optional `smoke_test` event script.
- `assets.json`: aliases for textures, sound effects, and music provided by the engine.
- `controls.json`: additional input bindings merged with the default controls.
- `levels.json`: level data for demos that use multiple levels or a tile map.
- `game.py`: the demo logic, implemented as a subclass of `demos.framework.Demo`.
- `__main__.py`: module entry point used by `python -m demos.<demo>`.

Assets are referenced from `assets/engine/`; the demos do not duplicate them.

Example entries from a demo `assets.json`:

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

In a demo scene, the `Manifest` helpers are used like this:

```python
self.assets.texture("hero", frame=3)
self.assets.animator("hero", "walk_side")
self.sfx("coin")
```

The effective playback volume is the asset volume multiplied by the master volume and the configured channel volume.

## Demo-specific console commands

Open the in-game console with **F2**, then use `help` to inspect registered commands. The following commands are registered by the demo scenes:

| Demo | Command | Purpose |
|---|---|---|
| Platformer | `demo.restart` | Restart the current level |
| Platformer | `demo.score value=250` | Set the score |
| Platformer | `demo.lives value=5` | Set remaining lives |
| Arena | `demo.reset` | Restart the arena |
| Arena | `demo.score value=250` | Set the score |
| Arena | `demo.spawn` | Spawn one enemy |
| Breakout | `demo.reset` | Start a new game |
| Breakout | `demo.score value=250` | Set the score |
| Breakout | `demo.lives value=5` | Set remaining lives |
| Pairs | `demo.reset` | Start a new round |
| Pairs | `demo.score value=250` | Set the score |

The `value` argument is an integer. These commands are registered by the active demo; they are not universal engine commands.

## Headless smoke demos

The smoke-test runner starts each selected demo in a separate process with `SDL_VIDEODRIVER=dummy`. It reads the event script from the demo's `game.json` `smoke_test` entry and posts keyboard and mouse events.

```bash
python demos/smoke_test.py             # Run all configured demos
python demos/smoke_test.py arena       # Run only the Arena demo
python demos/smoke_test.py --shots out # Save screenshots under out/
```
