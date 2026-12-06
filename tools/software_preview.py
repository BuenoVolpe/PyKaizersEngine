"""Tiny numpy software renderer: draws a Scene3D to a PNG WITHOUT a GPU or a window.

A developer aid (CI thumbnails, checking UVs / winding / level layout when no OpenGL is available), NOT the
engine's renderer: no fog, no post-processing, point lights and textures are approximated.

    from tools.software_preview import render
    render(scene, "preview.png", size=(480, 270))      # uses scene.camera, sun, ambient and point lights
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
#============================================================#
import numpy as np
from PIL import Image
from engine.render3d import math3d as m3
from engine.render3d.material import DEFAULT_MATERIAL
from engine.render3d.mesh import MeshData
from engine.render3d.textures import ImageData
#============================================================#
def render(scene, path=None, size=(480, 270), resolve_mesh=None, background=None):
    #------------------------------------------------------------#
    width, height = size
    color_buffer = np.zeros((height, width, 3), np.float64)
    color_buffer[:] = np.array(background if background is not None else (scene.clear_color or (0.06, 0.07, 0.1))) * 255
    depth = np.full((height, width), np.inf)
    camera = scene.camera
    view_proj = camera.view_projection(width / height)
    ys, xs = np.mgrid[0:height, 0:width]
    sun = scene.sun
    sun_direction = -sun.unit_direction() if sun else np.zeros(3)
    sun_color = np.array(sun.color) * sun.intensity if sun else np.zeros(3)
    lights = [(np.array(l.position, float), np.array(l.color) * l.intensity, l.range) for l in scene.point_lights if l.enabled]
    #------------------------------------------------------------#
    for node in scene.renderables():
        mesh = node.mesh if isinstance(node.mesh, MeshData) else (resolve_mesh(node.mesh) if resolve_mesh else None)
        if mesh is None:
            continue
        material = node.material or mesh.default_material or DEFAULT_MATERIAL
        texture = material.texture.to_array() if isinstance(material.texture, ImageData) else None
        model = node.transform.world_matrix()
        world = mesh.positions.astype(np.float64) @ model[:3, :3].T + model[:3, 3]
        normals = mesh.normals.astype(np.float64) @ m3.normal_matrix(model).T
        clip = np.column_stack([world, np.ones(len(world))]) @ view_proj.T
        triangles = mesh.indices.reshape(-1, 3)
        for a, b, c in triangles:
            w = clip[[a, b, c], 3]
            if np.any(w <= camera.near):
                continue
            ndc = clip[[a, b, c], :3] / w[:, None]
            sx, sy = (ndc[:, 0] * 0.5 + 0.5) * width, (1.0 - (ndc[:, 1] * 0.5 + 0.5)) * height
            area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
            if area >= 0 and not material.double_sided:            # clockwise on screen = back face
                continue
            x0, x1 = max(int(np.floor(sx.min())), 0), min(int(np.ceil(sx.max())) + 1, width)
            y0, y1 = max(int(np.floor(sy.min())), 0), min(int(np.ceil(sy.max())) + 1, height)
            if x0 >= x1 or y0 >= y1:
                continue
            px, py = xs[y0:y1, x0:x1] + 0.5, ys[y0:y1, x0:x1] + 0.5
            w0 = ((sx[1] - px) * (sy[2] - py) - (sx[2] - px) * (sy[1] - py)) / area
            w1 = ((sx[2] - px) * (sy[0] - py) - (sx[0] - px) * (sy[2] - py)) / area
            w2 = 1.0 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not inside.any():
                continue
            z = w0 * ndc[0, 2] + w1 * ndc[1, 2] + w2 * ndc[2, 2]
            visible = inside & (z < depth[y0:y1, x0:x1])
            if not visible.any():
                continue
            pw = np.stack([w0 / w[0], w1 / w[1], w2 / w[2]])           # perspective-correct weights
            pw = pw / pw.sum(axis=0)
            def mix(values): return sum(pw[i][..., None] * values[i] for i in range(3))
            position, normal = mix(world[[a, b, c]]), mix(normals[[a, b, c]])
            normal = normal / np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1e-9)
            uv = mix(mesh.uvs[[a, b, c]].astype(np.float64)) * np.array(material.uv_scale) + np.array(material.uv_offset)
            base = np.ones(position.shape) * np.array(material.color[:3])
            base = base * mix(mesh.colors[[a, b, c], :3].astype(np.float64))
            if texture is not None:
                th, tw = texture.shape[:2]
                tx = np.floor(uv[..., 0] * tw).astype(int) % tw
                ty = (th - 1 - np.floor(uv[..., 1] * th).astype(int) % th)
                base = base * (texture[ty, tx, :3] / 255.0)
            if material.unlit:
                lit = base
            else:
                light = np.array(scene.ambient) + np.maximum(normal @ sun_direction, 0.0)[..., None] * sun_color
                for light_position, light_color, light_range in lights:
                    to_light = light_position - position
                    distance = np.linalg.norm(to_light, axis=2, keepdims=True)
                    attenuation = np.clip(1.0 - distance / max(light_range, 1e-3), 0, 1) ** 2
                    light = light + np.maximum(np.sum(normal * to_light / np.maximum(distance, 1e-6), axis=2, keepdims=True), 0) * light_color * attenuation
                lit = base * light
            target = color_buffer[y0:y1, x0:x1]
            target[visible] = np.clip(lit[visible], 0, 1) * 255
            depth[y0:y1, x0:x1][visible] = z[visible]
    #------------------------------------------------------------#
    image = Image.fromarray(color_buffer.astype(np.uint8), "RGB")
    if path:
        image.save(path)
    return image
#============================================================#
