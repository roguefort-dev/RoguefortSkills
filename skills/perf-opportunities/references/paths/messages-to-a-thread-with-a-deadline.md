# Messages to a thread with a deadline

Problem: Hand messages to a thread that must not be late, and release their memory afterwards.

Search words: garbage, real-time, spsc, deferred free, ring buffer

## Versions

- **A**: a queue behind a lock; the receiver holds the lock while it runs and releases all messages that have arrived
- **B** `dolphin-298` + `snes9x-074`: a ring with one index for each side; the receiver releases the messages. Not if several threads send or receive on the same queue.
- **C** `redis-141`: the ring, and a second one that takes used messages to a third thread, which releases them. Not if several threads send or receive on the same queue. Needs several free threads.
- **D** `supercollider-080`: the ring has a third index: at its next message the sender releases what the receiver has used. Not if several threads send or receive on the same queue.

## Go straight to

- use: the time of the thread with the deadline counts: **D** (`supercollider-080`). Gain over A 6.9-26x, B 6.6-23x, C 2.2-2.6x.
  - If several threads send or receive on the same queue: **A**.
- use: the time of the sender counts: **A**. Gain over B 0.94x, C 0.96-0.97x, D 1.12x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If there are several senders, give each one a ring of its own.
- A ring has a fixed size: the sender needs a rule for the case that it is full.
- If the sender falls silent, the last used messages stay in memory until it sends again.
- Not exactly the same result: within when the memory of a used message is released.
