from engine.signalbus import signalbus
from game.enums.signals import signals
from game.enums.signals_order import signals_order as sigorder
from game.main.updater.objects import Objects
#============================================================#
class Updater:
    #============================================================#
    def __init__(self):
        #------------------------------------------------------------#
        self.objects = Objects()
        self._add_subscription = signalbus.subscribe(signals.UPDATER_ADD_OBJECT, self.add_object, order=sigorder.ADDOBJ.FIRST)
        self._remove_subscription = signalbus.subscribe(signals.UPDATER_REMOVE_OBJECT, self.remove_object, order=sigorder.REMOVEOBJ.FIRST)
    #============================================================#
    def update(self, delta_time):
        #------------------------------------------------------------#
        signalbus.emit(signals.ENGINE_UPDATE, {"delta_time": delta_time})
        signalbus.process()
        #------------------------------------------------------------#
        for entry in self.objects.objects[:]:
            callback = getattr(entry.object, "update", None)
            if callable(callback):
                callback(delta_time)
    #============================================================#
    def add_object(self, ctxt):
        return self.objects.add_object(ctxt.object, getattr(ctxt, "name", None), getattr(ctxt, "order", None))
    #----------------------------------------------------------------#
    def remove_object(self, ctxt):
        return self.objects.remove_object(ctxt.name)
