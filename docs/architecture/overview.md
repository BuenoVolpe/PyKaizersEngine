# Architecture overview

`main.py` defines and starts `Game`. During initialization, it creates the object registry, input manager, Resource String manager, display, event handler, renderer, updater, texture and sound handlers, and developer console. The console and other runtime services are registered in the object registry and, where applicable, in the Resource String manager.

## Frame lifecycle

`Game.run()` owns the main loop and calls `Game.step(delta_time)` once per frame:

1. `PyEvents.handle()` processes Pygame events and forwards them to input, the console, and registered event objects.
2. `Updater.update()` processes queued Signal Bus work and calls `update(dt)` on registered update objects.
3. `Renderer.draw()` draws registered images in priority order onto the logical surface and scales that surface to the display.
4. `Game.display_update()` updates the display, optionally adds FPS to the window caption, and applies the configured frame-rate limit.

`Game.step()` returns `False` when a quit event is received. The headless smoke tests use the same game initialization and event/update/render path with SDL's dummy video driver.

## Main directories

- `engine/`: reusable engine systems, including configuration, handlers, input, Resource Strings, Signal Bus, object registry, utilities, and developer tools.
- `game/`: runtime loop components such as display, Pygame event handling, renderer, and updater.
- `assets/engine/`: textures, audio, and fonts shipped with the engine.
- `assets/configs/`: runtime configuration. The `default/` directory contains baseline values.
- `tests/`: playable demo projects and automated smoke tests.
- `docs/`: user and API documentation.

## Handlers

| Handler | Responsibility |
|---|---|
| `TextureHandler` | Loads images and applies frame selection, color-map painting, flipping, scaling, sizing, and rotation; transformed variants are cached. |
| `SoundHandler` | Loads and plays sound effects and music; supports `sound@pyk::...` and `music@pyk::...` Resource Strings. |
| `Manifest` | Reads a demo's `assets.json` and exposes aliases for engine textures, sounds, and music. |
| `IntroHandler` | Plays the configured GIF and audio intro when `configs.game.use_intro` is enabled. |
