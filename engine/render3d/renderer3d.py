"""OpenGL renderer for 3D mode (render_mode = "3d").

Frame:  3D scene -> low-resolution framebuffer -> post pass (dither / palette) -> window
        -> 2D layer (HUD surface, then console) alpha-blended on top.
Requires: numpy, moderngl, pygame (with an OPENGL display, see game/main/display).
"""
import numpy as np
import pygame as pg
import moderngl
#============================================================#
from engine.configs import configs
from engine.utils.log import printlog
#------------------------------------------------------------#
from engine.handlers.mesh import MeshHandler
from engine.handlers.shader import ShaderHandler
#------------------------------------------------------------#
from engine.render3d import math3d as m3
from engine.render3d.debug import DebugDraw
from engine.render3d.material import Material, DEFAULT_MATERIAL
from engine.render3d.mesh import MeshData, VERTEX_FORMAT, VERTEX_ATTRIBUTES
from engine.render3d.scene import Scene3D, Fog
from engine.render3d.textures import ImageData
#------------------------------------------------------------#
from game.main.renderer import Renderer
from game.main.renderer.images import draw_images
#============================================================#
MAX_POINT_LIGHTS = 4
MAX_PALETTE = 64
#============================================================#
def _set(program, name:str, value):
    # Uniforms the GLSL compiler optimized away raise KeyError: ignore them.
    try:
        program[name].value = value
    except KeyError:
        pass
#----------------------------------------------------------------#
def _write(program, name:str, data:bytes):
    try:
        program[name].write(data)
    except KeyError:
        pass
#----------------------------------------------------------------#
def _f4(array) -> bytes:
    return np.ascontiguousarray(array, dtype=np.float32).tobytes()
#============================================================#
class Renderer3D(Renderer):
    #============================================================#
    def __init__(self, display, resource_manager):
        #------------------------------------------------------------#
        super().__init__()                     # 2D image list + RENDER_ADD_IMG / REMOVE signals (HUD layer)
        self.display = display
        self.resource_manager = resource_manager
        self.game = None
        self.texture_handler = None
        #------------------------------------------------------------#
        self.ctx = moderngl.create_context()
        self.window_size:tuple = tuple(display.screen.get_size())
        self.shader_handler = ShaderHandler(self.ctx, resource_manager)
        self.mesh_handler = MeshHandler(resource_manager)
        #------------------------------------------------------------#
        self.scene:Scene3D|None = None
        self.debug = DebugDraw()
        self.wireframe:bool = False
        self.show_grid:bool = False
        self.stats:dict = {}
        #------------------------------------------------------------#
        self._gpu_meshes:dict = {}
        self._gl_textures:dict = {}
        self._vaos:dict = {}
        self._palette_spec = configs.render3d.post.palette
        self._palette:np.ndarray|None = None
        self._palette_dirty:bool = True
        self._auto_update_name:str|None = None
        #------------------------------------------------------------#
        self._create_targets()
        self._fullscreen = self.ctx.buffer(_f4([-1, -1, 3, -1, -1, 3]))
        self._debug_vbo = self.ctx.buffer(reserve=DebugDraw.MAX_LINES * 2 * 6 * 4)
        self._hud_texture = None
        self._ui_texture = None
        #------------------------------------------------------------#
        printlog.success(f"3D renderer ready: {self.ctx.info.get('GL_RENDERER', 'OpenGL')} | internal {self.internal_size[0]}x{self.internal_size[1]}")
    #============================================================#
    # setup
    #============================================================#
    @property
    def internal_size(self) -> tuple:
        return self._internal_size
    #----------------------------------------------------------------#
    def _compute_internal_size(self) -> tuple:
        resolution = configs.render3d.resolution or configs.game.base_window_size
        scale = float(configs.render3d.render_scale or 1.0)
        return max(1, int(resolution[0] * scale)), max(1, int(resolution[1] * scale))
    #----------------------------------------------------------------#
    def _create_targets(self):
        #------------------------------------------------------------#
        self._internal_size = self._compute_internal_size()
        for name in ("scene_fbo", "scene_texture", "scene_depth"):
            old = getattr(self, name, None)
            if old is not None:
                old.release()
        self.scene_texture = self.ctx.texture(self._internal_size, 4)
        self.scene_texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.scene_texture.repeat_x = self.scene_texture.repeat_y = False
        self.scene_depth = self.ctx.depth_renderbuffer(self._internal_size)
        self.scene_fbo = self.ctx.framebuffer(color_attachments=[self.scene_texture], depth_attachment=self.scene_depth)
    #----------------------------------------------------------------#
    def set_resolution(self, width:int, height:int, scale:float=1.0):
        configs.render3d.resolution = [int(width), int(height)]
        configs.render3d.render_scale = scale
        self._create_targets()
    #----------------------------------------------------------------#
    def attach(self, game):
        #------------------------------------------------------------#
        # Called by Game once every handler exists.
        self.game = game
        self.texture_handler = game.texture_handler
        for name, value in (("object@pyk::mesh_handler", self.mesh_handler), ("object@pyk::shader_handler", self.shader_handler)):
            self.resource_manager.register(name, value, replace=True)
        self._register_commands(game.console)
    #----------------------------------------------------------------#
    def set_scene(self, scene:Scene3D|None, auto_update:bool=True):
        #------------------------------------------------------------#
        # The active scene. With auto_update the Updater calls scene.update(dt) every frame.
        updater = getattr(self.game, "updater", None)
        if updater is not None and self._auto_update_name:
            updater.remove_object(type("Ctx", (), {"name": self._auto_update_name})())
            self._auto_update_name = None
        self.scene = scene
        if scene is not None:
            self.resource_manager.register("object@pyk::scene3d", scene, replace=True)
            if auto_update and updater is not None:
                from engine.utils.dict_to_class import dict_to_class
                self._auto_update_name = f"scene3d.{scene.name}"
                updater.add_object(dict_to_class({"object": scene, "name": self._auto_update_name, "order": 50}))
    #============================================================#
    # frame
    #============================================================#
    def draw(self, main_surface:pg.Surface, display:pg.Surface, delta_time:float):
        #------------------------------------------------------------#
        # 2D layer (HUD): everything added with add_image / Demo.canvas, on a transparent surface.
        main_surface.fill((0, 0, 0, 0))
        draw_images(self.images, main_surface)
        #------------------------------------------------------------#
        self.stats = {"nodes": 0, "drawn": 0, "culled": 0, "draw_calls": 0, "triangles": 0}
        self._render_scene()
        #------------------------------------------------------------#
        console = getattr(self, "console", None)
        console_open = console is not None and console.visible
        if console_open:
            display.fill((0, 0, 0, 0))
            console.draw(display)
        self._composite(main_surface, display, console_open)
    #============================================================#
    # 3D pass
    #============================================================#
    def _render_scene(self):
        #------------------------------------------------------------#
        ctx, cfg = self.ctx, configs.render3d
        scene = self.scene
        self.scene_fbo.use()
        ctx.viewport = (0, 0, *self._internal_size)
        clear = (scene.clear_color if scene is not None and scene.clear_color is not None else cfg.clear_color)
        self.scene_fbo.clear(float(clear[0]), float(clear[1]), float(clear[2]), 1.0, depth=1.0)
        #------------------------------------------------------------#
        if scene is None:
            self.debug.consume()
            return
        #------------------------------------------------------------#
        aspect = self._internal_size[0] / self._internal_size[1]
        camera = scene.camera
        view_proj = camera.view_projection(aspect)
        planes = m3.frustum_planes(view_proj)
        camera_position = camera.position
        #------------------------------------------------------------#
        ctx.enable(moderngl.DEPTH_TEST)
        self._set_cull(bool(cfg.cull_face))
        ctx.wireframe = self.wireframe
        #------------------------------------------------------------#
        opaque, transparent = [], []
        for node in scene.renderables():
            self.stats["nodes"] += 1
            mesh = self.mesh_handler.get(node.mesh)
            if mesh.triangle_count == 0:
                continue
            material = node.material or mesh.default_material or DEFAULT_MATERIAL
            world = node.transform.world_matrix()
            local_center, radius = mesh.bounding_sphere()
            center = m3.transform_point(world, local_center)                  # world-space center of the mesh
            if cfg.frustum_culling and not m3.sphere_in_frustum(planes, center, radius * m3.max_scale(world)):
                self.stats["culled"] += 1
                continue
            item = (node, mesh, material, world, center)
            (transparent if material.transparent else opaque).append(item)
        #------------------------------------------------------------#
        opaque.sort(key=lambda it: (it[2].shader, id(it[2]), id(it[1])))
        transparent.sort(key=lambda it: -float(np.sum((it[4] - camera_position) ** 2)))
        #------------------------------------------------------------#
        frame = _FrameState(self, scene, camera_position, view_proj)
        for item in opaque:
            self._draw_item(frame, *item)
        if transparent:
            ctx.enable(moderngl.BLEND)
            ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
            self.scene_fbo.depth_mask = False
            for item in transparent:
                self._draw_item(frame, *item)
            self.scene_fbo.depth_mask = True
            ctx.disable(moderngl.BLEND)
        #------------------------------------------------------------#
        ctx.wireframe = False
        self._draw_debug(view_proj)
    #----------------------------------------------------------------#
    def _set_cull(self, enabled:bool):
        if enabled:
            self.ctx.enable(moderngl.CULL_FACE)
        else:
            self.ctx.disable(moderngl.CULL_FACE)
    #----------------------------------------------------------------#
    def _draw_item(self, frame:"_FrameState", node, mesh:MeshData, material:Material, world:np.ndarray, center:np.ndarray):
        #------------------------------------------------------------#
        program = frame.program(material.shader)
        #------------------------------------------------------------#
        if frame.last_material is not material or frame.last_shader != material.shader:
            texture = self._gl_texture(material)
            _set(program, "u_has_tex", 1 if texture is not None else 0)
            if texture is not None:
                texture.use(0)
                _set(program, "u_tex", 0)
            _set(program, "u_color", tuple(float(c) for c in material.color))
            _set(program, "u_uv_scale", tuple(material.uv_scale))
            _set(program, "u_uv_offset", tuple(material.uv_offset))
            _set(program, "u_unlit", 1 if material.unlit else 0)
            _set(program, "u_alpha_cutoff", float(material.alpha_cutoff))
            self._set_cull(bool(configs.render3d.cull_face) and not material.double_sided)
            frame.last_material, frame.last_shader = material, material.shader
        #------------------------------------------------------------#
        _write(program, "u_model", m3.to_gl(world))
        _write(program, "u_normal_mat", _f4(m3.normal_matrix(world).T))
        if len(frame.scene.point_lights) > MAX_POINT_LIGHTS:
            frame.write_lights(program, center)          # the nearest 4 lights to the MESH center
        #------------------------------------------------------------#
        self._vao(mesh, material.shader, program).render(moderngl.TRIANGLES)
        self.stats["drawn"] += 1
        self.stats["draw_calls"] += 1
        self.stats["triangles"] += mesh.triangle_count
    #----------------------------------------------------------------#
    def _draw_debug(self, view_proj:np.ndarray):
        #------------------------------------------------------------#
        if self.show_grid:
            self.debug.grid(10, 1.0)
            self.debug.axes((0, 0.01, 0), 2.0)
        data = self.debug.consume()
        if len(data) == 0:
            return
        program = self.shader_handler.get("debug")
        _write(program, "u_view_proj", m3.to_gl(view_proj))
        self._debug_vbo.write(_f4(data))
        key = ("debug", self.shader_handler.serial("debug"))
        vao = self._vaos.get(key)
        if vao is None:
            vao = self._vaos[key] = self.ctx.vertex_array(program, [(self._debug_vbo, "3f 3f", "in_position", "in_color")])
        vao.render(moderngl.LINES, vertices=len(data))
    #============================================================#
    # GPU resources
    #============================================================#
    def _vao(self, mesh:MeshData, shader:str, program):
        #------------------------------------------------------------#
        entry = self._gpu_meshes.get(id(mesh))
        if entry is not None and (entry["mesh"] is not mesh or entry["version"] != mesh.version):
            self.release_mesh(mesh) if entry["mesh"] is mesh else None
            entry = None
        if entry is None:
            entry = {"mesh": mesh, "version": mesh.version, "vaos": {},
                     "vbo": self.ctx.buffer(mesh.vertex_data()), "ibo": self.ctx.buffer(mesh.index_data())}
            self._gpu_meshes[id(mesh)] = entry
        #------------------------------------------------------------#
        key = (shader, self.shader_handler.serial(shader))
        vao = entry["vaos"].get(key)
        if vao is None:
            vao = self.ctx.vertex_array(program, [(entry["vbo"], VERTEX_FORMAT, *VERTEX_ATTRIBUTES)], entry["ibo"],
                                        index_element_size=4, skip_errors=True)
            entry["vaos"][key] = vao
        return vao
    #----------------------------------------------------------------#
    def release_mesh(self, mesh:MeshData):
        # Frees the GPU copy of a mesh (it is re-uploaded if drawn again).
        entry = self._gpu_meshes.pop(id(mesh), None)
        if entry is None:
            return
        for vao in entry["vaos"].values():
            vao.release()
        entry["vbo"].release()
        entry["ibo"].release()
    #----------------------------------------------------------------#
    def _gl_texture(self, material:Material):
        #------------------------------------------------------------#
        source = material.texture
        if source is None:
            return None
        if isinstance(source, str):
            if self.texture_handler is None:
                return None
            holder = self.texture_handler.get(source, material.texture_params or None)   # pygame Surface (cached by the handler)
        else:
            holder = source                                                              # ImageData
        key = (id(holder), material.filter)
        entry = self._gl_textures.get(key)
        if entry is None or entry[0] is not holder:
            image = holder if isinstance(holder, ImageData) else ImageData.from_surface(holder)
            texture = self.ctx.texture((image.width, image.height), 4, image.gl_bytes())
            mode = moderngl.LINEAR if material.filter == "linear" else moderngl.NEAREST
            texture.filter = (mode, mode)
            entry = self._gl_textures[key] = (holder, texture)
        return entry[1]
    #----------------------------------------------------------------#
    def upload_image(self, image:ImageData, linear:bool=False):
        # Explicit upload of procedural pixels (returns the moderngl texture).
        return self._gl_texture(Material(texture=image, filter="linear" if linear else "nearest"))
    #============================================================#
    # post + 2D layer
    #============================================================#
    def set_palette(self, spec):
        # None | color-map palette name ("gray") | list of (r, g, b) colors (0..255)
        self._palette_spec = spec
        configs.render3d.post.palette = spec if isinstance(spec, (str, type(None))) else configs.render3d.post.palette
        self._palette_dirty = True
    #----------------------------------------------------------------#
    def _resolve_palette(self):
        #------------------------------------------------------------#
        spec, colors = self._palette_spec, []
        if isinstance(spec, str):
            color_map = getattr(self.texture_handler, "color_map", None)
            colors = color_map.colors(spec) if color_map is not None else []
            if not colors:
                printlog.error(f"palette {spec!r} not found in the color map")
        elif spec:
            colors = list(spec)
        unique = []
        for color in colors:
            rgb = tuple(int(c) for c in color[:3])
            if rgb not in unique:
                unique.append(rgb)
        unique = unique[:MAX_PALETTE]
        padded = np.zeros((MAX_PALETTE, 3), np.float32)
        if unique:
            padded[:len(unique)] = np.array(unique, np.float32) / 255.0
        self._palette = padded
        self._palette_count = len(unique)
        self._palette_dirty = False
    #----------------------------------------------------------------#
    def _fullscreen_vao(self, name:str):
        program = self.shader_handler.get(name)
        key = (name, self.shader_handler.serial(name))
        vao = self._vaos.get(key)
        if vao is None:
            vao = self._vaos[key] = self.ctx.vertex_array(program, [(self._fullscreen, "2f", "in_pos")])
        return program, vao
    #----------------------------------------------------------------#
    def _upload_surface(self, texture, surface:pg.Surface, linear:bool):
        #------------------------------------------------------------#
        size = surface.get_size()
        if texture is None or tuple(texture.size) != tuple(size):
            if texture is not None:
                texture.release()
            texture = self.ctx.texture(size, 4)
            mode = moderngl.LINEAR if linear else moderngl.NEAREST
            texture.filter = (mode, mode)
            texture.repeat_x = texture.repeat_y = False
        convert = getattr(pg.image, "tobytes", None) or pg.image.tostring
        texture.write(convert(surface, "RGBA", True))           # flipped: OpenGL's origin is the bottom-left
        return texture
    #----------------------------------------------------------------#
    def _draw_overlay(self, texture):
        program, vao = self._fullscreen_vao("overlay")
        texture.use(0)
        _set(program, "u_tex", 0)
        vao.render(moderngl.TRIANGLES, vertices=3)
    #----------------------------------------------------------------#
    def _composite(self, main_surface:pg.Surface, overlay_surface:pg.Surface, console_open:bool):
        #------------------------------------------------------------#
        ctx, post = self.ctx, configs.render3d.post
        if self._palette_dirty:
            self._resolve_palette()
        #------------------------------------------------------------#
        ctx.screen.use()
        ctx.viewport = (0, 0, *self.window_size)
        ctx.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE | moderngl.BLEND)
        ctx.clear(0.0, 0.0, 0.0, 1.0)
        #------------------------------------------------------------#
        program, vao = self._fullscreen_vao("post")
        self.scene_texture.use(0)
        _set(program, "u_scene", 0)
        _set(program, "u_resolution", tuple(float(v) for v in self._internal_size))
        _set(program, "u_dither", float(post.dither or 0.0))
        _set(program, "u_levels", float(post.color_levels or 0))
        _set(program, "u_palette_n", int(self._palette_count))
        _write(program, "u_palette", _f4(self._palette))
        vao.render(moderngl.TRIANGLES, vertices=3)
        #------------------------------------------------------------#
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        self._hud_texture = self._upload_surface(self._hud_texture, main_surface, False)
        self._draw_overlay(self._hud_texture)
        if console_open:
            self._ui_texture = self._upload_surface(self._ui_texture, overlay_surface, True)
            self._draw_overlay(self._ui_texture)
        ctx.disable(moderngl.BLEND)
    #----------------------------------------------------------------#
    def present_surface(self, surface:pg.Surface):
        #------------------------------------------------------------#
        # Shows a window-sized pygame Surface directly (used by the intro). The caller flips the display.
        self.ctx.screen.use()
        self.ctx.viewport = (0, 0, *self.window_size)
        self.ctx.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE | moderngl.BLEND)
        self.ctx.clear(0.0, 0.0, 0.0, 1.0)
        self._ui_texture = self._upload_surface(self._ui_texture, surface, True)
        self._draw_overlay(self._ui_texture)
    #============================================================#
    # utilities
    #============================================================#
    def window_to_ndc(self, position) -> tuple:
        # window pixel (x, y), y down  ->  normalized device coordinates (-1..1, y up), e.g. for Camera3D.ray().
        w, h = self.window_size
        return (position[0] / w) * 2.0 - 1.0, 1.0 - (position[1] / h) * 2.0
    #----------------------------------------------------------------#
    def screenshot(self, path:str="screenshot_3d.png") -> str:
        #------------------------------------------------------------#
        from PIL import Image
        w, h = self._internal_size
        data = self.scene_fbo.read(components=3)
        Image.frombytes("RGB", (w, h), data).transpose(Image.FLIP_TOP_BOTTOM).save(path)
        return path
    #----------------------------------------------------------------#
    def stats_text(self) -> str:
        s = self.stats or {}
        return (f"nodes {s.get('nodes', 0)} | drawn {s.get('drawn', 0)} | culled {s.get('culled', 0)} | "
                f"draw calls {s.get('draw_calls', 0)} | triangles {s.get('triangles', 0)} | internal {self._internal_size[0]}x{self._internal_size[1]}")
    #============================================================#
    # console commands
    #============================================================#
    def _register_commands(self, console):
        #------------------------------------------------------------#
        cfg = configs.render3d
        flag = {"enabled": {"type": bool, "required": False, "default": True}}
        #------------------------------------------------------------#
        def register(name, callback, description, parameters=None):
            try:
                console.register(name, callback, description, parameters or {}, category="3d")
            except KeyError:
                pass                                           # already registered (second Game in the same process)
        #------------------------------------------------------------#
        def toggle(setter):
            def command(context, enabled=True):
                setter(enabled)
                return f"{'on' if enabled else 'off'}"
            return command
        #------------------------------------------------------------#
        register("r3d.stats", lambda c: self.stats_text(), "Show 3D renderer statistics")
        register("r3d.wireframe", toggle(lambda v: setattr(self, "wireframe", v)), "Toggle wireframe rendering", flag)
        register("r3d.grid", toggle(lambda v: setattr(self, "show_grid", v)), "Toggle the debug grid and axes", flag)
        register("r3d.debug", toggle(lambda v: setattr(self.debug, "enabled", v)), "Enable/disable debug lines", flag)
        register("r3d.cull", toggle(lambda v: setattr(cfg, "cull_face", v)), "Toggle back-face culling", flag)
        register("r3d.frustum", toggle(lambda v: setattr(cfg, "frustum_culling", v)), "Toggle frustum culling", flag)
        def ps1(enabled=True, **_):
            cfg.ps1.vertex_snap = cfg.ps1.affine_textures = bool(enabled)
        register("r3d.ps1", lambda c, enabled=True: ps1(enabled) or f"PS1 look {'on' if enabled else 'off'}", "Vertex snapping + affine textures", flag)
        def fog(c, enabled=True):
            if self.scene is not None and self.scene.fog is not None:
                self.scene.fog.enabled = enabled
            cfg.fog.enabled = enabled
            return f"fog {'on' if enabled else 'off'}"
        register("r3d.fog", fog, "Toggle fog", flag)
        def set_value(group, key, kind):
            def command(c, value):
                setattr(group, key, kind(value))
                return f"{key} = {getattr(group, key)}"
            return command
        register("r3d.dither", set_value(cfg.post, "dither", float), "Ordered dithering strength (0 = off, ~0.1 typical)", {"value": float})
        register("r3d.levels", set_value(cfg.post, "color_levels", int), "Color levels per channel (0 = off)", {"value": int})
        def palette(c, name="none"):
            self.set_palette(None if name.lower() in ("none", "off") else name)
            return f"palette = {name}"
        register("r3d.palette", palette, "Quantize to a color-map palette ('none' = off)", {"name": {"type": str, "required": False, "default": "none"}})
        def fov(c, value):
            if self.scene is not None:
                self.scene.camera.fov = value
            return f"fov = {value}"
        register("r3d.fov", fov, "Set the camera field of view (degrees)", {"value": float})
        def resolution(c, width, height):
            self.set_resolution(width, height)
            return f"internal resolution {width}x{height}"
        register("r3d.resolution", resolution, "Set the internal 3D resolution", {"width": int, "height": int})
        register("r3d.shot", lambda c, path="screenshot_3d.png": f"saved {self.screenshot(path)}", "Save the 3D image to a PNG", {"path": {"type": str, "required": False, "default": "screenshot_3d.png"}})
        register("shader.reload", lambda c, name="": "\n".join(self.shader_handler.reload(name or None)), "Recompile shaders from disk", {"name": {"type": str, "required": False, "default": ""}})
        def camera_position(c, x=None, y=None, z=None):
            if self.scene is None:
                return "no scene"
            if x is not None and y is not None and z is not None:
                self.scene.camera.transform.position = (x, y, z)
            return "camera at " + ", ".join(f"{v:.2f}" for v in self.scene.camera.position)
        register("cam.pos", camera_position, "Show or set the camera position", {k: {"type": float, "required": False} for k in "xyz"})
        register("scene.dump", lambda c: self.scene.dump() if self.scene else "no scene", "Print the scene graph")
#============================================================#
class _FrameState:
    #============================================================#
    # Per-frame uniform bookkeeping: each program receives the camera / lights / fog / PS1 settings once.
    #============================================================#
    def __init__(self, renderer:Renderer3D, scene:Scene3D, camera_position, view_proj):
        self.renderer, self.scene = renderer, scene
        self.camera_position, self.view_proj = camera_position, view_proj
        self._programs:dict = {}
        self.last_material = None
        self.last_shader = None
    #----------------------------------------------------------------#
    def program(self, name:str):
        program = self._programs.get(name)
        if program is None:
            program = self.renderer.shader_handler.get(name)
            self._programs[name] = program
            self._frame_uniforms(program)
            self.last_material = None
        elif self.last_shader != name:
            self.last_material = None
        return program
    #----------------------------------------------------------------#
    def _frame_uniforms(self, program):
        #------------------------------------------------------------#
        scene, cfg = self.scene, configs.render3d
        _write(program, "u_view_proj", m3.to_gl(self.view_proj))
        _set(program, "u_cam_pos", tuple(float(v) for v in self.camera_position))
        _set(program, "u_ambient", tuple(float(v) for v in scene.ambient))
        #------------------------------------------------------------#
        sun = scene.sun
        if sun is not None:
            _set(program, "u_sun_dir", tuple(float(v) for v in sun.unit_direction()))
            _set(program, "u_sun_color", tuple(float(c) * sun.intensity for c in sun.color))
        else:
            _set(program, "u_sun_color", (0.0, 0.0, 0.0))
        #------------------------------------------------------------#
        fog = scene.fog
        if fog is None and cfg.fog.enabled:
            fog = Fog(tuple(cfg.fog.color), float(cfg.fog.near), float(cfg.fog.far))
        on = fog is not None and fog.enabled
        _set(program, "u_fog_on", 1 if on else 0)
        if on:
            _set(program, "u_fog_color", tuple(float(c) for c in fog.color))
            _set(program, "u_fog_near", float(fog.near))
            _set(program, "u_fog_far", float(fog.far))
        #------------------------------------------------------------#
        snap = self.renderer.internal_size if cfg.ps1.vertex_snap else (0, 0)
        _set(program, "u_snap", tuple(float(v) for v in snap))
        _set(program, "u_affine", 1.0 if cfg.ps1.affine_textures else 0.0)
        #------------------------------------------------------------#
        if len(scene.point_lights) <= MAX_POINT_LIGHTS:
            self.write_lights(program, None)
    #----------------------------------------------------------------#
    def write_lights(self, program, near_point):
        #------------------------------------------------------------#
        lights = [l for l in self.scene.point_lights if l.enabled]
        if near_point is not None and len(lights) > MAX_POINT_LIGHTS:
            lights.sort(key=lambda l: float(np.sum((np.asarray(l.position, float) - near_point) ** 2)))
        lights = lights[:MAX_POINT_LIGHTS]
        positions = np.zeros((MAX_POINT_LIGHTS, 3), np.float32)
        colors = np.zeros((MAX_POINT_LIGHTS, 3), np.float32)
        ranges = np.ones(MAX_POINT_LIGHTS, np.float32)
        for i, light in enumerate(lights):
            positions[i] = light.position
            colors[i] = np.asarray(light.color, np.float32) * light.intensity
            ranges[i] = light.range
        _set(program, "u_point_count", len(lights))
        _write(program, "u_point_pos", _f4(positions))
        _write(program, "u_point_color", _f4(colors))
        _write(program, "u_point_range", _f4(ranges))
#============================================================#
