# PyKaizersEngine Documentation

Welcome to the PyKaizersEngine documentation. This documentation describes the engine as it exists in this repository. It distinguishes implemented systems from features that are not currently provided.

## Start here

- [Project overview](../README.md)
- [Getting started](guides/getting_started.md)
- [Creating a small game](guides/creating_a_game.md)
- [Creating a larger game](guides/creating_a_larger_game.md)
- [Playable demos](guides/demos.md)

## Understand the engine

- [Architecture and frame lifecycle](architecture/overview.md)
- [Configuration system](systems/configuration.md)
- [Resource Strings](systems/resource_strings.md)
- [Resource Type Marks reference](systems/resource_type_marks.md)
- [Signal Bus](systems/signal_bus.md)
- [Object registry](systems/object_registry.md)
- [Input system](systems/input.md)
- [Texture system](systems/textures.md)
- [Audio system](systems/audio.md)
- [Asset Manifest](systems/manifest.md)
- [Developer console](systems/developer_console.md)
- [Intro handler](systems/intro_handler.md)
- [Logging and utilities](systems/logging_and_utilities.md)

## Extend the engine

- [Creating console commands](guides/creating_commands.md)
- [API overview](api/overview.md)

## Documentation conventions

Code examples use paths and APIs from this repository. Paths in examples are relative to the repository root unless explicitly stated otherwise. JSON examples are illustrative; check the matching configuration files in `assets/configs/default/` for the current defaults.

The engine is a Python/Pygame **2D engine**. The repository does not currently implement a 3D renderer, a physics engine, a scene graph, an entity-component system, or gamepad input. Do not interpret a Resource String type mark or a configuration field as proof that a complete subsystem exists.
