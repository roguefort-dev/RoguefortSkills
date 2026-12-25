# Memory reserved from a shared pool

Problem: For each chunk of work, a thread reserves the memory it needs from a pool with a limit that all threads share.

Search words: memory accounting, quota

## Versions

- **A**: the reservation is given back and a new one is asked for
- **B** `datafusion-053`: only the difference to the last chunk is asked for or given back; nothing happens for the same size
- **C** `folly-025` + `duckdb-137`: memory is asked for in steps of 1 MB, and the thread keeps what is left over

## Go straight to

- rate: the size changes in at most 1 of 20 chunks: **B** (`datafusion-053`). Gain over A 7.8-16x, C 0.96-1.63x.
- rate: the size changes with every chunk: **C** (`folly-025` + `duckdb-137`). Gain over A 6.2-14x, B 3.0-7.9x.
- Anything else: **C** (`folly-025` + `duckdb-137`), the best over all measured cases without special needs. Gain over A 6.2-14x.

## Notes

- See the path `counters-of-each-worker-in-a-table` if the sizes are only counted for each worker.
- Kept memory must be given back when another thread cannot get any.
- If all is given back first (A), another thread can take the memory before the new request.
- Not exactly the same result: within a few megabytes for each thread: C keeps some reserved memory that it does not use at the moment.
