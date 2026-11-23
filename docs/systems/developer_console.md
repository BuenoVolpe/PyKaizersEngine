# Developer console

The in-game developer console is a runtime debugging interface. It is opened with **F2** by default; the key is read from the `engine.toggle_console` input binding. Press **Esc** or the toggle key again to close it.

The console does **not** evaluate arbitrary Python code and does not use `eval()` or `exec()`.

## Interaction

The console supports:

- Command history with Up/Down.
- Tab completion for command names.
- Quoted strings.
- Positional arguments.
- Named arguments in `key=value` form.
- Command aliases and categories.

Examples:

```text
help
help texture
objects
find player
info
fps
```

## Built-in commands

| Command | Example | Purpose |
|---|---|---|
| `help` | `help texture` | List commands or show help for one command. |
| `clear` | `clear` | Clear console output. |
| `echo` | `echo "hello world"` | Print text. |
| `print` | `print "hello world"` | Print text. |
| `info` | `info` | Show runtime information. |
| `objects` | `objects` | List registered update/render objects. |
| `find` | `find player` | Search registered objects/resources. |
| `debug` | `debug false` | Enable or disable runtime debug mode. |
| `select` | `select object@pyk::player` | Select an object by registry name. |
| `get` | `get selected.score` | Read an attribute path. |
| `inspect` | `inspect selected.score` | Inspect an attribute path. |
| `set` | `set selected.score 250` | Set an attribute path. |
| `signal` | `signal signal@pyk::player.died "{}"` | Emit a signal with a payload. |
| `sound` | `sound play sound@pyk::sfx.hit` | Play or stop a sound. |
| `texture` | `texture texture@pyk::characters.dave 20 40 preview.dave` | Load and render a texture. |
| `render` | `render texture@pyk::characters.dave 20 40 preview.dave` | Alias/alternate handler for texture preview. |
| `render_remove` | `render_remove preview.dave` | Remove a rendered preview. |
| `fps` | `fps` | Show timing information. |

Use `help <command>` in the running engine for the authoritative argument schema and usage.

## Attribute paths

`get`, `inspect`, and `set` resolve public attribute paths from the `Game` instance. The `selected` prefix refers to the object selected with `select`. Names beginning with `_` are blocked. The resolver supports dictionary keys and numeric list indices. The `set` command attempts to convert the new value using the existing value's type.

These commands are debugging conveniences. Avoid exposing sensitive or unsafe state through commands in a shipped game.

## Registering a command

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

Callbacks receive a `CommandContext` first, followed by validated keyword arguments. Supported argument declarations include `str`, `int`, `float`, and `bool`, or dictionaries containing `type`, `default`, and `required`.

## Categories and JSON metadata

Commands can be assigned categories such as `engine`, `debug`, `development`, `cheat`, `easteregg`, `game`, or `custom`. Categories can be enabled/disabled through the console API. Disabling a category does not unregister its commands.

`assets/configs/default/commands.json` stores metadata for commands whose Python callbacks have already been registered. JSON does not contain executable callback code. A command's `resource` field can associate a Resource String with its registered callback.

See [Creating console commands](../guides/creating_commands.md) for more examples.
