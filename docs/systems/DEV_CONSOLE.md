# PyKaizers developer console

The in-game developer console is opened with **F2** by default. The key is configurable through the `engine.toggle_console` input action. Press **Esc** or the toggle key again to close it.

The console supports command history (Up/Down), Tab completion, quoted strings, positional arguments, and named arguments in the `key=value` form.

## Quick examples

```text
help
help texture
objects
find player
info
fps
```

For the full built-in command reference, see [Developer console commands](console_commands.md).

## Demo commands

The active demo registers its own commands under the `demo` namespace. For example, Arena provides `demo.reset`, `demo.score value=250`, and `demo.spawn`. Other demos provide their own reset/restart, score, and lives commands where applicable. See [the demo guide](../guides/demos.md) for the exact list.

## Safety and scope

The console does not execute arbitrary Python expressions. Game-specific operations—such as restarting a round, spawning a demo enemy, or changing a score—must be exposed through explicitly registered commands with declared argument schemas. The engine does not provide a universal scene, level, or entity API; those operations belong to each game.
