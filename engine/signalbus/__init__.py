from collections import deque
from engine.signalbus.listener import SignalListener
from engine.signalbus.emitter import SignalEmitter
from engine.signalbus.subscription import Subscription
#============================================================#
class SignalBus:
    #============================================================#
    def __init__(self, resource_manager=None):
        #------------------------------------------------------------#
        self.resource_manager = resource_manager
        self.listeners = {}
        self.listeners_atlas = {}
        self.queue = deque()
        #------------------------------------------------------------#
        self._subscription = Subscription(self)
        self._emitter = SignalEmitter(self)
    #============================================================#
    def set_resource_manager(self, manager):
        self.resource_manager = manager
    #----------------------------------------------------------------#
    def clear(self):
        self.listeners.clear()
        self.listeners_atlas.clear()
        self.queue.clear()
    #============================================================#
    def subscribe(self, signal, function, origin=None, order=9999, once=False, enabled=True):
        return self._subscription.subscribe(signal, function, origin, order, once, enabled)
    #----------------------------------------------------------------#
    def unsubscribe(self, item):
        return self._subscription.unsubscribe(item)
    #----------------------------------------------------------------#
    def unsubscribe_signal(self, signal):
        return self._subscription.unsubscribe_signal(signal)
    #----------------------------------------------------------------#
    def unsubscribe_string(self, string):
        return self._subscription.unsubscribe_string(string)
    #----------------------------------------------------------------#
    def unsubscribe_listener(self, listener):
        return self._subscription.unsubscribe_listener(listener)
    #============================================================#
    def emit(self, signal, ctxt=None):
        return self._emitter.emit(signal, ctxt)
    #----------------------------------------------------------------#
    def immediate_emit(self, signal, ctxt=None):
        return self._emitter.immediate_emit(signal, ctxt)
    #----------------------------------------------------------------#
    def imadiate_emit(self, signal, ctxt=None):
        return self.immediate_emit(signal, ctxt)
    #----------------------------------------------------------------#
    def process(self, max_events=None):
        return self._emitter.process(max_events)
#============================================================#
signalbus = SignalBus()
