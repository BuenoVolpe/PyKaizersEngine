# Architecture and frame lifecycle

## What the engine is

PyKaizersEngine is a Python game runtime built on Pygame. Its current rendering model is 2D: game code updates Python objects and submits images to a Pygame surface. The engine provides reusable services around that loop, including configuration, input, resource lookup, texture and audio loading, signals, object lookup, and a developer console.

The engine is not a complete editor or a general-purpose game framework with every subsystem built in. Game-specific rules, entities, collisions, levels, and UI behavior are implemented by the game or demo.

## Main runtime object

`Game` is defined in the repository-root `main.py`. Constructing it initializes the runtime services and loads configuration-backed resources. The main services exposed on a `Game` instance include:

| Attribute | Responsibility |
|---|---|
| `object_registry` | Lookup table for registered runtime objects. |
| `resource_string_manager` | Parses, registers, defines, and resolves Resource Strings. |
| `input` | Tracks keyboard/mouse state and named actions. |
| `display` | Creates the display and main drawing surface. |
| `pyevents` | Polls and dispatches Pygame events. |
| `updater` | Updates registered update objects. |
| `renderer` | Draws registered images and the developer console. |
| `texture_handler` | Loads and transforms images. |
| `sound_handler` | Loads and plays sound effects and music. |
| `console` | Runs explicitly registered developer commands. |
| `intro_handler` | Optional startup intro, when enabled by game configuration. |

The module also uses shared objects exposed through `game.globalclasses` and a module-level Signal Bus. These are convenient shared services, not isolated per-game instances.

## Frame lifecycle

`Game.run()` performs the optional intro and then repeats the following operations:

1. Measure elapsed time using `time.perf_counter()`.
2. Accumulate elapsed time in `game.time` (milliseconds).
3. Poll and process events through `PyEvents.handle()`.
4. Stop the loop if a quit event is reported.
5. Update registered objects through `Updater.update()`.
6. Clear one-frame input states with `InputManager.end_frame()`.
7. Draw the renderer's registered images and console.
8. Update the display and apply the configured frame limit.

`Game.step(delta_time)` contains the event, update, input-reset, and render portion of one frame. `Game.run()` owns the outer timing and display-update loop.

### Delta time

`delta_time` is measured in seconds. Use it to make movement and animation independent of frame rate:

```python
player.x += player.speed * delta_time
```

The `game.time` accumulator is in milliseconds. Do not mix these units.

## Update and render objects

`Updater` and `Renderer` maintain separate collections:

- Objects added to the updater are expected to provide the update behavior used by `Updater.update(delta_time)`.
- Images added to the renderer are drawn to the main surface and then presented on the display.
- The event system has its own object registration mechanism for event-aware objects.

The exact object contract is defined by the relevant implementation under `game/main/`. These registries do not automatically create game entities, perform collision detection, or manage object lifetimes.

## Shutdown

`Game.run()` calls `shutdown()` in a `finally` block. Shutdown stops and releases the sound handler and calls `pygame.quit()`. If you create additional external resources in game code, release them in your own shutdown path.

## Important implementation boundaries

- Rendering is Pygame 2D surface blitting.
- There is no built-in physics or collision solver.
- There is no universal scene/level/entity API.
- There is no gamepad support in `InputManager`.
- The developer console does not execute arbitrary Python code.
- Resource String type marks classify identifiers; they do not create loaders by themselves.
