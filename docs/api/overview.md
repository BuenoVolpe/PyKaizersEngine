# API overview

This page is a map of the main public-facing modules. It is not an exhaustive generated API reference; implementation files remain the source of truth for exact signatures.

## Runtime

| Module | Main class/object | Purpose |
|---|---|---|
| `main.py` | `Game` | Initializes services and owns the main loop. |
| `engine.core` | `EngineContext`, `EngineLifecycle` | Lightweight context/lifecycle utilities. |
| `game.main.display` | `Display` | Creates the display and main surface. |
| `game.main.pyevents` | `PyEvents` | Polls and dispatches Pygame events. |
| `game.main.updater` | `Updater` | Updates registered update objects. |
| `game.main.renderer` | `Renderer` | Draws registered images and console UI. |

## Engine services

| Module | Main API | Purpose |
|---|---|---|
| `engine.configs` | `configs`, `ConfigManager` | Load and access configuration groups. |
| `engine.resource_string` | `ResourceStringManager` | Parse, register, define, and resolve identifiers. |
| `engine.object_registry` | `ObjectRegistry` | Store and look up Python objects. |
| `engine.signalbus` | `signalbus`, `SignalBus`, `SignalEmitter` | Publish/subscribe event dispatch. |
| `engine.input` | `InputManager` | Named keyboard and mouse actions. |
| `engine.devtools` | `DeveloperConsole` | Explicitly registered runtime commands. |

## Asset handlers

| Module | Main API | Purpose |
|---|---|---|
| `engine.handlers.texture` | `TextureHandler` | Load, transform, and cache Pygame images. |
| `engine.handlers.texture.sheet` | `SpriteSheet`, `Animation`, `Animator` | Sprite-sheet metadata and animation state. |
| `engine.handlers.sound` | `SoundHandler` | Sound effect and music playback. |
| `engine.handlers.manifest` | `Manifest` | Named aliases for game assets. |
| `engine.handlers.intro` | `IntroHandler` | Startup GIF playback. |

## Important data flow

- Pygame events are polled by `PyEvents`.
- Keyboard/mouse events are forwarded to `InputManager`.
- Game objects are updated by `Updater`.
- `Renderer` draws image entries to the main surface and presents them.
- `ResourceStringManager` resolves registered Python objects and configured aliases.
- Texture/audio handlers interpret asset Resource Strings and load files from configured directories.
- The Signal Bus dispatches callbacks; it does not send events over a network.

## Public API guidance

Prefer using the services exposed by the `Game` instance in game code. Avoid depending on private members beginning with `_`; those are implementation details and may change.

For behavior and examples, use the individual system guides linked from the [documentation index](../README.md).
