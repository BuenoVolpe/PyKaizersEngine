# Developer console commands

The developer console is available in runtime builds and is opened with the key configured by `engine.toggle_console` in the active controls configuration (F2 by default). The console does not evaluate arbitrary Python code and does not use `eval()` or `exec()`.

## Built-in commands

| Command | Example | Purpose |
|---|---|---|
| `help` | `help texture` | List commands or show help for one command. |
| `clear` | `clear` | Clear console output. |
| `echo` | `echo "hello world"` | Print text. |
| `print` | `print "hello world"` | Print text (alias-like built-in command). |
| `info` | `info` | Show runtime information. |
| `objects` | `objects` | List registered update/render objects. |
| `find` | `find player` | Find a registered object or resource. |
| `debug` | `debug false` | Enable or disable runtime debug mode. |
| `select` | `select object@pyk::player` | Select an object by registry name. |
| `get` | `get selected.score` | Read a public attribute path. |
| `inspect` | `inspect selected.score` | Inspect a public attribute path. |
| `set` | `set selected.score 250` | Set a public attribute path. |
| `signal` | `signal signal@pyk::player.died "{}"` | Emit a signal with an optional payload. |
| `sound` | `sound play sound@pyk::sfx.hit` | Play or stop a sound. |
| `texture` | `texture texture@pyk::characters.dave 20 40 preview.dave` | Load and render a texture. |
| `render` | `render texture@pyk::characters.dave 20 40 preview.dave` | Same handler as `texture`. |
| `render_remove` | `render_remove preview.dave` | Remove a rendered image by name. |
| `fps` | `fps` | Show timing information. |

The exact argument schema is defined by the registrations in `engine/devtools/console.py`; use `help <command>` in the running engine for the authoritative runtime usage.

## Attribute paths

`get`, `inspect`, and `set` resolve paths from the `Game` instance. The `selected` prefix refers to the object selected with `select`. Private attributes (names beginning with `_`) are blocked. The path resolver supports dictionary keys and numeric list indices. The `set` command converts the supplied value using the existing value's type.

## Register a command

```python
def heal_player(context, amount):
    player = context.game.player
    player.health = min(player.max_health, player.health + amount)
    return f"Player healed by {amount}"

game.console.register(
    "game.heal",
    heal_player,
    "Restore player health",
    {"amount": int},
    category="game",
    aliases=("heal",),
)
```

Callbacks receive a `CommandContext` first, followed by validated arguments. Supported parameter declarations include types such as `str`, `int`, `float`, and `bool`, as well as parameter dictionaries with `type`, `default`, and `required` fields. Commands can be unregistered with `game.console.unregister(name)`. See [Creating Commands](../guides/creating_commands.md) for more examples.

## Command definitions in JSON

`assets/configs/default/commands.json` stores command metadata. Its `resource` field must refer to a callback that has already been registered in Python. JSON defines metadata; it does not contain executable Python code. A command Resource String, such as `command@pyk::help`, can be executed directly when it resolves to a registered callback.

## Categories

Commands have categories such as `engine`, `debug`, `development`, `cheat`, `easteregg`, `game`, and `custom`. Categories can be enabled or disabled through the console API. Disabling a category does not unregister its commands.
