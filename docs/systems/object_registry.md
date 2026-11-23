# Object Registry

`ObjectRegistry` is a thread-safe lookup table for Python objects. It lets systems find registered runtime objects by stable string identifiers.

It does not instantiate, update, render, own, or automatically destroy the objects it stores.

## Basic use

```python
from engine.object_registry import ObjectRegistry

registry = ObjectRegistry()
registry.register("object@game::player", player)

player = registry.require("object@game::player")
registry.unregister("object@game::player")
```

## API

| Method | Behavior |
|---|---|
| `register(identifier, obj, replace=False)` | Store an object. Reject a different object under an existing identifier unless `replace=True`. |
| `get(identifier, default=None)` | Return the object or the supplied default. |
| `require(identifier)` | Return the object or raise `KeyError`. |
| `unregister(identifier)` | Remove an entry and return whether one existed. |
| `contains(identifier)` | Check whether an identifier is registered. |
| `items()` | Return a stable tuple snapshot of entries. |
| `clear()` | Remove all entries. |
| `len(registry)` | Return the number of registered entries. |

Identifiers must be non-empty strings after trimming. `None` cannot be registered as an object.

## Resource String integration

`ResourceStringManager` uses an `ObjectRegistry` for object-like resource types, including `object`, `gameobject`, `system`, and `handler`. Registering one of these types through the manager also registers it in the associated registry.

The runtime creates its own registry and exposes important services through identifiers such as `object@pyk::game`, `object@pyk::renderer`, and `object@pyk::console`.

## Lifetime

The registry stores references. Unregistering an object removes the lookup entry but does not call a destructor or otherwise dispose of the object. The game remains responsible for object lifetime.
