# Texture system

`TextureHandler` loads images through Resource Strings and can apply frame selection, palette painting, flipping, scaling, explicit dimensions, and rotation.

```python
image = game.texture_handler.get(
    "texture@pyk::characters.dave_sheet",
    {"frame": 17, "color": "blue", "scale": 2},
)
```

The Resource String `texture@pyk::characters.dave_sheet` resolves to `assets/engine/textures/characters/dave_sheet.png`. If a JSON file with the same base name exists beside the image, the texture handler reads it as metadata.

## Texture parameters

Parameters can be supplied in the Resource String or in the second argument to `get()`. The explicit parameter dictionary overrides values parsed from the Resource String.

| Parameter | Behavior |
|---|---|
| `frame` | Selects a sprite-sheet frame by index, name, `[column, row]`, or `[x, y, width, height]`. |
| `rect` | Selects a region directly using `[x, y, width, height]`. |
| `color` | Applies a color-map palette by name or row number. |
| `colorkey` | Enables removal of the magenta color key. |
| `flip_x`, `flip_y` | Flip the image horizontally or vertically. |
| `scale` | Multiplies the image dimensions. |
| `width`, `height` | Set the resulting dimensions. |
| `angle` | Rotates the resulting image. |

The transformation order is frame selection, color-map painting, flipping, sizing, and rotation. Transformed variants are cached by `TextureData`.

## Sprite sheets

A texture metadata JSON file may define a `sheet` object:

```json
{
  "convert_alpha": true,
  "sheet": {
    "frame_width": 16,
    "frame_height": 16,
    "frames": {"front": 0, "jump": 21, "bush": [0, 0, 48, 48]},
    "animations": {
      "walk_side": {"frames": [16, 17, 18, 17], "fps": 8},
      "walk_front": {"row": 2, "count": 3, "fps": 8}
    }
  }
}
```

Optional sheet fields include `columns`, `rows`, `margin`, and `spacing`. Numeric frame indices are ordered from left to right and then top to bottom.

```python
sheet = game.texture_handler.get_sheet("texture@pyk::characters.dave_sheet")
animator = Animator(sheet, "walk_side")
animator.update(dt)
image = game.texture_handler.get(resource, {"frame": animator.frame})
```

`convert_alpha` defaults to `true`. Set it to `false` in the metadata JSON when an opaque conversion is desired.

## Color maps

The engine color map is stored at `assets/color_map.png`.

- Row 0 contains source colors used by sprites and replaced by palette colors.
- Each subsequent row defines a palette, with colors aligned by column to row 0.
- An `(0, 255, 0)` marker at the end of a row indicates that the palette has no further colors; the configured unmapped behavior determines how missing entries are handled.
- A transparent pixel in a palette row makes the corresponding source color transparent.
- Sprite colors absent from row 0 remain unchanged, which allows outlines and details to retain their original colors.

`assets/color_map.json` maps palette names to row indices, for example:

```json
{"names": {"green": 2, "gray": 3, "yellow": 4}, "unmapped": "clamp"}
```

If `assets.game_color_map` is configured in the paths configuration, the game-specific color map takes precedence over the engine color map.

Texture metadata can define:

- `colors`: allowed palette colors; other requested colors are ignored with a warning.
- `use_colorkey`: removes the magenta color key even when no palette is applied.
- `use_colorkey_on_color_map`: when `false`, transparent palette cells are ignored.

The color map API exposes palette colors by name or row:

```python
game.texture_handler.color_map.colors("green")
```
