# Asset Manifest

`Manifest` is a convenience layer for accessing named assets from a game's JSON asset manifest. It connects friendly game-facing names to the texture and sound handlers.

The class is implemented in `engine/handlers/manifest/`.

## Manifest structure

A manifest path points to a JSON file with optional `textures`, `sounds`, and `music` sections:

```json
{
  "textures": {
    "hero": {
      "texture": "texture@pyk::characters.dave_sheet",
      "color": "blue"
    }
  },
  "sounds": {
    "pickup": {
      "sound": "sound@pyk::sfx.collect",
      "volume": 0.7,
      "channel": "sfx"
    }
  },
  "music": {
    "theme": {
      "music": "music@pyk::music.theme",
      "volume": 0.4
    }
  }
}
```

The manifest does not contain image/audio bytes. It stores references and options consumed by the handlers.

## Using the manifest

The demo framework exposes a manifest through `self.assets`:

```python
hero_image = self.assets.texture("hero", frame=2)
sheet = self.assets.sheet("hero")
animator = self.assets.animator("hero", "walk_side")

self.assets.play("pickup")
self.assets.play_music("theme")
self.assets.stop_music(fade_ms=250)
```

The texture helper accepts keyword overrides, allowing a game to choose a frame, palette, or other supported texture parameter without duplicating the manifest entry.

## Volume behavior

Sound and music entries may define a base `volume` and a `channel`. The manifest's volume calculation combines the asset volume with configured master and channel levels. Inspect the manifest implementation and the active settings JSON for the exact supported configuration keys.

## Error handling

If a named asset is missing or its entry is malformed, the manifest reports the failure through the engine logging helper and returns/does nothing according to the specific helper's contract. Check the manifest entry name, its `texture`/`sound`/`music` Resource String, and the corresponding asset file.
