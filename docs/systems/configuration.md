# Configuration system

Configuration is loaded through the module-level `configs` object in `engine/configs/`. It groups the engine's configuration domains and provides access to their values.

## Configuration files

The repository contains default JSON files under `assets/configs/default/`:

| File | Main purpose |
|---|---|
| `engine.json` | Engine identity, Resource String separators/type marks, and supported extension settings. |
| `game.json` | Game/window settings and optional intro configuration. |
| `settings.json` | Runtime preferences such as frame limiting and FPS display. |
| `paths.json` | Locations of engine/game assets and configuration resources. |
| `resources.json` | Resource String alias definitions. |
| `controls.json` | Default named keyboard and mouse actions. |
| `commands.json` | Developer-console command metadata linked to Python callbacks. |

Files at `assets/configs/` may act as project-level overrides. The configuration loader combines defaults with the selected configuration data. The exact resolution of paths depends on the configured path values and the current working directory.

## Reading configuration

```python
from engine.configs import configs

window_title = configs.game.window_title
max_fps = configs.settings.max_fps
texture_directory = configs.paths.engine.textures
```

Configuration dictionaries are exposed through attribute-style objects. Inspect the actual JSON file to confirm the available keys; a key being absent should not be assumed to have a meaningful value.

## ConfigManager API

`ConfigManager` provides operations for the named configuration groups:

```python
from engine.configs import ConfigManager

manager = ConfigManager()
value = manager.get("settings", "max_fps", default_value=60)
manager.set("settings", "max_fps", 120)
manager.save("settings")
manager.reload("settings")
```

The manager's supported group names and load behavior are defined in `engine/configs/__init__.py`. `get_data(config)` returns the data object for a group. `set(config, key, value)` updates a key, while `save(config)` persists that group's data.

## Defaults and overrides

`ConfigsBase` handles loading, default values, merging, and saving. The merge is intended to let project configuration override default values while retaining unspecified defaults. `set_to_default()` restores the in-memory object to its defaults; use `save()` only when you intentionally want to write changes to disk.

## Paths matter

The runtime uses paths such as `assets/configs/default/controls.json` directly. Launching the game from a different working directory can therefore cause files not to be found. For normal use, run commands from the repository root.

## Editing safely

- Keep JSON valid.
- Preserve required structural objects such as `paths`, `resources`, and action groups.
- Check code that reads a setting before adding or renaming it.
- Do not assume every field in `game.json` is interpreted by the engine core; some are read only by the demo/game layer.
