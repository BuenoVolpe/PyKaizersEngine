import math
import numpy as np
#============================================================#
def stereo_gains(listener_position, listener_right, source_position, ref_distance:float=2.0, max_distance:float=30.0) -> tuple:
    #------------------------------------------------------------#
    # (left, right) volume in 0..1 from distance (inverse-linear rolloff) and pan (dot with the listener's right).
    offset = np.asarray(source_position, np.float64) - np.asarray(listener_position, np.float64)
    distance = float(np.linalg.norm(offset))
    if distance >= max_distance:
        return 0.0, 0.0
    if distance <= ref_distance:
        volume = 1.0
    else:
        volume = 1.0 - (distance - ref_distance) / (max_distance - ref_distance)
    pan = float(np.dot(offset / distance, listener_right)) if distance > 1e-6 else 0.0   # -1 left .. +1 right
    angle = (pan + 1.0) * math.pi / 4.0                                                     # equal-power panning
    left, right = volume * math.cos(angle) * math.sqrt(2.0), volume * math.sin(angle) * math.sqrt(2.0)
    return min(1.0, left), min(1.0, right)
#============================================================#
class PositionalSound:
    #============================================================#
    # A sound that follows a world position. Call `update(camera)` every frame.
    #   sound_handler.play(...) returns a pygame Channel; we only drive its left/right volume.
    #============================================================#
    def __init__(self, sound_handler, source:str, position, loops:int=-1, volume:float=1.0, ref_distance:float=2.0, max_distance:float=30.0):
        self.position = np.asarray(position, np.float64)
        self.ref_distance, self.max_distance = ref_distance, max_distance
        self.volume = volume
        self.channel = sound_handler.play(source, loops=loops, volume=volume)
    #----------------------------------------------------------------#
    def update(self, camera):
        if self.channel is None:
            return
        left, right = stereo_gains(camera.position, camera.transform.right, self.position, self.ref_distance, self.max_distance)
        self.channel.set_volume(min(1.0, left), min(1.0, right))
    #----------------------------------------------------------------#
    def stop(self):
        if self.channel is not None:
            self.channel.stop()
            self.channel = None
#============================================================#
