# Stop a running job

Problem: Let other threads stop a job that works block by block, and let the job ask whether it should stop.

Search words: cancellation, relaxed, polling, stop token

## Versions

- **A**: each job gets an object with a flag, which is entered into a table under a lock and taken out at the end
- **B**: one state for all jobs behind a lock, cleared at each start and asked before each block. Not if a request to stop an old job can arrive after the next one has begun, or if several jobs run at once.
- **C**: one flag for all jobs without a lock, cleared at each start. Not if a request to stop an old job can arrive after the next one has begun, or if several jobs run at once.
- **D** `openblas-073`: a number for each slot, even while a job runs; to stop it the lowest bit is set by compare-and-swap, only if the number is still that of the job; the job reads the number before each block
- **E** `openblas-073` + `faiss-080`: the same number, read every 16 blocks

## Go straight to

- size: a job of one block of about 8 ns: **C**. Gain over A 8.5-9.1x, B 1.63-1.73x, D 1.14-1.22x, E 1.19-1.27x.
  - If a request to stop an old job can arrive after the next one has begun, or if several jobs run at once: **D** (`openblas-073`). Gain over A 7.4-7.5x, E 1.04-1.05x.
- size: longer jobs, from about 80 ns on: **D** (`openblas-073`). Gain over A 1.00-1.40x, B 1.00-1.02x, C 0.98-1.00x, E 1.00-1.01x.
- Anything else: **D** (`openblas-073`), the best over all measured cases without special needs. Gain over A 1.00-7.5x.

## Notes

- See the path `group-of-threads-told-to-stop` if threads that wait are told to end.
- A stopped job leaves its output half finished.
- Reading the number less often gave nothing here.
- The time from the request to the end of the job is that of one block, with E of 16. It was not timed.
- Not exactly the same result: within the time until a stop is seen: E asks only every 16 blocks, the others before each block.
