# Two short locks in a row

Problem: At the end of a session, store it in a shared table, count it, and start a clean-up after every 255th.

Search words: sharded, session cache, tls

## Versions

- **A**: the lock is taken to store the session, released, and taken again to count and to see whether a clean-up is due
- **B**: the session is stored under the lock; the count is an atomic addition after it
- **C** `memcached-090`: the lock is taken once: store, count, and note whether a clean-up is due; the clean-up runs after the release
- **D** `memcached-090`: the lock is taken once and held during the clean-up as well. Not if the clean-up takes longer than a few microseconds, or itself waits for something.
- **E** `nats-036`: each thread collects 8 sessions and stores them under one lock; a clean-up that is due runs after the release. Not if other threads must see each session at once.

## Go straight to

- threads: one, or 4 that want the lock only now and then (about 0.3 us of other work between two uses): **C** (`memcached-090`). Gain over A 0.97-1.24x, B 1.00-1.10x, D 1.00-1.09x, E 0.92-1.00x.
- threads: 4 or 8 that often wait for each other: **E** (`nats-036`). Gain over A 6.7-13x, B 4.6-8.6x, C 3.9-7.2x, D 3.4-6.3x.
  - If other threads must see each session at once: **D** (`memcached-090`). Gain over A 1.60-2.4x, B 0.99-1.64x, C 1.01-1.37x.
    - If the clean-up takes longer than a few microseconds, or itself waits for something: **C** (`memcached-090`). Gain over A 1.58-1.75x, B 0.98-1.21x.
- Anything else: **C** (`memcached-090`), the best over all measured cases without special needs. Gain over A 0.97-1.75x.

## Notes

- In one section other threads never see a session that is stored but not yet counted.
- E: a thread must hand in the rest of its sessions when it ends; until then they are in no table.
- D holds the lock for the whole clean-up (about 2 us, once in 255 calls). Everybody else waits meanwhile, and how long the longest wait takes was not measured.
- With 8 threads, four ran on each of the two dies of the processor.
