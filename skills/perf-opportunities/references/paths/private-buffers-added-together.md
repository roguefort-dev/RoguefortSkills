# Private buffers added together

Problem: Several threads add numbers into the same array, at places in no order.

Search words: scatter, per-thread, coloring, false sharing

## Versions

- **A**: one array of atomic numbers
- **B** `duckdb-137`: each thread adds into an array of its own; the caller clears them all before and adds them up after, one place at a time. Takes more memory.
- **C** `duckdb-137`: the same, but the caller adds up blocks of 512 places, one array after the other. Takes more memory.
- **D** `duckdb-137` + `meshopt-011`: the caller adds up in blocks and clears each block while it reads it. Takes more memory.
- **E** `duckdb-137`: each thread clears its own array; the threads share the places and add up one place at a time. Takes more memory.
- **F** `duckdb-137`: the same in blocks of 512 places. Takes more memory.
- **G** `duckdb-137` + `meshopt-011`: the threads add up in blocks and clear each block while they read it. Takes more memory.

## Go straight to

- threads: 4 with a common cache; size: up to about 30,000 places: **G** (`duckdb-137` + `meshopt-011`). Gain over A 1.89-15x, B 1.68-5.1x, C 1.05-2.5x, D 1.00-2.5x, E 1.22-2.3x, F 0.92-1.42x.
  - If memory is tight: **A**.
- threads: 8 on two groups of processors with a cache each; size: about 1,000 places, or 30,000 places with about 8 additions for each: **F** (`duckdb-137`). Gain over A 1.28-11x, B 2.2-3.7x, C 1.77-2.8x, D 2.1-3.9x, E 1.05-1.26x, G 1.12-1.50x.
  - If memory is tight: **A**.
- size: a million places with 1 to 8 additions for each, or 30,000 with 8 threads and about one addition for each: **A**. Gain over B 1.07-6.7x, C 0.92-4.5x, D 1.25-7.7x, E 0.90-3.5x, F 0.80-2.9x, G 0.92-2.7x. Slower than E in "8 threads, 1000000 places, 8 per place" (compiled for plain x86-64), F in "8 threads, 1000000 places, 8 per place" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `count-dense-keys-in-threads` if the additions are counts of keys.
- See the path `counters-of-each-worker-in-a-table` if each thread has only a few counters.
- Private arrays pay when each place gets many additions; count additions, threads and places before you choose.
- Clearing while reading needs arrays that are zero at the start, and leaves them dirty if a call stops half way.
- The threads were already waiting; starting them is not part of the time.
- With a million places and 8 additions for each, private arrays in blocks and the atomic numbers changed places between two runs; the private arrays then only cost memory.
- Measured with whole numbers. Most processors cannot add a float atomically in one instruction; version A then needs a loop that tries again, which was not measured.
- Not exactly the same result: within rounding for floats; whole numbers give the same sums.
