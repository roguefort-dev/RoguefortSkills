# Counter with one writer

Problem: One thread puts items into a ring: it claims a position, writes the item and announces it to a reader.

Search words: spsc, release, sequence, cache line

## Versions

- **A**: the position comes from an atomic addition, the announcement is a store in full order
- **B**: a full fence, then a compare-and-exchange in a loop; store in full order
- **C** `haproxy-113`: atomic addition; the announcement is a store with release order
- **D** `aeron-087`: a plain counter that only the sender touches; store in full order. Not if more than one thread may ever send.
- **E** `aeron-087` + `haproxy-113`: a plain counter; store with release order. Not if more than one thread may ever send.
- **F** `aeron-087` + `haproxy-113`: the same, and each claim checks that it is the right thread. Not if more than one thread may ever send.
- **G** `aeron-087` + `haproxy-113` + `duckstation-106`: the same, with the check in debug builds only. Not if more than one thread may ever send.

## Go straight to

- threads: 1; rate: nothing between two items: **E** (`aeron-087` + `haproxy-113`). Gain over A 5.3x, B 8.0x, C 3.2-3.4x, D 2.7x, F 4.9x, G 1.00x.
  - If more than one thread may ever send: **C** (`haproxy-113`). Gain over A 1.56-1.68x, B 2.4-2.5x.
- threads: 1; rate: about 10 ns of work between two items: **C** (`haproxy-113`). Gain over A 1.16-1.17x, B 1.73-1.74x, D 1.00x, E 1.07x, F 1.32x, G 1.07-1.08x.
- threads: 2, a reader follows: **E** (`aeron-087` + `haproxy-113`). Gain over A 3.0-17x, B 4.3-22x, C 1.26-5.5x, D 2.2-14x, F 2.2-9.4x, G 1.00-1.01x.
  - If more than one thread may ever send: **C** (`haproxy-113`). Gain over A 2.4-3.2x, B 3.4-4.0x.
- Anything else: **C** (`haproxy-113`), the best over all measured cases without special needs. Gain over A 1.16-3.2x.

## Notes

- See the path `gap-between-the-two-ends-of-a-ring` if the question is how far apart the positions of both sides lie.
- With several senders, even A is not complete: an item must not be announced before all earlier ones are written.
- No version tests whether the ring is full: the sender must know how far the reader is.
- Full order is needed only if the sender then reads something that the reader writes, such as a flag that it sleeps.
