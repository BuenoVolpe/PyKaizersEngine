# Creating a larger game

This guide describes a recommended way to organize a larger PyKaizersEngine game. It is a project-organization convention, not an editor-generated format or an automatic project loader. The current engine remains responsible for its existing runtime services; your game code is responsible for game-specific systems and for deciding how its data is loaded.

## Recommended separation

For a project with several levels, many assets, and multiple gameplay modules, keep three concerns separate:

1. **Engine configuration:** keep configuration files consumed by the engine in the configuration location expected by the current runtime, normally `assets/configs/`.
2. **Game assets:** create a game-owned directory under `assets/` and place the game's textures, audio, maps, fonts, and other data there.
3. **Game source code:** keep game-specific Python modules in one clearly named package/directory, or use the repository's existing `game/` package when you want to follow the current repository layout.

A possible layout is:

```text
MyGame/
├── assets/
│   ├── configs/
│   │   ├── game.json
│   │   ├── settings.json
│   │   ├── controls.json
│   │   ├── paths.json
│   │   └── resources.json
│   └── my_game/
│       ├── textures/
│       ├── audio/
│       ├── maps/
│       └── fonts/
├── my_game/                 # game-specific Python package
│   ├── __init__.py
│   ├── states/
│   ├── entities/
│   ├── systems/
│   └── data/
├── main.py                  # project entry point
└── requirements.txt
```

The names `MyGame` and `my_game` are examples. Choose one naming convention and use it consistently. Avoid creating multiple competing roots for the same game.

## Configuration files

Use `assets/configs/` for JSON configuration that the engine's configuration system is expected to read. The repository already uses this location and includes defaults in `assets/configs/default/`. Common files include:

- `game.json`: game identity and window-related values, plus intro settings where configured.
- `settings.json`: runtime preferences such as FPS limiting and FPS display.
- `paths.json`: paths used by the engine's path configuration.
- `controls.json`: named input bindings.
- `resources.json`: Resource String definitions/aliases.
- `commands.json`: developer-console command definitions.

You may add other JSON files for your own game, but remember that the engine does **not** automatically understand arbitrary keys or game-specific schemas. Your Python code must load and interpret custom configuration files, or you must connect them to the existing configuration manager deliberately.

### Important path behavior

The current configuration code uses paths relative to the process working directory and has defaults rooted at `assets/configs/`. Run the game from the project root unless you have deliberately changed and tested the path setup. Do not assume that simply moving configuration files into an arbitrary folder makes the engine discover them. Check `engine/configs/paths.py`, `engine/configs/__init__.py`, and the relevant configuration classes when changing this behavior.

If the engine is used as a dependency by a separate game repository, decide explicitly where the runtime's expected `assets/configs/` directory will live. The current implementation should not be treated as providing isolated per-game configuration roots automatically.

## Game assets

Create a dedicated directory such as `assets/my_game/`. Organize it by asset category or by feature; for example:

```text
assets/my_game/
├── textures/
│   ├── characters/
│   ├── environment/
│   └── interface/
├── audio/
│   ├── music/
│   └── sfx/
├── maps/
└── fonts/
```

Keep engine-owned assets and game-owned assets distinguishable. Use Resource Strings and the Asset Manifest where they fit the current implementation. A manifest alias is only a convenient reference: the game still needs to provide valid resource definitions and paths, and the relevant handler must support the resource type.

For large projects, avoid scattering hard-coded file paths throughout gameplay code. Centralize asset references in a manifest or a small game-owned asset module, and keep the directory structure predictable.

## Choose one source-code layout

There are two reasonable approaches. Pick one rather than mixing both without a clear reason.

### Option A: a uniquely named game package

Use a directory named after the game (for example, `my_game/`) when the project has many modules or you want the game code to be clearly separated from the engine package. Put the game's states, entities, systems, and data-loading code inside it. Keep `main.py` at the project root as the entry point that initializes and runs the game.

### Option B: reuse the existing `game/` package and `main.py`

If you are working directly from this repository and prefer its current structure, keep using `game/` for game/runtime Python modules and `main.py` as the entry point. Expand `game/` into subpackages as the project grows. This is simpler and avoids introducing a second top-level game package.

Do not create both `my_game/` and a second unrelated `game/` hierarchy for the same responsibilities. Decide which directory owns game logic and document that decision.

## Suggested module organization

A larger game may divide code by responsibility:

- `states/`: title screen, gameplay, pause, and game-over state logic.
- `entities/`: game-specific actors and objects.
- `systems/`: rules such as combat, inventory, quests, and progression.
- `data/`: loaders and schemas for levels, items, dialogue, and balancing data.
- `ui/`: menus and HUD code.

These are organizational suggestions, not built-in PyKaizersEngine subsystems. The current engine does not provide a universal scene manager, entity-component system, physics engine, collision system, or level editor. Implement or integrate only what the game actually needs.

## Entry point

Keep a single obvious launch point. For the repository layout, that is normally the root `main.py`. It should coordinate startup and hand control to your game-specific code instead of containing every gameplay system itself.

Illustrative example:

```python
# main.py
from game.application import GameApplication

if __name__ == "__main__":
    GameApplication().run()
```

`GameApplication` is an example class that you create; it is not an engine API guaranteed to exist. Adapt the import to the package layout you selected.

## Recommended workflow

1. Start from a working demo or the existing repository structure.
2. Decide whether the source code will live in a uniquely named package or in `game/`.
3. Keep engine-consumed configuration in `assets/configs/` and verify every path from the project root.
4. Create a dedicated game-assets directory under `assets/`.
5. Split gameplay code into modules only when the responsibilities justify it.
6. Centralize loading of game-specific JSON/data and asset references.
7. Keep `main.py` small and make startup order explicit.
8. Test from a clean launch, not only from an IDE session with a different working directory.
9. Document which configuration files are read by the engine and which are read by your own game code.

## Before expanding the architecture

A larger folder structure does not automatically make a game maintainable. Add modules when they represent real boundaries, keep dependencies understandable, and avoid building generic frameworks before the game needs them. The goal is to make the project easier to navigate and change—not to create folders for their own sake.

For a smaller prototype or a short game, see [Creating a game](creating_a_game.md). For the engine's actual configuration behavior, see [Configuration system](../systems/configuration.md).
