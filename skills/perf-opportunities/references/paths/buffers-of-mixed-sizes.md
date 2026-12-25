# Buffers of mixed sizes

Problem: Jobs of very different size take a buffer and give it back later, many at the same time.

Search words: size class, buffer pool, backpressure

## Versions

- **A**: a new buffer for each job
- **B**: one pool for all sizes; the last one given back is taken and grows if it is too small. Takes more memory.
- **C** `kafka-057`: the same pool with 16 places at most. Takes more memory.
- **D** `kafka-058`: the same pool; large buffers that were mostly empty are not kept
- **E** `nats-062`: a pool for each power of two, the next larger one is tried as well. Takes more memory.
- **F** `nats-062`: the same, but the size is not known when the buffer is taken, and that of the last job is assumed. Takes more memory.
- **G** `nats-062` + `jemalloc-044`: four classes for each doubling. Takes more memory.
- **H** `nats-062` + `jemalloc-145`: a pool for each power of two up to 1 MB, larger ones come from the system
- **I** `nats-062` + `dragonfly-073`: a pool for each power of two; after each period those that were never needed are given back. Takes more memory.

## Go straight to

- shape: all sizes alike, within a factor of three: **D** (`kafka-058`). Gain over A 2.7-3.3x, B 0.96-1.02x, C 0.96-1.01x, E 1.11-1.22x, F 1.10-1.13x, G 1.24-1.41x, H 1.08-1.20x, I 1.21-1.29x.
- shape: sizes from 64 bytes to 256 KB, all alike frequent: **H** (`nats-062` + `jemalloc-145`). Gain over A 1.62-1.87x, B 1.01-1.04x, C 1.03-1.11x, D 1.74-1.77x, E 1.00-1.03x, F 22-30x, G 1.03-1.14x, I 1.01x.
- shape: small ones with a huge one now and then: **E** (`nats-062`). Gain over A 5.6-5.9x, B 5.4-5.7x, C 5.3-5.6x, D 5.3-5.7x, F 5.5-5.8x, G 0.99-1.03x, H 5.3-5.7x, I 5.4-5.7x.
  - If memory is tight: **A**. Gain over D 0.95-0.97x, H 0.96-0.97x.
- Anything else: **H** (`nats-062` + `jemalloc-145`), the best over all measured cases without special needs. Gain over A 1.03-3.1x.

## Notes

- See the path `pool-after-a-peak` if all buffers have one size and the pool must shrink after a peak.
- See the path `free-blocks-just-below-a-common-size` if blocks are cut out of a region and joined again.
- Without a class for each size, small jobs end up with the largest buffers, and the pool only grows.
- A buffer from a pool still holds the bytes of its last job.
