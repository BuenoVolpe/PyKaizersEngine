# Getting started

## Install dependencies

From the repository root:

```bash
python -m pip install -r requirements.txt
```

## Run your first demo

```bash
python -m tests.platformer
```

Press **F2** to open the developer console. Try `help`, `objects`, or `find player`. Press **F2** or **Esc** to close it.

Default keyboard and mouse bindings are stored in `assets/configs/default/controls.json`. Each demo may provide its own `controls.json`; the `InputManager.add_file()` method merges those bindings with the defaults.

## Create a game from a demo

Copy one of the folders under `tests/`, then adapt its JSON configuration and Python scene class. The [demo guide](demos.md) explains the folder layout, assets, and available examples.
