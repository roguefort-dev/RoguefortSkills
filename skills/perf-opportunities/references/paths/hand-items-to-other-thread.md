# Hand items to other thread

Problem: Pass items from one or several threads to one receiving thread that sleeps when there is nothing to do.

Search words: mpsc, wakeup, futex, eventfd, batching

## Versions

- **A**: a queue under a lock; the receiver takes one item, and the sender sends a signal for each one
- **B** `haproxy-044`: the receiver swaps out the whole list under the lock; the sender sends a signal only if the list was empty
- **C** `kafka-033`: each sender keeps up to 64 items for itself and hands them over together, or as soon as it has nothing more to do. Not if an item must be visible to the receiver at once.
- **D**: the channel of the standard library
- **E**: a list without a lock: senders push at its head, the receiver takes the whole list and turns it round

## Go straight to

- use: as many items as possible in a given time: **C** (`kafka-033`). Gain over A 1.44-22x, B 1.30-16x, D 1.08-3.5x, E 1.60-4.0x.
  - If an item must be visible to the receiver at once: **D**. Gain over A 1.19-6.4x, B 0.99-4.6x, E 1.13-2.5x.
- use: a few items and then a pause, and the wait of an item counts: **B** (`haproxy-044`). Gain over A 1.17-1.40x, C 1.81-2.2x, D 1.19-1.77x, E 1.09-1.91x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.79-6.4x. Slower than A in "3 senders, items of 64 bytes, 20 and then a pause, wait of an item" (compiled for plain x86-64).

## Notes

- See the path `job-handed-to-another-thread` if the question is whether to hand a job over, and when to wait for it.
- See the path `signal-for-a-waiting-reader` if the ring needs no lock and only the signal for the sleeping reader is slow.
- B, C and E are written for a single receiver.
- In C a sender that blocks or ends must hand over what it keeps first, or the items stay behind.
- None of the versions has a limit for the number of waiting items.
- Not exactly the same result: within the order between items of different senders; the items of one sender keep their order.
