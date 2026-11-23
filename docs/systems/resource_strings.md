# Resource Strings

Resource Strings are structured identifiers used to name and resolve engine resources. They provide a consistent reference format for textures, sounds, objects, commands, signals, and configuration-defined aliases.

They are identifiers, not filesystem paths and not executable code.

## Common examples

```text
texture@pyk::characters.dave_sheet
sound@pyk::sfx.collect
music@pyk::music.theme
object@pyk::player
command@pyk::help
signal@pyk::player.died
config@game::controls
```

The exact resource types and separators are configurable through the engine configuration. The examples above use this repository's default conventions.

## Structure

A Resource String contains a type mark, namespace, and resource context/path separated by configured delimiters. The parser also supports structured parameters and additional segments. Consult `engine/resource_string/parser/` for the definitive grammar and validation rules.

A useful mental model is:

- **Type**: what kind of resource is being referenced (for example, `texture`).
- **Namespace**: which asset domain owns it (commonly `pyk` for engine assets and `game` for game assets).
- **Resource name**: the logical path/name within that namespace.
- **Parameters**: optional values used by systems such as the texture handler.

## Parse, register, and resolve

```python
reference = game.resource_string_manager.parse("object@pyk::player")

game.resource_string_manager.register("object@pyk::player", player)
player = game.resource_string_manager.require("object@pyk::player")
```

Important methods:

| Method | Behavior |
|---|---|
| `parse(value)` | Parse a string into a `ResourceReference`. |
| `register(identifier, value, replace=False)` | Register a concrete Python value. |
| `resolve(identifier, default=None)` | Resolve a registered value or alias; return the default when unresolved. |
| `require(identifier)` | Resolve a value or raise `KeyError` when missing. |
| `unregister(identifier)` | Remove a registered value. |
| `define(alias, target, replace=False)` | Define an alias from one Resource String to another. |
| `load_definitions(path)` | Load alias mappings from JSON. |
| `items()` | Return a snapshot of registered concrete resources. |

Resources with object-like type marks (currently `object`, `gameobject`, `system`, and `handler`) are also mirrored into the associated `ObjectRegistry`.

## JSON aliases

A definitions file can contain:

```json
{
  "resources": {
    "texture@game::hero": "texture@pyk::characters.dave_sheet",
    "sound@game::pickup": "sound@pyk::sfx.collect"
  }
}
```

Load it with:

```python
game.resource_string_manager.load_definitions("assets/configs/default/resources.json")
```

Aliases are resolved when requested. Circular aliases raise `ValueError`.

## Parameters and references

Parsing returns a `ResourceReference`. The parsed representation separates the normalized resource identifier from temporary parameters. Systems decide which parameters they understand. For example, `TextureHandler.get()` merges metadata/default parameters, parameters embedded in the Resource String, and explicit call parameters; explicit call parameters take precedence.

## Resource Type Marks

See the [Resource Type Marks reference](resource_type_marks.md) for an explanation of every default mark, which ones are actively supported, and which ones are currently reserved conventions.

## Type marks are not loaders

Adding a type mark to `assets/configs/default/engine.json` only makes that type recognizable by the identifier system. It does not automatically implement loading, validation, caching, or behavior for that type. A handler must explicitly support it.
