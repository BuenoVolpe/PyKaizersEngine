# Getting started

## Requirements

Use a supported Python version compatible with the dependencies in `requirements.txt`. Install the project dependencies from the repository root:

```bash
python -m pip install -r requirements.txt
```

Run commands from the repository root. The engine's default configuration and asset paths are relative to that directory.

## Run the demos

```bash
python -m demos.platformer
python -m demos.breakout
python -m demos.pairs
```

The demo guide documents each example. The `demos.arena` command is also referenced by some demo documentation and may be available in repository variants, but this uploaded source archive does not contain a `demos/arena/` package. Use the three demo packages present in this archive.

## First things to try

While a demo is running:

- Press **F2** to open the developer console (unless the binding was changed).
- Enter `help` to list commands.
- Enter `objects` to inspect registered runtime objects.
- Enter `find player` to search for an object/resource containing that text.
- Press **F2** or **Esc** to close the console.

## Repository layout

```text
assets/
  configs/
    default/       # Default engine/game/settings/path/input definitions
  engine/          # Engine-owned textures and audio assets
demos/
  framework.py     # Shared base class used by the demos
  platformer/
  breakout/
  pairs/
engine/
  configs/
  devtools/
  handlers/
  input/
  object_registry/
  resource_string/
  signalbus/
  utils/
game/
  main/            # Pygame event, display, update, and render modules
main.py             # Game runtime and entry point
docs/
requirements.txt
```

## Next steps

Read [Creating a game](creating_a_game.md) to understand the demo structure, then explore the system guides for the services your game needs.
