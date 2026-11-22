# Input system

`InputManager` converts Pygame keyboard and mouse events into named actions. Default bindings are stored in `assets/configs/default/controls.json`.

```python
if game.input.is_down("movement.forward"):
    player.move_forward()

if game.input.is_pressed("actions.jump"):
    player.jump()
```

- `is_down(action)` is true for as long as a bound key or mouse button is held.
- `is_pressed(action)` is true during the frame in which the action becomes pressed.
- `is_released(action)` is true during the frame in which the action is released.
- `set_binding(action, keys, save=True)` changes a binding and, by default, persists it.
- `add_file(path)` merges another JSON controls file into the current bindings. Demo-specific controls use this method.

Keyboard names use Pygame key constant suffixes, such as `W`, `SPACE`, `LSHIFT`, and `UP`. Mouse buttons use `BUTTON1`, `BUTTON2`, and so on. Keyboard and mouse input are supported; gamepad input is not implemented.
