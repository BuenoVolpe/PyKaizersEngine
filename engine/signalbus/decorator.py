from engine.signalbus import signalbus
from engine.utils.build_origin import _build_origin

def subscribe(signal="None", order=9999, once=False, enabled=True):
    def decorator(func):
        func.__signal__ = signal
        func.__signal_listener__ = signalbus.subscribe(signal, func, _build_origin(func), order, once, enabled)
        return func
    return decorator
