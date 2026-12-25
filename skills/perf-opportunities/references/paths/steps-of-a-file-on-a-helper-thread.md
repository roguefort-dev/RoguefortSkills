# Steps of a file on a helper thread

Problem: A main loop must not wait: read and decode files in steps, on helper threads or in the loop itself.

Search words: event loop, thread pool, asset loading, async, budget

## Versions

- **A**: every step (open, 8 KB, close) is handed to a helper thread; the loop hands over the next one when the answer is there. Needs several free threads.
- **B** `tokio-096`: one hand-over for the whole file. Needs several free threads.
- **C** `tokio-096`: one hand-over for every 128 KB. Needs several free threads.
- **D** `uv-092`: files below 32 KB are done in the loop, larger ones handed over whole; if as many are handed over as are allowed at once, the loop does the next large one too. Not if the loop must not work on a whole file itself. Needs several free threads.
- **E**: the loop does everything. Not if the loop must not work on a whole file itself.

## Go straight to

- threads: one file under way: **D** (`uv-092`). Gain over A 5.5-9.5x, B 1.50-3.4x, C 1.71-3.4x, E 0.97-3.4x.
  - If the loop must not work on a whole file itself: **B** (`tokio-096`). Gain over A 2.5-4.9x, C 0.87-1.24x. Slower than C in "files of 64 KB, 1 under way" (compiled with AVX-512).
- threads: 16 files under way; size: files of 2 KB, alone or with a few large ones between them: **B** (`tokio-096`). Gain over A 1.54-2.4x, C 0.99-1.20x, D 1.00-1.51x, E 1.40-3.2x.
  - On one thread: **E**.
- threads: 16 files under way; size: files of 64 KB or more: **D** (`uv-092`). Gain over A 1.40-1.51x, B 1.21-1.42x, C 1.27-1.42x, E 2.5-2.7x.
  - If the loop must not work on a whole file itself: **B** (`tokio-096`). Gain over A 1.06-1.16x, C 1.00-1.05x.

## Notes

- In D the loop is held up for the time of a whole large file as soon as the allowed number of files is handed over: with one file under way that is every second large file. If that must not happen, take B.
- Two helper threads did the work.
- The steps were pure work for the processor, without a disk. A read that waits for a disk must not run in the loop, however small it is.
- C lets the loop stop a large file or change its order after every 128 KB; B cannot.
