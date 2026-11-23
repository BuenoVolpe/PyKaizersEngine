# Input system

`InputManager` converts Pygame keyboard and mouse events into named actions. Game logic can query actions rather than checking raw key constants throughout the code.

## Querying actions

```python
if game.input.is_down("movement.forward"):
    player.move_forward()

if game.input.is_pressed("actions.jump"):
    player.jump()

if game.input.is_released("actions.jump"):
    player.finish_jump()
```

- `is_down(action)` is true while any bound key/button is held.
- `is_pressed(action)` is true during the frame in which a bound key/button transitions to down.
- `is_released(action)` is true during the frame in which a bound key/button transitions to up.

An action can have multiple bindings. The query returns true if any binding matches.

## Default actions

The built-in fallback defaults include:

| Action | Default bindings |
|---|---|
| `movement.forward` | `W`, `UP` |
| `movement.backward` | `S`, `DOWN` |
| `movement.left` | `A`, `LEFT` |
| `movement.right` | `D`, `RIGHT` |
| `actions.jump` | `SPACE` |
| `actions.interact` | `E` |
| `engine.toggle_console` | `F2` |
| `mouse.primary` | `BUTTON1` |
| `mouse.secondary` | `BUTTON3` |

The file `assets/configs/default/controls.json` is loaded and merged with these fallback defaults.

## Controls JSON format

Actions are grouped in a JSON object:

```json
{
  "movement": {
    "forward": ["W", "UP"],
    "backward": ["S", "DOWN"]
  },
  "actions": {
    "jump": ["SPACE"]
  }
}
```

The action name becomes `group.action`, such as `movement.forward`.

A demo can add or override bindings:

```python
game.input.add_file("demos/my_game/controls.json")
```

`add_file()` merges the file's action entries into the current binding map. If the same action is present, the later file's binding replaces that action's list.

## Changing and saving bindings

```python
game.input.set_binding("actions.jump", ["SPACE", "W"], save=True)
```

`set_binding(action, keys, save=False)` accepts a single key name or a list. `save()` writes the current bindings to the manager's configured controls path.

## Event timing

The runtime processes Pygame events before updating game objects. `InputManager.end_frame()` clears the one-frame `pressed` and `released` sets after the update pass. Query `is_pressed()` and `is_released()` during the update phase, not after `end_frame()`.

## Supported devices

The current implementation supports keyboard keys and mouse buttons. Gamepad/controller input is not implemented. Mouse motion and wheel events are handled by the Pygame event layer, but they are not exposed as named button actions by `InputManager`.
