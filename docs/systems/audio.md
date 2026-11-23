# Audio system

`Game.sound_handler` is a Pygame mixer wrapper for sound effects and background music. It resolves ordinary file paths and audio Resource Strings, and caches loaded sound effects.

## Sound effects

```python
game.sound_handler.play("assets/audio/jump.wav", volume=0.8)
```

A sound can be loaded explicitly and reused:

```python
sound = game.sound_handler.load("assets/audio/click.wav", name="ui_click")
game.sound_handler.play(sound)
game.sound_handler.unload("ui_click")
```

`play()` accepts a path, Resource String, or already loaded `pygame.mixer.Sound`. Playback options include loops, maximum playback time, fade-in time, and volume.

## Music

```python
game.sound_handler.play_music(
    "assets/audio/theme.ogg",
    loops=-1,
    fade_ms=500,
)
game.sound_handler.pause_music()
game.sound_handler.resume_music()
game.sound_handler.stop_music(fade_ms=300)
```

Music is managed through Pygame's music channel and is loaded from a file path resolved by the handler.

## Resource String resolution

Examples:

```text
sound@pyk::sfx.hit
music@pyk::music.theme
```

The `pyk` namespace resolves against the configured engine audio directory; the game namespace resolves against the configured game audio directory. When an extension is omitted, the handler tries the configured audio extension and supported fallback extensions.

Use `exists(source)` to check whether a source can be resolved to an existing file.

## Volume

The handler supports setting music volume and the volume of cached sound effects. Values are clamped to the valid Pygame mixer range. When using the `Manifest` helper, per-asset volume and configured master/channel volume are combined by the manifest layer.

## Initialization and cleanup

The mixer is initialized lazily when audio is first needed. On a headless machine or a system without an available audio device, initialization may fail. The handler reports this as a `RuntimeError` when playback is attempted rather than making module import fail.

`shutdown()` stops playback, clears cached sounds, and quits the mixer only when this handler initialized it. `Game.shutdown()` calls this method.
