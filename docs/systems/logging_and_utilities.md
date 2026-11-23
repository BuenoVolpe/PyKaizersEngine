# Logging and utilities

The `engine.utils` package contains small shared helpers used by the runtime and handlers. These helpers support the engine; they are not standalone game systems.

## Logging

Use the `printlog` helper from `engine.utils.log` for engine-style log messages:

```python
from engine.utils.log import printlog

printlog.info("Game initialized")
printlog.warning("Optional asset was not found")
printlog.error("Could not load level")
```

The logging module defines formatted output and severity helpers. Check its implementation for the exact available methods and formatting options.

## JSON helpers

`engine.utils.json` contains JSON reading/writing helpers used by configuration and asset systems. Prefer the engine helper where the surrounding subsystem already uses it, and use Python's `json` module for ordinary game-specific data when that is clearer.

## Other utilities

The package also includes helpers for:

- Converting dictionaries into attribute-accessible objects (`dict_to_class`).
- Sorting lists using the engine's ordering helper.
- Inspecting build/runtime origin information (`build_origin`).

These helpers do not replace validation. Validate external JSON and game data before relying on it.
