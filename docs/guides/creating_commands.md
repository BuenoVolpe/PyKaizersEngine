# Creating console commands

The developer console can expose selected game actions through explicitly registered Python callbacks. This is safer and easier to document than allowing arbitrary Python evaluation.

## Register a command

```python
def add_coins(context, amount):
    context.game.player.coins += amount
    return f"Added {amount} coins"

game.console.register(
    "game.coins.add",
    add_coins,
    "Add coins to the player",
    {"amount": int},
    category="cheat",
    aliases=("coins.add",),
)
```

The callback receives a `CommandContext` object first. It provides the active `game`, `console`, and currently selected object/name. Declared arguments are converted and passed as keyword arguments.

Run the command in the console:

```text
game.coins.add 250
coins.add amount=250
```

## Argument schemas

A simple schema maps parameter names to Python types:

```python
{"amount": int, "reason": str}
```

A parameter can instead be described by a dictionary:

```python
{
    "amount": {"type": int, "required": True},
    "reason": {"type": str, "default": "debug"},
    "silent": {"type": bool, "default": False}
}
```

Supported built-in conversions are `str`, `int`, `float`, and `bool`. Boolean text accepts `true/1/yes/on` and `false/0/no/off`. Other callable converters are also accepted.

Arguments can be positional or named. Quoted strings are supported by the console tokenizer:

```text
game.message "Hello player"
game.message text="Hello player"
```

## Decorator form

```python
@game.console.command(
    "game.heal",
    description="Restore player health",
    parameters={"amount": int},
    category="game",
)
def heal(context, amount):
    context.game.player.health = min(
        context.game.player.max_health,
        context.game.player.health + amount,
    )
```

## Resource String registration

A command may be associated with a Resource String:

```python
game.console.register(
    "game.coins",
    add_coins,
    "Set the player's coins",
    {"amount": int},
    category="cheat",
    resource="command@game::coins",
)
```

The callback is registered with the Resource String manager. The console can then invoke the command through its resource identifier:

```text
command@game::coins 250
```

If command definitions are loaded from JSON, register the Python callback first. JSON provides metadata and a Resource String reference; it does not implement the callback.

## Unregistering

```python
game.console.unregister("game.coins.add")
```

Unregistering a command removes its command name and aliases from the console. Do not assume that it reverses every external Resource String registration; manage those registrations separately if your game requires it.

## Safety

Do not add a command that evaluates user-supplied Python, shell commands, or unrestricted expressions. Register narrow operations with explicit argument types and validate game-specific constraints inside the callback.
