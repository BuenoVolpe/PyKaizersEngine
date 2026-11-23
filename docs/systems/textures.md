# Texture system

`TextureHandler` loads images using Resource Strings and can select sprite-sheet frames, apply color-map palettes, flip, scale, resize, and rotate images. It is built on Pygame surfaces.

## Loading a texture

```python
image = game.texture_handler.get(
    "texture@pyk::characters.dave_sheet",
    {"frame": 17, "color": "blue", "scale": 2},
)
```

With the default paths, `texture@pyk::characters.dave_sheet` resolves to an image under `assets/engine/textures/`. Game-owned assets use the game namespace and configured game texture directory.

If a JSON metadata file with the same base name exists beside the image, the texture loader reads it.

## Parameters

Parameters may be embedded in the Resource String, supplied in metadata, or passed to `get()`. Explicit parameters passed to `get()` override parameters embedded in the Resource String, which override metadata/default values.

| Parameter | Meaning |
|---|---|
| `frame` | Select a sprite-sheet frame by index, name, `[column, row]`, or `[x, y, width, height]`. |
| `rect` | Select a region using `[x, y, width, height]`. |
| `color` | Apply a color-map palette by name or row index. |
| `colorkey` | Request removal of the configured magenta color key. |
| `flip_x`, `flip_y` | Flip horizontally or vertically. |
| `scale` | Multiply image dimensions. |
| `width`, `height` | Set output dimensions. |
| `angle` | Rotate the result. |

The transformation pipeline is: frame/region selection, color-map painting, flipping, sizing, then rotation.

Transformed variants are cached. The cache is bounded per texture entry; when the configured variant limit is reached, an older entry is discarded.

## Sprite-sheet metadata

A texture metadata file can define a `sheet`:

```json
{
  "convert_alpha": true,
  "sheet": {
    "frame_width": 16,
    "frame_height": 16,
    "frames": {
      "front": 0,
      "jump": 21,
      "bush": [0, 0, 48, 48]
    },
    "animations": {
      "walk_side": {"frames": [16, 17, 18, 17], "fps": 8},
      "walk_front": {"row": 2, "count": 3, "fps": 8}
    }
  }
}
```

Optional sheet fields include `columns`, `rows`, `margin`, and `spacing`. Numeric frame indices are ordered left to right, then top to bottom. Named frames can be indices or explicit rectangles.

```python
sheet = game.texture_handler.get_sheet("texture@pyk::characters.dave_sheet")
from engine.handlers.texture import Animator

animator = Animator(sheet, "walk_side")
animator.update(delta_time)
image = game.texture_handler.get(
    "texture@pyk::characters.dave_sheet",
    {"frame": animator.frame},
)
```

`convert_alpha` defaults to true. Set it to false in metadata when an opaque conversion is desired. Check the `SpriteSheet` and `Animator` implementations for the precise animation timing and frame-selection behavior.

## Color maps

The engine color map is configured through the paths settings. A game-specific color map takes precedence over the engine color map when its image file exists.

Conceptually:

- Row 0 contains source colors that sprites use.
- Subsequent rows define replacement palettes, with columns aligned to row 0.
- Transparent palette cells can make corresponding source colors transparent.
- Source colors not present in row 0 remain unchanged, preserving details such as outlines.
- The color-map JSON maps palette names to row indices and configures behavior for missing palette entries.

Example mapping:

```json
{
  "names": {"green": 2, "gray": 3, "yellow": 4},
  "unmapped": "clamp"
}
```

Texture metadata can also specify `colors` (an allow-list of palette choices), `use_colorkey`, and `use_colorkey_on_color_map`.

The color map API exposes palette colors by name or row, for example:

```python
game.texture_handler.color_map.colors("green")
```

## Caching and errors

Texture data is tracked in the texture atlas/registry. A missing or invalid texture can produce the engine's error texture rather than a usable image. Check logs and verify the Resource String, namespace, configured directory, image path, and metadata.

## Related classes

The texture package includes `TextureAtlas`, `TextureRegistry`, `TextureLoader`, `TextureTransformer`, `TextureData`, `SpriteSheet`, `Animation`, and `Animator`. They separate registration, file loading, metadata, transformation, and animation concerns.
