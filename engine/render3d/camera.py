import numpy as np
#============================================================#
from engine.render3d import math3d as m3
from engine.render3d.transform import Transform
#============================================================#
class Camera3D:
    #============================================================#
    def __init__(self, fov:float=70.0, near:float=0.1, far:float=300.0, position=(0, 0, 0), rotation=(0, 0, 0)):
        self.transform = Transform(position, rotation)
        self.fov = float(fov)
        self.near = float(near)
        self.far = float(far)
        self.orthographic:bool = False
        self.ortho_height:float = 10.0
    #============================================================#
    def view_matrix(self) -> np.ndarray:
        # Cameras ignore scale: the view matrix is the inverse of the rigid world transform.
        world = self.transform.world_matrix()
        rotation = world[:3, :3]
        rotation = rotation / np.maximum(np.linalg.norm(rotation, axis=0), m3.EPS)
        view = np.eye(4)
        view[:3, :3] = rotation.T
        view[:3, 3] = -rotation.T @ world[:3, 3]
        return view
    #----------------------------------------------------------------#
    def projection_matrix(self, aspect:float) -> np.ndarray:
        #------------------------------------------------------------#
        if self.orthographic:
            h = self.ortho_height / 2.0
            w = h * aspect
            return m3.orthographic(-w, w, -h, h, self.near, self.far)
        return m3.perspective(self.fov, aspect, self.near, self.far)
    #----------------------------------------------------------------#
    def view_projection(self, aspect:float) -> np.ndarray:
        return self.projection_matrix(aspect) @ self.view_matrix()
    #============================================================#
    @property
    def position(self) -> np.ndarray: return self.transform.world_position
    #----------------------------------------------------------------#
    def look_at(self, target):
        self.transform.look_at(target)
        return self
    #============================================================#
    def ray(self, ndc_x:float, ndc_y:float, aspect:float) -> tuple:
        # World-space ray (origin, direction) through a normalized-device point: x,y in [-1, 1], y up.
        #------------------------------------------------------------#
        inverse = np.linalg.inv(self.view_projection(aspect))
        near = inverse @ np.array([ndc_x, ndc_y, -1.0, 1.0])
        far = inverse @ np.array([ndc_x, ndc_y, 1.0, 1.0])
        near, far = near[:3] / near[3], far[:3] / far[3]
        return near, m3.normalize(far - near)
    #----------------------------------------------------------------#
    def project(self, point, aspect:float):
        # World point -> (ndc_x, ndc_y, depth) or None when behind the camera.
        clip = self.view_projection(aspect) @ np.append(m3.vec3(point), 1.0)
        if clip[3] <= m3.EPS:
            return None
        return clip[:3] / clip[3]
#============================================================#
