# Events in order for each key

Problem: Several threads handle events; those of the same key must be handled one after the other and in order.

Search words: actor, ordering, serial queue, affinity

## Versions

- **A**: one queue for all keys, and one event at a time
- **B** `netty-021`: a chain for each key: an event waits only for the one before it with the same key, and any thread takes it
- **C** `haproxy-136`: each key belongs to one thread, chosen by its number

## Go straight to

- use: mean wait of an event (fewest model ms): **B** (`netty-021`). Gain over A 706-24758x, C 5.4-580x.
- use: wait of the slowest events (fewest model ms): **B** (`netty-021`). Gain over A 5933-6488x, C 4.1-15x.

## Notes

- The values come from a counted model without threads. Handing an event over costs nothing there.
- Not exactly the same result: within the order of events of different keys.
