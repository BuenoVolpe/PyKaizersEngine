# Intro Handler

`IntroHandler` plays an animated GIF on a Pygame surface, optionally with audio, before the normal game loop begins. The runtime creates it when `configs.game.use_intro` is enabled.

## Runtime configuration

The game configuration is expected to provide an intro GIF path and may provide an audio path:

```json
{
  "use_intro": true,
  "intro": {
    "gif_path": "assets/game/intro.gif",
    "audio_path": "assets/game/intro.ogg"
  }
}
```

Use the actual structure in `assets/configs/default/game.json` as the starting point for your project configuration.

## Direct use

```python
from engine.handlers.intro import IntroHandler

intro = IntroHandler(
    surface=screen,
    gif_path="assets/game/intro.gif",
    sound_path="assets/game/intro.ogg",
    fps=60,
    fade_duration=500,
    background=(0, 0, 0),
)

completed = intro.play(skippable=True, wait_for_audio=True)
```

The GIF is loaded into frames and displayed at the requested playback frame rate. The handler supports a fade duration and a background color. `play()` returns a boolean indicating whether playback completed normally or was interrupted according to the handler's behavior.

## Skipping and audio

`skippable` controls whether user input can interrupt playback. `wait_for_audio` controls whether the intro waits for its audio to finish when applicable. Audio availability depends on Pygame's mixer and the runtime environment.

## Limitations

This is a startup intro player, not a general cutscene timeline, video decoder, or animation editor. Use a GIF and optional audio file supported by the installed Pygame/Pillow environment.
