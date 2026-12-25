# Work after overlapping requests

Problem: Fetch 32 blocks from a slow source and decode each of them.

Search words: thread pool, async, concurrency

## Versions

- **A**: one request after the other, each block decoded as it arrives
- **B**: all requests are sent at once; one thread waits for the replies and decodes them
- **C** `tantivy-092` + `ppsspp-181`: all requests are sent at once; each reply becomes a task for a pool of threads that only decode. Needs several free threads.
- **D** `ffmpeg-210`: eight threads take the next block each, wait for it and decode it. Needs several free threads.

## Go straight to

- size: decoding costs 0.02 ms, a reply takes 5 to 20 ms: **B**. Gain over A 21-22x, C 0.99-1.01x, D 3.3x.
- size: decoding costs 0.5 or 3 ms, a reply takes 5 to 20 ms: **C** (`tantivy-092` + `ppsspp-181`). Gain over A 22-23x, B 1.21-4.8x, D 3.3-3.4x.
  - On one thread: **B**. Gain over A 4.8-18x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 4.8-22x.

## Notes

- A reply came after 5 to 20 ms, simulated by a thread that sleeps. The pool had 7 threads.
- D has only as many requests on the way as it has threads.
