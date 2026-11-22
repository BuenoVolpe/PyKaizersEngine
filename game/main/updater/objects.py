import time
from engine.utils.sort_list import sort_objects
from engine.utils.dict_to_class import dict_to_class
#============================================================#
class Objects:
    #============================================================#
    def __init__(self):
        self.objects = []
    #============================================================#
    def add_object(self, obj, name=None, order=None):
        #------------------------------------------------------------#
        name = name or f"{obj.__class__.__name__}.{time.perf_counter_ns()}"
        if any(item.name == name for item in self.objects):
            raise ValueError(f"Updater object already registered: {name}")
        #------------------------------------------------------------#
        item = dict_to_class({"object": obj, "name": name, "order": 999 if order is None else order})
        self.objects.append(item)
        self.objects = sort_objects(self.objects)
        return name
    #============================================================#
    def remove_object(self, name):
        #------------------------------------------------------------#
        before = len(self.objects)
        self.objects = [item for item in self.objects if item.name != name]
        return len(self.objects) != before
