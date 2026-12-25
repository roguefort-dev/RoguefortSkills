# Updates of a shared map

Problem: Many threads add to entries of one map.

Search words: concurrent map, sharded, per-thread, contention, mutex

## Versions

- **A**: one lock for the whole map
- **B** `sqlite-176` + `varnish-103`: the map is divided into 64 parts by the key, each with a lock on a cache line of its own
- **C** `sqlite-176` + `varnish-103`: the same with 1,024 parts
- **D** `seastar-105`: each part belongs to one thread, which changes it without a lock; updates for the parts of others go to them as messages, through a ring for each pair of threads. Not if the sender needs an answer at once, or the owner of a part can be busy elsewhere for long.
- **E** `seastar-105`: the same, with 32 updates in a message. Not if an update may not wait until 32 for the same owner have come together. Not if the sender needs an answer at once, or the owner of a part can be busy elsewhere for long.

## Go straight to

- threads: one: **D** (`seastar-105`). Gain over A 1.62-1.68x, B 1.79-1.87x, C 1.81-1.84x, E 1.00x.
  - If the sender needs an answer at once, or the owner of a part can be busy elsewhere for long: **A**. Gain over B 1.07-1.15x, C 1.08-1.14x.
- threads: 4 or 12; order: random keys, or 9 of 10 keys belong to the part of the sender: **E** (`seastar-105`). Gain over A 26-320x, B 2.3-15x, C 1.71-10x, D 1.22-3.6x.
  - If an update may not wait until 32 for the same owner have come together: **D** (`seastar-105`). Gain over A 18-165x, B 1.55-7.6x, C 1.15-5.3x.
    - If the sender needs an answer at once, or the owner of a part can be busy elsewhere for long: **C** (`sqlite-176` + `varnish-103`). Gain over A 14-31x, B 0.96-1.75x.
- Anything else: **C** (`sqlite-176` + `varnish-103`), the best over all measured cases without special needs. Gain over A 0.88-31x. Slower than A in "1 threads, random keys, time for an update of any thread" (compiled with AVX-512).

## Notes

- See the path `shared-map-read-write-mix` if most steps only read.
- With one thread D is the plain map without a lock.
- D and E: an update is seen only after its owner has looked at the ring; here it looks after every 64 updates of its own. A full ring makes the sender wait, and it has to empty its own rings meanwhile, or two threads wait for each other forever.
- Reading the whole map in one step needs all locks in B and C, and a message to each owner in D and E.
- Each thread had a core of its own, and in D and E a thread that waits goes round in a loop. More threads than cores were not measured.
- No single key was wanted much more often than the others. Dividing the map does not help if all threads want the same key.
