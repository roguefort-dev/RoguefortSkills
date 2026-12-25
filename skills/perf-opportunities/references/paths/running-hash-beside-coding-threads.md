# Running hash beside coding threads

Problem: Code the blocks of a file in several threads, while one hash runs over all blocks in their order.

Search words: sha, checksum, compress, ordered

## Versions

- **A**: the thread that feeds the workers hashes each block before it hands it out
- **B** `flac-042`: the blocks go to a queue for the hash; a worker that finds the queue unattended takes it over for a while
- **C** `lz4-060`: a thread of its own for the hash, in addition to the workers. Not if the program may not have one more thread.
- **D** `lz4-060`: a thread of its own for the hash, and one worker less
- **E** `zstd-134`: each worker codes its block, waits until all earlier ones are hashed, and then hashes its own
- **F**: a single thread codes and hashes

## Go straight to

- threads: about 2 workers: **A**. Gain over B 1.01-1.50x, C 0.96-1.02x, D 1.84-1.97x, E 1.04-1.48x, F 1.98-2.9x.
- threads: about 6 workers; use: the feeding thread does nothing else: **A**. Gain over B 0.96-1.09x, C 0.95-0.99x, D 0.96-1.20x, E 1.05-1.41x, F 2.7-6.2x.
- threads: about 6 workers; use: the feeding thread also reads or cuts the data: **B** (`flac-042`). Gain over A 1.44-1.91x, C 0.99-1.08x, D 0.96-1.08x, E 0.98-1.20x, F 5.8-6.3x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In A the hash limits everything once feeding and hashing one block take longer than coding it, divided by the number of workers.
- B copies each block to the queue here, because the caller may use its buffer again. Without that need a reference is enough.
- E must hash a block even if coding it fails, or all later workers wait for ever.
