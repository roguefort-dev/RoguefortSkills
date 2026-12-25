# Requests of several parts in a queue

Problem: Requests that consist of several parts (header, data) go through a ring of fixed length, and a request that finds too few free places is dropped.

Search words: descriptor ring, scatter gather, indirect descriptor, nic

## Versions

- **A**: each part takes a place of its own in the ring
- **B**: the same with a ring of twice the length. Not if the length of the ring is given, for instance by the device. Takes more memory.
- **C**: the same with a ring of four times the length. Not if the length of the ring is given, for instance by the device. Takes more memory.
- **D** `dpdk-145`: every request takes one place, which holds the address of a small table beside the ring with its parts. Not if the receiver cannot follow an address to a table of parts. Takes more memory.
- **E** `dpdk-145`: the table only for requests of more than one part; a single part stands in the ring itself. Not if the receiver cannot follow an address to a table of parts. Takes more memory.

## Go straight to

- shape: one part for each request; use: drops in a model in which the receiver stops now and then (fewest of a million): **C**. Gain over A 43x, B 8.8x, D 44x, E 43x.
  - If the length of the ring is given, for instance by the device: **A**. Gain over D 1.03-1.10x, E 1.00x.
- shape: two or more parts; use: drops in a model in which the receiver stops now and then (fewest of a million): **C**. Gain over A 3.8-38x, B 2.9-11x, D 1.03-5.0x, E 1.03-5.0x.
  - If the length of the ring is given, for instance by the device: **E** (`dpdk-145`). Gain over A 2.8-35x, D 1.00-1.03x.
    - If the receiver cannot follow an address to a table of parts: **A**.
- shape: one part for each request; use: time of a request, nothing is dropped: **E** (`dpdk-145`). Gain over A 1.08-1.19x, B 1.05-1.18x, C 0.94-1.19x, D 1.22-1.90x.
  - If the receiver cannot follow an address to a table of parts: **A**. Gain over B 0.96-1.01x, C 0.86-1.00x. Slower than C in "1 part, from one thread to another" (compiled for plain x86-64).
- shape: two or more parts; use: time of a request, nothing is dropped: **A**. Gain over B 0.92-1.00x, C 0.86-1.00x, D 0.81-1.29x, E 0.82-1.39x. Slower than C in "4 parts, from one thread to another" (compiled with AVX-512), D in "4 parts, written and read" (compiled for plain x86-64), E in "4 parts, written and read" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The drops were counted in a model, not on a device: random arrivals, 50 ns of work for each request (one more for a table), and a receiver that stops for 5 to 20 us now and then. Only the times of a request were measured, between two threads (the sender waits when the ring is full) and in one.
- A table belongs to its place in the ring and may be written again only when the receiver has given that place back.
- Memory was counted with room for four parts in each table: the ring of four times the length still takes less than ring and tables together.
- If the receiver is too slow on average, no ring is long enough.
- Not exactly the same result: within which requests are dropped: those that arrive come out the same.
