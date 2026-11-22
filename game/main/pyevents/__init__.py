import pygame as pg

from typing import Any
#============================================================#
from engine.signalbus import signalbus
from game.enums.signals import signals
from game.enums.signals_order import signals_order
#============================================================#
from engine.utils.log import printlog
from engine.utils.dict_to_class import dict_to_class
from engine.utils.sort_list import sort_objects
#============================================================#
from game.main.pyevents.objects import Objects
from game.main.pyevents.handle_pyevents import (
    handle_KEYDOWN, handle_KEYUP, handle_MOUSEBUTTONDOWN,
    handle_MOUSEBUTTONUP, handle_MOUSEMOTION, handle_MOUSEWHEEL
)
#============================================================#
class PyEvents:
    #------------------------------------------------------------#
    def __init__(self):
        #------------------------------------------------------------#
        self.objects:Objects = Objects()
        #------------------------------------------------------------#
        signalbus.subscribe(signals.EVENT_HANDLER_ADD_OBJECT, self.add_object, order=signals_order.ADDOBJ)
        signalbus.subscribe(signals.EVENT_HANDLER_REMOVE_OBJECT, self.remove_object, order=signals_order.REMOVEOBJ)
    #============================================================#
    def quit(self, event:pg.event):
        if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_F4 and event.mod & pg.KMOD_ALT):
            return True
        return False
    #============================================================#
    def handle(self, delta_time:int|float) -> dict:
        #------------------------------------------------------------#
        events:list = pg.event.get()
        results:list = []
        #------------------------------------------------------------#
        for event in events:
            #------------------------------------------------------------#
            result = None
            #------------------------------------------------------------#
            game = getattr(self, "game", None)
            input_manager = getattr(game, "input", None)
            if input_manager is not None:
                input_manager.process_event(event)
            console = getattr(game, "console", None)
            if console is not None and console.handle_event(event):
                continue
            #------------------------------------------------------------#
            if self.quit(event):
                return {"events": events, "results": results, "quit": True}
            #------------------------------------------------------------#
            if event.type == pg.KEYDOWN:
                signalbus.emit(signals.PGEVENT_KEYDOWN, {'pyevent':event, "delta_time":delta_time})
                result:Any = handle_KEYDOWN(event)
            #------------------------------------------------------------#
            elif event.type == pg.KEYUP:
                signalbus.emit(signals.PGEVENT_KEYUP, {'pyevent':event, "delta_time":delta_time})
                result:Any = handle_KEYUP(event)
            #------------------------------------------------------------#
            elif event.type == pg.MOUSEBUTTONDOWN:
                signalbus.emit(signals.PGEVENT_MOUSEBUTTONDOWN, {'pyevent':event, "delta_time":delta_time})
                result:Any = handle_MOUSEBUTTONDOWN(event)
            #------------------------------------------------------------#
            elif event.type == pg.MOUSEBUTTONUP:
                signalbus.emit(signals.PGEVENT_MOUSEBUTTONUP, {'pyevent':event, "delta_time":delta_time})
                result:Any = handle_MOUSEBUTTONUP(event)
            #------------------------------------------------------------#
            elif event.type == pg.MOUSEMOTION:
                signalbus.emit(signals.PGEVENT_MOUSEMOTION, {'pyevent':event, "delta_time":delta_time})
                result:Any = handle_MOUSEMOTION(event)
            #------------------------------------------------------------#
            elif event.type == pg.MOUSEWHEEL:
                signalbus.emit(signals.PGEVENT_MOUSEWHEEL, {'pyevent':event, "delta_time":delta_time})
                result:Any = handle_MOUSEWHEEL(event)
            #------------------------------------------------------------#
            for entry in self.objects.objects[:]:
                obj = entry.object
                callback = getattr(obj, "pyevents", None)
                if callable(callback): callback(event)
                callback = getattr(obj, "pyevents_handler", None)
                if callable(callback): callback(event)
                callback = getattr(obj, "handle_pyevents", None)
                if callable(callback): callback(event)
            #------------------------------------------------------------#
            if result is not None:
                results.append(result)
        #==============================================#
        return {
            "events": events,
            "quit": False,
            "results": results
        }
        #----------------------------------------------#
    #============================================================#
    def add_object(self, ctxt:object):
        return self.objects.add_object(ctxt.obj, getattr(ctxt, "name", None), getattr(ctxt, "order", None))
    #==============================================#
    def remove_object(self, ctxt:object):
        return self.objects.remove_object(ctxt.name)
#============================================================#