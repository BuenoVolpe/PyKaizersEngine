# Signal Bus

The Signal Bus provides a publish/subscribe mechanism for decoupled communication. A system can subscribe a callback to a signal identifier, and another part of the game can emit that signal without directly knowing the subscriber.

The implementation is in `engine/signalbus/`. The default bus used by the runtime is shared at module level and receives the active game's `ResourceStringManager`.

## Subscribe and emit

```python
from engine.signalbus import signalbus

def on_player_died(context):
    print("Player died", context)

signalbus.subscribe(
    "signal@pyk::player.died",
    on_player_died,
    order=100,
)

signalbus.emit("signal@pyk::player.died", {"cause": "fall"})
```

Each callback receives one attribute-accessible context object (a dictionary-like payload converted by the engine). For example, a payload such as `{"cause": "fall"}` can be read as `context.cause`. The callback is not passed the raw signal name or a separate `Game` argument.

## Subscription options

`subscribe(signal, function, origin=None, order=9999, once=False, enabled=True)` registers a listener.

- `signal`: signal identifier; Resource Strings are supported when a resource manager is attached.
- `function`: callback to invoke.
- `origin`: optional origin/owner metadata used by the subscription system.
- `order`: dispatch ordering value; lower values are processed earlier by the ordered subscription collection.
- `once`: when true, the subscription removes itself after it is invoked.
- `enabled`: whether the subscription begins enabled.

The subscription API also supports removing a subscription, all subscriptions for a signal, subscriptions by string, or subscriptions associated with a listener. See the public methods in `engine/signalbus/subscription.py` for exact overload behavior.

## Queued and immediate dispatch

- `emit(signal, context)` queues an event; it does not invoke callbacks immediately.
- `process(max_events=None)` processes queued events; optionally limit the number handled in one call. The game loop in `main.py` does not automatically call `signalbus.process()`, so a game that uses queued signals must call it at an appropriate point in its own update flow.
- `immediate_emit(signal, context)` dispatches immediately rather than waiting for the queue.

Use queued dispatch when you want to avoid invoking arbitrary listeners in the middle of a sensitive operation. Use immediate dispatch only when synchronous callback execution is intended.

## Listener helpers

The package exposes listener/emitter helpers and a decorator to make subscription code easier to organize. These are convenience APIs around the same bus; they do not create a separate event system.

## Practical guidance

- Use stable, namespaced signal identifiers such as `signal@game::player.died`.
- Keep payloads small and document their shape.
- Avoid depending on listener execution order unless you explicitly set `order`.
- Unsubscribe temporary listeners when their owner is removed.
- Be careful with recursive signals and immediate dispatch.

The Signal Bus is not a networking or multiplayer transport. It only dispatches callbacks inside the running Python process.
