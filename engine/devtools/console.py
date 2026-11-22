import ast
import shlex
from dataclasses import dataclass
from typing import Any, Callable

import pygame as pg


@dataclass
class CommandContext:
    game: Any
    console: "DeveloperConsole"
    selected: Any = None
    selected_name: str | None = None


@dataclass
class Command:
    name: str
    callback: Callable
    description: str = ""
    parameters: dict | None = None
    category: str = "custom"
    aliases: tuple[str, ...] = ()
    resource: str | None = None
    enabled: bool = True


class DeveloperConsole:
    def __init__(self, game, toggle_key=None, max_lines=120):
        self.game = game
        self.toggle_key = pg.K_F2 if toggle_key is None else toggle_key
        self.toggle_keys = {self.toggle_key}
        self.visible = False
        self.input = ""
        self.history: list[str] = []
        self.history_index = 0
        self.lines: list[tuple[str, tuple[int, int, int]]] = []
        self.max_lines = max_lines
        self.commands: dict[str, Command] = {}
        self.aliases: dict[str, str] = {}
        self.enabled_categories: set[str] | None = None
        self.resource_manager = getattr(game, "resource_string_manager", None)
        self.selected = None
        self.selected_name = None
        self.font = pg.font.Font(None, 20)
        self.small_font = pg.font.Font(None, 17)
        self.register_builtins()
        self.write("PyKaizers developer console. Type 'help' for commands.", (110, 205, 220))

    def write(self, message, color=(220, 225, 235)):
        for line in str(message).splitlines() or [""]:
            self.lines.append((line, color))
        self.lines = self.lines[-self.max_lines:]

    def register(self, name, callback, description="", parameters=None, *, category="custom", aliases=(), resource=None, enabled=True):
        key = str(name).strip().lower()
        if not key or any(ch.isspace() for ch in key):
            raise ValueError("Command names must be non-empty and contain no spaces")
        if key in self.commands or key in self.aliases:
            raise KeyError(f"Command name or alias already registered: {key}")
        if not callable(callback):
            raise TypeError("Command callback must be callable")
        command = Command(key, callback, description, parameters or {}, category,
                          tuple(aliases), resource, bool(enabled))
        normalized_aliases = [str(alias).strip().lower() for alias in command.aliases]
        if any(not alias or any(ch.isspace() for ch in alias) or alias in self.commands
               or alias in self.aliases or alias == key for alias in normalized_aliases):
            raise ValueError("Command aliases must be unique, non-empty names without spaces")
        self.commands[key] = command
        for alias_key in normalized_aliases:
            self.aliases[alias_key] = key
        if resource and self.resource_manager is not None:
            self.resource_manager.register(resource, callback, replace=True)
        return callback

    def set_category_enabled(self, category, enabled=True):
        if self.enabled_categories is None:
            self.enabled_categories = {item.category for item in self.commands.values()}
        if enabled:
            self.enabled_categories.add(str(category))
        else:
            self.enabled_categories.discard(str(category))

    def unregister(self, name):
        key = str(name).lower()
        command = self.commands.pop(key, None)
        if command:
            for alias in command.aliases:
                self.aliases.pop(alias.lower(), None)
            return True
        return False

    def command(self, name, description="", parameters=None, **metadata):
        def decorator(callback):
            self.register(name, callback, description, parameters, **metadata)
            return callback
        return decorator

    def handle_event(self, event):
        if event.type == pg.KEYDOWN and event.key in self.toggle_keys:
            self.visible = not self.visible
            if self.visible:
                pg.key.start_text_input()
            else:
                pg.key.stop_text_input()
            return True
        if not self.visible:
            return False
        if event.type == pg.TEXTINPUT:
            self.input += event.text
            return True
        if event.type != pg.KEYDOWN:
            return True
        if event.key == pg.K_ESCAPE:
            self.visible = False
            pg.key.stop_text_input()
        elif event.key == pg.K_RETURN:
            command_line = self.input.strip()
            if command_line:
                self.history.append(command_line)
                self.history_index = len(self.history)
                self.write("> " + command_line, (120, 220, 170))
                self.execute(command_line)
            self.input = ""
        elif event.key == pg.K_BACKSPACE:
            self.input = self.input[:-1]
        elif event.key == pg.K_UP and self.history:
            self.history_index = max(0, self.history_index - 1)
            self.input = self.history[self.history_index]
        elif event.key == pg.K_DOWN and self.history:
            self.history_index = min(len(self.history), self.history_index + 1)
            self.input = self.history[self.history_index] if self.history_index < len(self.history) else ""
        elif event.key == pg.K_TAB:
            prefix = self.input.split()[-1].lower() if self.input else ""
            matches = sorted(n for n in self.commands if n.startswith(prefix))
            if len(matches) == 1:
                self.input = (self.input[:len(self.input)-len(prefix)] if prefix else self.input) + matches[0] + " "
            elif matches:
                self.write("  ".join(matches), (150, 175, 205))
        return True

    def execute(self, command_line):
        try:
            tokens = shlex.split(command_line)
            if not tokens:
                return
            name = tokens.pop(0).lower()
            if name.startswith("command@"):
                callback = self.resource_manager.resolve(name) if self.resource_manager else None
                command = next((item for item in self.commands.values()
                                if item.callback is callback and callback is not None), None)
                if command is None:
                    raise ValueError(f"Command resource is not registered: {name}")
            else:
                name = self.aliases.get(name, name)
                command = self.commands.get(name)
                if command is None:
                    raise ValueError(f"Unknown command '{name}'. Type 'help'.")
            if not command.enabled or (self.enabled_categories is not None and command.category not in self.enabled_categories):
                raise PermissionError(f"Command category '{command.category}' is disabled")
            kwargs = self._parse_arguments(tokens, command.parameters or {})
            context = CommandContext(self.game, self, self.selected, self.selected_name)
            result = command.callback(context, **kwargs)
            if result is not None:
                self.write(result)
        except Exception as exc:
            self.write(f"{type(exc).__name__}: {exc}", (255, 125, 125))

    def _parse_arguments(self, tokens, schema):
        positional, named = [], {}
        for token in tokens:
            if "=" in token:
                key, value = token.split("=", 1)
                named[key.lstrip("-")] = value
            else:
                positional.append(token)
        result = {}
        specs = list(schema.items())
        for index, (key, spec) in enumerate(specs):
            spec = spec if isinstance(spec, dict) else {"type": spec}
            if key in named:
                raw = named.pop(key)
            elif index < len(positional):
                raw = positional[index]
            elif "default" in spec:
                result[key] = spec["default"]
                continue
            elif spec.get("required", True):
                raise ValueError(f"Missing argument '{key}'")
            else:
                continue
            result[key] = self._convert(raw, spec.get("type", str))
        if named:
            raise ValueError("Unknown argument(s): " + ", ".join(named))
        if len(positional) > len(specs):
            raise ValueError("Too many positional arguments")
        return result

    @staticmethod
    def _convert(value, kind):
        if kind is bool:
            lowered = value.lower()
            if lowered in ("true", "1", "yes", "on"): return True
            if lowered in ("false", "0", "no", "off"): return False
            raise ValueError(f"Expected true/false, got '{value}'")
        if kind in (int, float, str): return kind(value)
        if callable(kind): return kind(value)
        raise TypeError(f"Unsupported argument type: {kind}")

    def draw(self, target):
        if not self.visible:
            return
        width, height = target.get_size()
        panel_h = min(height - 12, max(145, int(height * 0.58)))
        panel = pg.Surface((width - 16, panel_h), pg.SRCALPHA)
        panel.fill((5, 8, 17, 238))
        pg.draw.rect(panel, (70, 155, 180), panel.get_rect(), 1, border_radius=5)
        toggle_names = ", ".join(pg.key.name(key).upper() for key in sorted(self.toggle_keys))
        title = self.font.render(
            f"PYKAIZERS CONSOLE  |  {toggle_names} to close  |  TAB autocomplete",
            True, (100, 220, 225)
        )
        panel.blit(title, (9, 7))
        visible_count = max(1, (panel_h - 55) // 17)
        for index, (line, color) in enumerate(self.lines[-visible_count:]):
            panel.blit(self.small_font.render(line[:150], True, color), (10, 29 + index * 17))
        pg.draw.line(panel, (55, 85, 105), (8, panel_h - 25), (width - 32, panel_h - 25))
        prompt = self.font.render("> " + self.input + "_", True, (235, 240, 245))
        panel.blit(prompt, (10, panel_h - 22))
        target.blit(panel, (8, 8))

    def register_builtins(self):
        self.register("help", self._help, "List commands or describe one", {"command": {"type": str, "required": False}}, category="engine", aliases=("?",), resource="command@pyk::help")
        self.register("clear", lambda c: c.console.lines.clear(), "Clear console output", category="engine", resource="command@pyk::clear")
        self.register("echo", lambda c, text="": text, "Print text", {"text": {"type": str, "required": False, "default": ""}}, category="engine")
        self.register("print", lambda c, text="": text, "Print text", {"text": {"type": str, "required": False, "default": ""}}, category="engine")
        self.register("info", self._info, "Show engine runtime information", category="engine")
        self.register("find", self._find, "Find a registered object or resource", {"query": str}, category="debug")
        self.register("debug", self._debug, "Toggle runtime debug mode", {"enabled": {"type": bool, "required": False, "default": True}}, category="debug", resource="command@pyk::debug")
        self.register("objects", self._objects, "List registered update/render objects")
        self.register("select", self._select, "Select object by registry name", {"name": str})
        self.register("get", self._get, "Read a public attribute path", {"path": str})
        self.register("inspect", self._get, "Inspect a public attribute path", {"path": str})
        self.register("set", self._set, "Set a public attribute path", {"path": str, "value": str})
        self.register("signal", self._signal, "Emit a signal", {"name": str, "payload": {"type": str, "required": False, "default": "{}"}})
        self.register("sound", self._sound, "Play/stop sound", {"action": {"type": str, "default": "play", "required": False}, "source": {"type": str, "required": False, "default": ""}})
        texture_schema = {"resource": str, "x": {"type": int, "default": 10, "required": False}, "y": {"type": int, "default": 10, "required": False}, "name": {"type": str, "default": "console.texture", "required": False}}
        self.register("texture", self._texture, "Load and render a texture", texture_schema)
        self.register("render", self._texture, "Load and render a texture", texture_schema)
        self.register("render_remove", self._render_remove, "Remove a rendered image", {"name": str})
        self.register("fps", lambda c: f"FPS: {c.game.clock.get_fps():.1f} | dt: {c.game.prev_time:.6f}", "Show timing information")

    def _find(self, context, query):
        registry = getattr(context.game, "object_registry", None)
        rows = [key for key, _ in registry.items() if query.lower() in key.lower()] if registry else []
        manager = getattr(context.game, "resource_string_manager", None)
        rows += [key for key, _ in manager.items() if query.lower() in key.lower()] if manager else []
        return "\n".join(sorted(set(rows))) or "No matching objects or resources."

    def _debug(self, context, enabled=True):
        context.game.debug_enabled = bool(enabled)
        return f"Debug mode: {'on' if context.game.debug_enabled else 'off'}"

    def load_definitions(self, path):
        import json
        from pathlib import Path
        with Path(path).open("r", encoding="utf-8") as file:
            data = json.load(file)
        loaded = 0
        for item in data.get("commands", []):
            name = item.get("name")
            resource = item.get("resource")
            callback = self.resource_manager.resolve(resource) if resource and self.resource_manager else None
            if name and callback and name not in self.commands:
                self.register(name, callback, item.get("description", ""),
                              category=item.get("category", "custom"),
                              aliases=item.get("aliases", ()), resource=resource,
                              enabled=item.get("enabled", True))
                loaded += 1
        return loaded

    def _help(self, context, command=None):
        if command:
            item = self.commands.get(command.lower())
            if not item: raise ValueError(f"Unknown command '{command}'")
            params = " ".join(f"{key}={getattr(spec, '__name__', spec.get('type', str).__name__) if isinstance(spec, dict) else spec.__name__}" for key, spec in (item.parameters or {}).items())
            return f"{item.name} {params}\n{item.description}"
        return "Commands:\n" + "\n".join(f"{n} [{c.category}] — {c.description}" for n, c in sorted(self.commands.items()) if c.enabled)

    def _info(self, c):
        return f"Game={type(c.game).__name__} | time={c.game.time:.1f} ms | update_objects={len(c.game.updater.objects.objects)} | render_images={len(c.game.renderer.images)} | mixer={'ready' if pg.mixer.get_init() else 'offline'}"

    def _objects(self, c):
        rows = ["Registered objects:"] + [f"  {key}: {type(value).__name__}" for key, value in c.game.object_registry.items()]
        rows += ["Updater:"] + [f"  {x.name}: {type(x.object).__name__}" for x in c.game.updater.objects.objects]
        rows += ["Renderer:"] + [f"  {x.name}: {tuple(x.image.get_size()) if x.image else None}" for x in c.game.renderer.images]
        return "\n".join(rows)

    def _select(self, c, name):
        registered = c.game.object_registry.get(name)
        if registered is not None:
            self.selected, self.selected_name = registered, name
            return f"Selected {name} ({type(registered).__name__})"
        for item in c.game.updater.objects.objects:
            if item.name == name:
                self.selected, self.selected_name = item.object, name
                return f"Selected {name} ({type(item.object).__name__})"
        raise ValueError(f"Updater object not found: {name}")

    @staticmethod
    def _resolve(root, path):
        value = root
        for part in path.split("."):
            if not part or part.startswith("_"):
                raise ValueError("Private/empty attribute paths are not allowed")
            if isinstance(value, dict): value = value[part]
            elif part.isdigit() and isinstance(value, (list, tuple)): value = value[int(part)]
            else: value = getattr(value, part)
        return value

    @staticmethod
    def _parent(root, path):
        parts = path.split(".")
        if not parts or any(not part for part in parts): raise ValueError("Invalid attribute path")
        parent = root if len(parts) == 1 else DeveloperConsole._resolve(root, ".".join(parts[:-1]))
        key = parts[-1]
        if key.startswith("_"): raise ValueError("Private attributes cannot be changed")
        return parent, key

    def _get(self, c, path):
        if "@" in path and getattr(c.game, "resource_string_manager", None):
            value = c.game.resource_string_manager.resolve(path)
            if value is None:
                raise KeyError(f"Unresolved Resource String: {path}")
            return repr(value)
        root = c.selected if path.startswith("selected.") else c.game
        clean = path[9:] if path.startswith("selected.") else path
        value = self._resolve(root, clean)
        return repr(value)

    def _set(self, c, path, value):
        root = c.selected if path.startswith("selected.") else c.game
        clean = path[9:] if path.startswith("selected.") else path
        parent, key = self._parent(root, clean)
        old = parent[int(key)] if isinstance(parent, list) and key.isdigit() else parent[key] if isinstance(parent, dict) else getattr(parent, key)
        parsed = ast.literal_eval(value) if value[:1] in "([{\"'" or value in ("True", "False", "None") else value
        if isinstance(old, bool): parsed = self._convert(str(parsed), bool)
        elif isinstance(old, int) and not isinstance(old, bool): parsed = int(parsed)
        elif isinstance(old, float): parsed = float(parsed)
        elif isinstance(old, str): parsed = str(parsed)
        if isinstance(parent, dict): parent[key] = parsed
        elif isinstance(parent, list) and key.isdigit(): parent[int(key)] = parsed
        else: setattr(parent, key, parsed)
        return f"{path}: {old!r} -> {parsed!r}"

    def _signal(self, c, name, payload="{}"):
        data = ast.literal_eval(payload)
        if not isinstance(data, dict): raise ValueError("Signal payload must be a dictionary")
        from engine.signalbus import signalbus
        signalbus.emit(name, data)
        return f"Signal queued: {name} {data!r}"

    def _sound(self, c, action="play", source=""):
        if action == "stop": c.game.sound_handler.stop_all(); return "All sounds stopped"
        if not source: raise ValueError("Provide an audio file path or resource")
        c.game.sound_handler.play(source)
        return f"Playing: {source}"

    def _texture(self, c, resource, x=10, y=10, name="console.texture"):
        image = c.game.texture_handler.get(resource)
        c.game.renderer.add_image(type("ConsoleImage", (), {"image": image, "name": name, "priority": 10000, "position": (x, y)})())
        return f"Texture rendered as '{name}' ({image.get_width()}x{image.get_height()})"

    def _render_remove(self, c, name):
        before = len(c.game.renderer.images)
        c.game.renderer.remove_image(type("RemoveContext", (), {"name": name})())
        return f"Removed {before - len(c.game.renderer.images)} render image(s): {name}"

    def _render_move(self, c, name, x, y):
        for item in c.game.renderer.images:
            if item.name == name:
                item.position = (x, y)
                return f"Moved {name} to ({x}, {y})"
        raise ValueError(f"Render image not found: {name}")

    def _texture_set(self, c, attribute, resource):
        if c.selected is None:
            raise ValueError("Select an updater object first")
        image = c.game.texture_handler.get(resource)
        parent, key = self._parent(c.selected, attribute)
        if isinstance(parent, dict): parent[key] = image
        elif isinstance(parent, list) and key.isdigit(): parent[int(key)] = image
        else: setattr(parent, key, image)
        return f"Assigned texture {resource} to {c.selected_name}.{attribute}"

    def _music(self, c, action, source=""):
        handler = c.game.sound_handler
        if action == "play":
            if not source: raise ValueError("music play requires a source path")
            handler.play_music(source)
        elif action == "stop": handler.stop_music()
        elif action == "pause": handler.pause_music()
        elif action == "resume": handler.resume_music()
        else: raise ValueError("action must be play, stop, pause, or resume")
        return f"Music action: {action}"

    def _volume(self, c, channel, value):
        if channel == "music": c.game.sound_handler.set_music_volume(value)
        elif channel in ("sfx", "sound"): c.game.sound_handler.set_sound_volume(value)
        else: raise ValueError("channel must be music or sfx")
        return f"{channel} volume set to {max(0.0, min(1.0, value)):.2f}"
