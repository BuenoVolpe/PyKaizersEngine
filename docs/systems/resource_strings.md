# Resource Strings

Resource Strings are structured identifiers. They are not arbitrary filesystem paths and do not represent executable code. The parser syntax is defined by the engine's Resource String parser.

## Examples

```text
texture@pyk::player
object@game::player
command@pyk::help
signal@pyk::player.died
config@game::controls
```

## Parse, register, and resolve

```python
reference = game.resource_string_manager.parse("object@game::player")
game.resource_string_manager.register("object@game::player", player)
player = game.resource_string_manager.require("object@game::player")
```

JSON aliases can be declared in a file using a `resources` object whose keys and string values are Resource Strings. Load the definitions with `load_definitions(path)`. Aliases are resolved on demand.

Supported type marks are configured in `assets/configs/default/engine.json`. Declaring a type mark does not automatically create a loader; it classifies an identifier for systems that implement that resource type.
