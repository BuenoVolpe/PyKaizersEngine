# Sound handler

`Game.sound_handler` is initialized with the engine's `ResourceStringManager`.

## Playback

```python
# Play a short sound effect (cached after its first load).
game.sound_handler.play("assets/audio/jump.wav", volume=0.8)

# Play background music.
game.sound_handler.play_music("assets/audio/theme.ogg", loops=-1, fade_ms=500)
game.sound_handler.pause_music()
game.sound_handler.resume_music()
game.sound_handler.stop_music(fade_ms=300)

# Manage the sound cache explicitly.
sound = game.sound_handler.load("assets/audio/click.wav", name="ui_click")
game.sound_handler.play(sound)
game.sound_handler.unload("ui_click")
```

Resource Strings are also supported. For example, `sound@pyk::sfx.hit` resolves to `assets/engine/audio/sfx/hit.wav`. When the Resource String does not specify an extension, the handler tries its configured supported extensions. `music@pyk::music.minecraft-theme` can be passed to `play_music()`. Use `exists(source)` to check whether a source file exists.

The mixer is initialized only when needed. `shutdown()` stops playback, clears cached sounds, and quits the mixer only if this handler initialized it. Audio initialization may fail on headless systems; in that case, playback raises a `RuntimeError` instead of failing during module import.
