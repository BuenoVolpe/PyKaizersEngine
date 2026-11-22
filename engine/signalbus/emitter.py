from collections.abc import Mapping
from engine.utils.dict_to_class import dict_to_class, GenericClass
from engine.utils.log import printlog
#============================================================#
class SignalEmitter:
    #============================================================#
    def __init__(self, bus):
        self.bus = bus
    #============================================================#
    def _parse(self, signal):
        #------------------------------------------------------------#
        manager = self.bus.resource_manager
        if manager is None:
            from game.globalclasses import globalclasses
            manager = globalclasses.resource_string_manager
        if manager is None:
            raise RuntimeError("SignalBus requires a ResourceStringManager")
        return manager.parse(signal)
    #============================================================#
    def emit(self, signal, ctxt=None):
        self.bus.queue.append((signal, {} if ctxt is None else ctxt))
    #----------------------------------------------------------------#
    def immediate_emit(self, signal, ctxt=None):
        return self._dispatch(signal, ctxt)
    #----------------------------------------------------------------#
    def imadiate_emit(self, signal, ctxt=None):
        return self.immediate_emit(signal, ctxt)
    #============================================================#
    def _dispatch(self, signal, ctxt):
        #------------------------------------------------------------#
        resource = self._parse(signal)
        #------------------------------------------------------------#
        if isinstance(ctxt, GenericClass):
            ctxt = ctxt._data
        elif not isinstance(ctxt, Mapping):
            ctxt = vars(ctxt) if ctxt is not None else {}
        #------------------------------------------------------------#
        base = dict(ctxt or {})
        results = []
        listeners = sorted(self.bus.listeners.get(resource.string, [])[:], key=lambda x: x.order)
        #------------------------------------------------------------#
        for listener in listeners:
            #------------------------------------------------------------#
            if not listener.enabled:
                continue
            #------------------------------------------------------------#
            payload = dict(base)
            payload.update(listener.brute_ctxt_data or {})
            payload.update(resource.temporary_parameters)
            #------------------------------------------------------------#
            try:
                results.append(listener.function(dict_to_class(payload)))
            except Exception as error:
                printlog.error(f"Signal callback failed ({listener.origin}): {error}")
            finally:
                if listener.once:
                    self.bus._subscription.unsubscribe_listener(listener)
        #------------------------------------------------------------#
        return results
    #============================================================#
    def process(self, max_events=None):
        #------------------------------------------------------------#
        processed = 0
        while self.bus.queue and (max_events is None or processed < max_events):
            signal, ctxt = self.bus.queue.popleft()
            self._dispatch(signal, ctxt)
            processed += 1
        return processed
