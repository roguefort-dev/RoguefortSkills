# Next stream that may send

Problem: Choose which of many weighted streams on one connection may send the next piece.

Search words: http/2, priority, weighted fair, scheduler

## Versions

- **A**: all streams are looked at, and the one with the least data for its weight is taken
- **B** `netty-166`: streams with data stand in an ordered queue, sorted by data sent for their weight; the first one is taken and put back
- **C** `kafka-165`: streams with data stand in a ring; each gets credit by its weight when its turn comes, and sends while it has enough. Not if the stream that is furthest behind its share must always come next.

## Go straight to

- size: a handful of streams: **A**. Gain over B 1.28-1.51x, C 1.26-1.52x.
- size: a hundred streams; hits: 2 of them have data: **B** (`netty-166`). Gain over A 5.0-5.2x, C 2.6-2.7x.
- size: a hundred streams or more; hits: a hundred of them or more have data: **C** (`kafka-165`). Gain over A 4.0-361x, B 1.21-3.5x.
  - If the stream that is furthest behind its share must always come next: **B** (`netty-166`). Gain over A 1.99-102x.
- Anything else: **B** (`netty-166`), the best over all measured cases without special needs. Gain over A 0.66-102x. Slower than A in "4 streams, 4 with data" (compiled with AVX-512).

## Notes

- In B and C a stream leaves the queue when it has no data left, and must be put back when new data comes.
- A stream with a small weight goes round several times in C before it may send. With very uneven weights the ring turns for long.
- Shares were tested over a long time: each within a tenth of its weight in all versions.
- Not exactly the same result: within the order: C gives each stream its share in the long run, but in another order than A and B.
