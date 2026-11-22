# API overview

This page summarizes the public entry points used by the current engine implementation. It is not an exhaustive generated API reference; inspect the corresponding modules for complete signatures and behavior.

| Component | Import path | Main API |
|---|---|---|
| Object registry | `engine.object_registry` | `register`, `get`, `require`, `unregister`, `items` |
| Resource Strings | `engine.resource_string` | `parse`, `register`, `resolve`, `require`, `define`, `load_definitions` |
| Texture handler | `engine.handlers.texture` | `get`, `get_sheet`, `register`, `load`, `color_map` |
| Sprite sheets | `engine.handlers.texture` | `SpriteSheet.rect`, `Animator.play`, `Animator.update`, `Animator.frame` |
| Color map | `engine.handlers.texture` | `ColorMap.paint`, `ColorMap.colors`, `ColorMap.row_of` |
| Asset manifest | `engine.handlers.manifest` | `texture`, `sheet`, `animator`, `play`, `play_music` |
| Sound handler | `engine.handlers.sound` | `play`, `play_music`, `stop_music`, `load`, `exists` |
| Input manager | `engine.input` | `is_down`, `is_pressed`, `is_released`, `set_binding`, `add_file` |
| Developer console | `engine.devtools` | `register`, `unregister`, `command`, `execute`, `load_definitions` |

For practical examples, see the system guides linked from the [documentation index](../README.md).
