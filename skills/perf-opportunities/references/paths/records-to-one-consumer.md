# Records to one consumer

Problem: Several threads send small records with a text of up to 40 bytes to one thread, which reads those of each sender in their order.

Search words: logging, mpsc, spsc, per-thread, ring buffer

## Versions

- **A**: each record is an object of its own in a queue behind one lock
- **B**: the bytes of the records are appended to one buffer behind a lock; the reader exchanges the whole buffer for an empty one
- **C**: each record is an object of its own in the channel of the library
- **D** `jemalloc-112`: each record is an object that is put on a linked stack with one compare-and-swap; the reader takes the whole stack and turns it round
- **E** `haproxy-129`: a ring of 64 KB: a sender reserves room with a compare-and-swap, copies its bytes there and writes the size last. Not if a sender must never wait for the reader.
- **F** `folly-130`: a ring of 1,024 pointers: a sender draws its place with one atomic addition and stores the pointer to its object there. Not if a sender must never wait for the reader.
- **G** `onetbb-038`: a linked list: a sender makes its object the last one with one atomic exchange, then links the one before to it

## Go straight to

- threads: 1 sender: **E** (`haproxy-129`). Gain over A 15-16x, B 6.5-6.8x, C 16-17x, D 14-15x, F 15-16x, G 15-16x.
  - If a sender must never wait for the reader: **B**. Gain over A 2.3-2.4x, C 2.4x, D 2.1-2.2x, G 2.3x.
- threads: 4 senders, on the same die as the reader: **G** (`onetbb-038`). Gain over A 4.2-4.8x, B 3.3-3.5x, C 1.73-1.74x, D 1.14-1.15x, E 1.02-1.03x, F 1.20-1.22x.
- threads: 11 senders, on two dies: **G** (`onetbb-038`). Gain over A 3.6x, B 1.87-1.96x, C 1.93-1.94x, D 1.11-1.15x, E 1.91-1.95x, F 1.23-1.25x.
- Anything else: **G** (`onetbb-038`), the best over all measured cases without special needs. Gain over A 1.01-4.8x.

## Notes

- Measured with all threads sending as fast as they can, each on a core of its own. The times for 11 senders differ by up to half between two runs.
- With 4 senders E had two speeds: in some runs it was far ahead of all others, in more of them a little behind G. G took about the same time in every run.
- In E and F a sender that is stopped between its two steps holds up all records behind it, and in G it hides them for a while.
- A, B, C, D and G have no limit: if the reader falls behind, they take more and more memory.
- In E no record may be larger than the ring, or its sender waits for ever.
- With 1 sender the time of B differed several times between runs; it always stayed behind E and ahead of the others.
