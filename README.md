# PyKaizersEngine

PyKaizersEngine is a 2D game engine built with Python and Pygame. It provides Resource Strings, a Signal Bus, texture and sound handlers, JSON-configurable input, an object registry, and an in-game developer console (F2 by default).

## Requirements and setup

Run all commands from the repository root:

```bash
python -m pip install -r requirements.txt
```

## Run a demo

```bash
python -m tests.platformer
python -m tests.arena
python -m tests.breakout
python -m tests.pairs
```

Asset and configuration paths are relative to the repository root.

## Demos

Each playable demo lives in `tests/<demo-name>/` and is configured with JSON files such as `game.json`, `assets.json`, and `controls.json`. The demos reuse assets from `assets/engine/`; they do not copy those files. See [the demo guide](docs/guides/demos.md).

## Documentation

Start at [the documentation index](docs/README.md).
