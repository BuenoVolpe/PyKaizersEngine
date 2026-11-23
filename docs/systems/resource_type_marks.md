# Resource Type Marks Reference

A **Resource Type Mark** is the short label placed before the type separator in a Resource String. It tells the engine (and, more importantly, the subsystem receiving the string) what kind of thing the identifier is intended to refer to.

With the default separators, the general form begins like this:

```text
<type-mark>@<namespace>::<resource-name>
```

For example:

```text
texture@pyk::characters.hero
sound@game::effects.jump
signal@pyk::player.died
object@game::player
```

The configured marks are stored in `resource_type_marks` in `assets/configs/default/engine.json`. They are configurable labels, not Python classes and not automatic feature switches. A mark can be parsed even when no subsystem currently knows how to load or use that resource.

## Complete default list

The table below documents every entry in the default `resource_type_marks` object. “Implemented use” describes what this repository actually does with the mark; it does not describe a possible future use.

| Configuration key / default mark | Intended meaning | Current implementation status |
|---|---|---|
| `signal: "signal"` | Names an event published through the Signal Bus. | **Implemented.** The Signal Bus recognizes this mark when unsubscribing by Resource String; signals are also used throughout the engine. |
| `signallistener: "signallistener"` | Names a particular subscription/listener attached to a signal. | **Implemented.** The Signal Bus generates listener identifiers with this mark and can remove a listener by its identifier. |
| `texture: "texture"` | Names an image/texture asset. | **Implemented.** `TextureHandler` resolves, loads, transforms, and caches textures, including sprite-sheet frames and variants. |
| `object: "object"` | Names a registered runtime object or engine/game object. | **Implemented.** The Resource String Manager mirrors this type into the `ObjectRegistry`. |
| `gameobject: "gameobject"` | Names a game-level object. | **Registry integration only.** It is mirrored into the `ObjectRegistry`; the engine does not provide a separate GameObject class or a full scene/entity system through this mark. |
| `command: "command"` | Identifies a developer-console command. | **Partial / metadata use.** Console commands can carry a `resource` identifier, but this mark does not itself register or execute commands. Python callbacks must still be registered with the console. |
| `config: "config"` | Intended to identify a configuration resource. | **Reserved / parseable.** The configuration system loads its JSON files through configured paths; this mark does not automatically load a config. |
| `sound: "sound"` | Names a short sound effect. | **Implemented by audio handler.** `SoundHandler` resolves sound Resource Strings and plays/caches sound effects. |
| `music: "music"` | Names background music. | **Implemented by audio handler.** Music playback is managed through Pygame's music channel. |
| `scene: "scene"` | Intended to identify a game scene or level. | **Reserved / parseable.** There is no implemented scene manager or scene-loading pipeline associated with this mark. |
| `handler: "handler"` | Names a runtime handler/service object. | **Registry integration only.** It is mirrored into the `ObjectRegistry`; the mark does not create or initialize a handler. |
| `system: "system"` | Names a runtime system/service object. | **Registry integration only.** It is mirrored into the `ObjectRegistry`; it does not imply an ECS or a formal system scheduler. |
| `input: "input"` | Intended to identify an input resource or input-related definition. | **Reserved / parseable.** The Input Manager processes Pygame events and configured controls, but does not resolve resources through this mark. |
| `variable: "variable"` | Intended to identify a variable/value resource. | **Reserved / parseable.** No general variable-resource store or resolver is implemented for this mark. |
| `function: "function"` | Intended to identify a callable/function resource. | **Reserved / parseable.** It does not resolve or execute Python functions automatically. |
| `material: "material"` | Intended to identify a material or visual surface description. | **Reserved / parseable.** There is no material system in the current 2D implementation. |
| `script: "script"` | Intended to identify a script resource. | **Reserved / parseable.** The mark does not load or execute scripts. Python code must be imported and called through normal Python mechanisms. |
| `subclass: true` | Configuration flag retained in the type-mark configuration object. | **Not a Resource Type Mark.** Its value is a boolean, not a string label. Do not write `subclass@...` expecting it to identify a resource type. |

## How the engine uses a mark

The Resource String parser separates the type, namespace, context, path, and optional parameters. It does not check that the type is listed in `resource_type_marks`, nor does it instantiate a resource based on the type. In practice, the subsystem receiving the parsed string decides what the type means.

There are currently three important groups:

1. **Subsystem-specific resource types** — `texture`, `sound`, `music`, `signal`, and `signallistener` have concrete behavior in their respective handlers/managers.
2. **Object Registry types** — `object`, `gameobject`, `system`, and `handler` are mirrored into the `ObjectRegistry` by `ResourceStringManager`.
3. **Reserved or metadata-oriented types** — `command`, `config`, `scene`, `input`, `variable`, `function`, `material`, and `script` are present in the default configuration, but do not have a complete resource-loading implementation of their own.

These groups can overlap in a project-specific extension, but adding a mark to the JSON file alone does not implement that extension.

## The special `audio` fallback

`Engine.set_essential_values()` adds `resource_type_marks.audio = "audio"` when the loaded configuration does not define an `audio` entry. This is a compatibility/default value, not an entry in the repository's default `engine.json` list above. The current audio documentation and handler use the more specific `sound` and `music` marks for Resource Strings. Prefer those specific marks in game assets.

## Object-like marks and the Object Registry

The Resource String Manager has a fixed internal set:

```python
OBJECT_TYPES = {"object", "gameobject", "system", "handler"}
```

When a Resource String uses one of these types, `register()` also registers its identifier/value in the `ObjectRegistry`. `resolve()` can fall back to that registry, and `unregister()` removes the registry entry as well. This is a storage/lookup integration only; it does not add lifecycle management, component behavior, scene membership, or inheritance.

## Adding a custom type mark

A project can add a custom string entry to `resource_type_marks` in its engine configuration:

```json
{
  "resource_type_marks": {
    "texture": "texture",
    "sound": "sound",
    "music": "music",
    "dialogue": "dialogue"
  }
}
```

Then it can write identifiers such as:

```text
dialogue@game::chapter_one.introduction
```

That makes the label available as configuration data and the string structurally parseable. It does **not** create a dialogue loader. To make the type useful, implement a subsystem that defines how identifiers of that type are validated, located, loaded, cached, and used. If the subsystem needs object-registry behavior, update the manager's object-type policy deliberately rather than assuming a custom type is mirrored automatically.

## Practical guidance

- Use `texture` for images and sprite sheets.
- Use `sound` for sound effects and `music` for background tracks.
- Use `signal` to identify an event and `signallistener` to identify a particular subscription.
- Use `object`, `gameobject`, `system`, or `handler` only when you want the identifier/value mirrored into the Object Registry.
- Treat the remaining configured labels as reserved conventions until a subsystem explicitly supports them.
- Keep the configured mark strings consistent with the code. Several systems compare the parsed type against the configured value, so changing a mark can break existing identifiers unless all affected assets and code are updated together.

## Related documentation

- [Resource Strings](resource_strings.md) — syntax, parsing, aliases, registration, and resolution.
- [Texture system](textures.md) — `texture` resources.
- [Audio system](audio.md) — `sound` and `music` resources.
- [Signal Bus](signal_bus.md) — `signal` and `signallistener` resources.
- [Object Registry](object_registry.md) — object-like type integration.
