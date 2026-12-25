# Events in order for each key

Problem: Several threads handle events; those of the same key must be handled one after the other and in order.

Search words: actor, ordering, serial queue, affinity

## Versions

- **A**: one queue for all keys, and one thread that handles them
- **B** `netty-021`: a chain of waiting events for each key; a key goes to the threads when its chain was empty, any thread takes it, and gives it back after 64 events
- **C** `netty-021`: the same, but the thread stays with the key until its chain is empty
- **D** `haproxy-136`: each key belongs to one thread, chosen by its number; each thread has a queue of its own
- **E**: one thread hands out all events and knows which keys are in work: an event goes to the thread that has its key, else to the least busy one

## Go straight to

- use: a handler takes about 40 ns: **D** (`haproxy-136`). Gain over A 2.9-3.9x, B 1.47-3.2x, C 1.10-3.2x, E 0.97-2.9x.
- use: a handler takes about 800 ns; rate: all keys about equally often: **C** (`netty-021`). Gain over A 3.7-3.9x, B 1.00-1.01x, D 0.99-1.14x, E 1.00-1.02x.
- use: a handler takes about 800 ns; rate: one key gets a tenth of the events: **C** (`netty-021`). Gain over A 3.7-4.0x, B 1.24-1.29x, D 1.21-1.28x, E 0.99-1.03x.
- Anything else: **D** (`haproxy-136`), the best over all measured cases without special needs. Gain over A 2.9-4.0x.

## Notes

- In D an event also waits for other keys of its thread, so one slow or busy key holds them up. In a counted model without threads the events of B and C waited hardly longer than without any order, those of D clearly longer, and those of A by far the longest.
- C lets a busy key keep a thread for as long as its events come; B does not.
- The queue of keys in B needs a place for every key that can wait. If it is full while all threads give a key back, nothing moves any more.
- Here one thread gives out all events. With several of them the queues of D need several writers, and the choice in E needs a lock.
- Not exactly the same result: within the order of events of different keys.
