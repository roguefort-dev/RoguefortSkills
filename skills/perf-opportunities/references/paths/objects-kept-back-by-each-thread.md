# Objects kept back by each thread

Problem: Threads take groups of 1 to 32 equal objects from a shared pool and give them back in groups.

Search words: thread-local, magazine, mempool, free list, lock

## Versions

- **A**: every group goes through the lock of the shared pool
- **B** `haproxy-060`: a store of 256 places for each thread; when it is empty it is filled to the top, when it is full all of it goes back. Not if there are so few objects that a thread must get those that wait at another one.
- **C** `haproxy-060` + `tokio-012`: the same store, but 128 objects move at a time, the oldest ones first when it is full. Not if there are so few objects that a thread must get those that wait at another one.
- **D** `haproxy-060` + `haproxy-062`: the same store, but 64 objects move at a time. Not if there are so few objects that a thread must get those that wait at another one.

## Go straight to

- threads: 1: **A**. Gain over B 0.88-1.03x, C 0.96-1.04x, D 0.94-1.03x. Slower than B in "1 thread, groups of 32 taken and given back in turn" (compiled for plain x86-64).
- threads: 2 or more; use: each thread gives a group back before it takes the next one: **B** (`haproxy-060`). Gain over A 16-111x, C 1.00-1.15x, D 0.94-1.06x.
  - If there are so few objects that a thread must get those that wait at another one: **A**.
- threads: 2 or more; use: the number of objects that a thread holds goes up and down: **C** (`haproxy-060` + `tokio-012`). Gain over A 5.9-36x, B 1.08-2.9x, D 0.97-1.05x.
  - If there are so few objects that a thread must get those that wait at another one: **A**.
- use: one thread only takes and another only gives back, and trips to the shared pool count (fewest per 1,000 objects): **B** (`haproxy-060`). Gain over A 15x, C 2.0x, D 4.0x.
  - If there are so few objects that a thread must get those that wait at another one: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `freed-numbers-shared-by-threads` if objects are taken one at a time or in bursts of about 1,000, or without a lock.
- See the path `buffers-borrowed-by-several-threads` if the buffers have several sizes.
- See the path `spare-object-pool` if a new object can always be made, but that is dear.
- Trips to the shared pool for 1,000 objects, held number going up and down: A 61, B 3.5, C 0.8, D 0.9.
- Up to 256 objects wait idle in each store, and a thread that ends must give its store back.
- A group must not be larger than what moves at once (64 in D), else it goes to the shared pool directly. If the shared pool has less than a store asks for, take what is there. It never ran out here.
- Not exactly the same result: within which object is handed out.
