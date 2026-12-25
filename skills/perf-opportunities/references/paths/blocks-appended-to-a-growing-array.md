# Blocks appended to a growing array

Problem: Threads make blocks of data and append them to one array that grows.

Search words: thread-local, concurrent append, concatenate

## Versions

- **A**: each block appended under one lock
- **B** `varnish-031`: a private buffer of 32 KB for each thread, appended under the lock when it is full
- **C** `rayon-038`: each block is an array of its own; at the end one thread adds up the lengths and copies all into one
- **D** `duckdb-133`: one growing array for each thread, joined at the end

## Go straight to

- size: blocks of about 64 bytes: **B** (`varnish-031`). Gain over A 3.5-6.2x, C 1.50-2.1x, D 1.71-2.4x.
- size: blocks of 4 KB or more: **C** (`rayon-038`). Gain over A 0.96-2.1x, B 0.93-1.88x, D 0.96-1.66x.
- Anything else: **B** (`varnish-031`), the best over all measured cases without special needs. Gain over A 0.95-6.2x.

## Notes

- See the path `blocks-appended-by-threads` if the size of all blocks is known at the start.
- C and D hold all data twice for a moment, and the common array exists only at the end; with B it lags behind by one buffer for each thread.
- Not exactly the same result: within the order of the blocks: C keeps the order of their numbers, the others have another one in each run.
