# Creating console commands

Register command callbacks from your game code. The callback receives a `CommandContext` as its first argument. Declare parameter types so the console can validate and convert user input.

```python
def set_coins(context, amount):
    context.game.player.coins = amount
    return f"Coins set to {amount}"

game.console.register(
    "game.coins",
    set_coins,
    "Set the player's coins",
    {"amount": int},
    category="cheat",
    aliases=("coins",),
    resource="command@game::coins",
)
```

After registration, run either command form in the console:

```text
game.coins 250
command@game::coins 250
```

The Python callback must be registered before a JSON command definition that references it is loaded. JSON command definitions provide metadata and Resource String references; they do not contain Python code. Do not expose unrestricted Python evaluation in shipped games.
