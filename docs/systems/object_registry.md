# Object registry

`ObjectRegistry` is a central lookup table for runtime objects. Identifiers are unique strings and are commonly written as Resource Strings.

```python
from engine.object_registry import ObjectRegistry

registry = ObjectRegistry()
registry.register("object@game::player", player)
player = registry.require("object@game::player")
registry.unregister("object@game::player")
```

`register(identifier, obj, replace=False)` rejects an existing identifier unless replacement is explicitly requested. `get()` returns a default value when an entry is absent; `require()` raises `KeyError`. `items()` returns a stable snapshot. Removing an entry does not destroy the referenced object.
