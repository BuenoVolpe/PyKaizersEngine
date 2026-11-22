import time
import pygame as pg
#============================================================#
from engine.utils.dict_to_class import dict_to_class
from engine.utils.sort_list import sort_objects
#============================================================#
def add_image(images_list, image:pg.Surface, name=None, priority=None, position=None):
    #------------------------------------------------------------#
    name = name or f"Surface.{time.perf_counter_ns()}"
    item = dict_to_class({
        "image": image,
        "name": name,
        "priority": 999 if priority is None else priority,
        "position": tuple(position or (0, 0))
    })
    images_list.append(item)
    return sort_objects(images_list, key="priority")
#============================================================#
def remove_image(images_list, name):
    return [item for item in images_list if item.name != name]
#============================================================#
def draw_images(images_list, display):
    #------------------------------------------------------------#
    for item in sorted(images_list or [], key=lambda x: x.priority):
        if item.image is not None:
            display.blit(item.image, item.position)
