"""Small collision toolkit for 3D games: AABB, raycasts and a static collision world.

Not a rigid-body physics engine: it moves axis-aligned boxes through static boxes
(good for characters, tile/voxel worlds, pickups and picking). Pure numpy, no pygame.
"""
from engine.physics3d.aabb import AABB, ray_aabb
from engine.physics3d.world import CollisionWorld, MoveResult, RayHit, StaticBox
__all__ = ["AABB", "ray_aabb", "CollisionWorld", "MoveResult", "RayHit", "StaticBox"]
