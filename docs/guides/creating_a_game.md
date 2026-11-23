# Creating a small game

This guide is for prototypes, game jams, experiments, and small games with a limited number of screens, assets, and gameplay systems. Keep the project simple until its needs justify a larger structure.

## Start from a working example

The simplest way to start with this repository is to copy a suitable folder under `demos/` and adapt its Python game class and configuration. The demos show how the current runtime is used; they are examples, not a formal editor-generated project format.

A small project can begin with a structure like this:

```text
MySmallGame/
├── assets/
│   ├── configs/
│   └── game_assets/
├── game/
│   └── game.py
└── main.py
```

This is an illustrative organization. If you are copying a demo, preserve the entry-point and module structure that the demo uses until you understand how it is launched.

## Typical files

A demo-based game may use:

- `__main__.py`: module entry point, used with `python -m demos.<name>`.
- `game.py`: game-specific logic, commonly a subclass of `demos.framework.Demo`.
- `game.json`: game/window settings and values read by the demo.
- `assets.json`: friendly aliases for textures, sounds, and music.
- `controls.json`: additional or replacement input bindings.
- `levels.json`: optional level data read by that game's own code.

Not every project needs every file. The engine does not automatically interpret arbitrary JSON keys; the demo framework or your own game code must read them.

## Recommended workflow

1. Pick the closest playable demo and run it before changing anything.
2. Copy it to a new package/folder and rename the relevant Python modules.
3. Keep only the configuration files your game actually needs.
4. Put the game's own assets in a clearly named subfolder under `assets/`.
5. Keep the game logic in one or a few Python files while the project is small.
6. Run the game from the repository root and verify that relative asset/configuration paths resolve.
7. Add modules only when a file becomes difficult to understand or has multiple unrelated responsibilities.

## Asset aliases

A demo's `assets.json` may provide friendly names for engine Resource Strings:

```json
{
  "textures": {
    "hero": {
      "texture": "texture@pyk::characters.hero",
      "color": "blue"
    }
  },
  "sounds": {
    "jump": {
      "sound": "sound@pyk::sfx.jump",
      "volume": 0.7,
      "channel": "sfx"
    }
  }
}
```

Use the `Manifest` exposed by the demo framework to retrieve named assets. See [Asset Manifest](../systems/manifest.md).

## Keep the scope realistic

The current engine does not provide a universal entity system, collision engine, scene manager, or level editor. A small game should implement only the rules it needs. For example, a simple arcade game may need only a player object, a few update functions, collision checks, and a score variable.

When the project grows to multiple levels, many assets, or several independent gameplay systems, move to the structure in [Creating a larger game](creating_a_larger_game.md). For configuration details, see [Configuration system](../systems/configuration.md).
