# Count dense keys in threads

Problem: Count how often each key occurs, where the keys are whole numbers below a known limit.

Search words: dense array, group by, bincount, per-thread

## Versions

- **A**: a hash map from key to count
- **B** `duckdb-001`: an array with a counter for each possible key, one thread
- **C** `duckdb-001`: every thread reads all keys and counts only those in its own range of the array. Needs several free threads.
- **D** `duckdb-001`: one array for all threads, each addition is an atomic operation. Needs several free threads.
- **E** `duckdb-001` + `duckdb-137`: each thread counts its part of the rows in an array of its own; the arrays are added up at the end. Needs several free threads.
- **F** `duckdb-001` + `duckdb-134`: keys are first scattered into lists by range, then each range is counted by one thread. Needs several free threads.

## Go straight to

- size: about 10,000 rows, about 50 possible keys: **E** (`duckdb-001` + `duckdb-137`). Gain over A 5.7-6.5x, B 1.03-4.2x, C 2.4-3.5x, D 16-31x, F 2.8-5.5x.
  - On one thread: **B** (`duckdb-001`). Gain over A 1.40-6.1x.
- size: about 10,000 rows, about as many possible keys: **B** (`duckdb-001`). Gain over A 2.5-35x, C 0.70-2.4x, D 3.3-7.1x, E 0.60-3.3x, F 0.65-2.6x. Slower than C in "10000 keys below 10000, 90% in one key" (compiled with AVX-512), E in "10000 keys below 10000, 90% in one key" (compiled with AVX-512), F in "10000 keys below 10000, 90% in one key" (compiled with AVX-512).
- size: 300,000 rows or more, up to 10,000 possible keys: **E** (`duckdb-001` + `duckdb-137`). Gain over A 3.2-27x, B 1.78-7.3x, C 2.4-31x, D 9.3-85x, F 2.3-8.6x.
  - On one thread: **B** (`duckdb-001`). Gain over A 1.21-8.1x.
- size: 10 million rows, millions of possible keys: **F** (`duckdb-001` + `duckdb-134`). Gain over A 7.4-57x, B 2.5-3.3x, C 1.69-3.9x, D 1.38-12x, E 1.52-5.6x.
  - On one thread: **B** (`duckdb-001`). Gain over A 3.0-19x.
- Anything else: **B** (`duckdb-001`), the best over all measured cases without special needs. Gain over A 1.21-35x.

## Notes

- See the path `private-buffers-added-together` if numbers are added, not only counted.
- See the path `sum-per-small-code` if one thread adds up values.
- The times of the threads were taken with a pool of threads that is already waiting; starting threads for one count costs more than a small count.
- A key at or above the limit writes past the array (C leaves it out): test the largest key first if the input is not trusted.
- E needs an array for each thread, F room for a second copy of the keys.
