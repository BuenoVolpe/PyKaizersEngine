# PyKaizersEngine

PyKaizersEngine is a Python **2D game engine** built on Pygame. It provides a reusable runtime and supporting systems for game projects:

- Resource Strings for structured resource identifiers and aliases.
- A Signal Bus for in-process publish/subscribe communication.
- Texture loading, sprite sheets, animation helpers, and palette color maps.
- Sound-effect and music playback.
- JSON-backed configuration and named keyboard/mouse input.
- An object registry and an in-game developer console.
- A simple update/event/render loop.

The engine intentionally leaves game-specific rules and structures—such as entities, collisions, levels, and gameplay systems—to the game code. It is not currently a 3D engine and does not include a physics engine, scene editor, universal entity-component system, or gamepad support.

## Requirements and setup

Run commands from the repository root:

```bash
python -m pip install -r requirements.txt
```

## Run a demo

```bash
python -m demos.platformer
python -m demos.breakout
python -m demos.pairs
```

Press **F2** to open the developer console while a demo is running. Use `help` to inspect available commands.

## Repository structure

```text
assets/       Default configuration and engine-owned assets
demos/        Playable examples and shared demo framework
engine/       Reusable engine systems and handlers
game/         Pygame runtime subsystems (events, update, display, rendering)
docs/         Guides and system documentation
main.py       Game runtime entry point
```

## Documentation

Start with the [documentation index](docs/README.md), then read [Getting started](docs/guides/getting_started.md) and [Creating a game](docs/guides/creating_a_game.md).

All project documentation is written in English. Commands should be run from the repository root unless a guide says otherwise.
