# Voices mixed by threads into one bus

Problem: Several threads make 64 notes for each block and add them to one output.

Search words: polyphony, audio, reduction, per-thread, lock-free

## Versions

- **A**: a lock is taken for every sample that is added
- **B**: an atomic compare-and-swap for every sample
- **C**: a lock is taken once for a whole note
- **D** `dolphin-297`: a flag of its own as the lock, taken with one atomic exchange for a whole note; who does not get it looks again and again
- **E** `duckdb-137` + `rocksdb-162`: each thread adds its notes to a buffer of its own, with empty space between the buffers; one thread adds the buffers at the end
- **F** `duckdb-137`: the same with buffers that lie directly side by side
- **G** `duckdb-137` + `rocksdb-162`: as E, but at the end the threads add their buffers to each other in pairs

## Go straight to

- threads: one: **F** (`duckdb-137`). Gain over A 1.14-7.7x, B 1.06-4.3x, C 0.98-1.09x, D 0.98-1.01x, E 0.99-1.00x, G 0.98-1.00x.
- threads: 2 or 4; rate: a sample costs about 20 ns before it is added: **F** (`duckdb-137`). Gain over A 1.30-11x, B 1.09-1.50x, C 1.00-1.02x, D 1.00x, E 0.99-1.00x, G 1.00x.
- threads: 8; rate: a sample costs about 20 ns before it is added: **F** (`duckdb-137`). Gain over A 37-40x, B 1.89-4.4x, C 1.03-3.1x, D 1.04-2.4x, E 0.97-0.99x, G 0.96-0.99x.
- threads: 2 or 4; rate: a sample costs about 1 ns before it is added: **F** (`duckdb-137`). Gain over A 55-448x, B 2.8-29x, C 1.04-4.6x, D 1.02-4.0x, E 0.92-0.99x, G 0.91-0.99x.
- threads: 8; rate: a sample costs about 1 ns before it is added: **G** (`duckdb-137` + `rocksdb-162`). Gain over A 94-880x, B 11-39x, C 6.5-9.7x, D 4.8-5.7x, E 0.99-1.17x, F 1.06-1.30x.
- Anything else: **F** (`duckdb-137`), the best over all measured cases without special needs. Gain over A 1.14-693x.

## Notes

- See the path `voices-added-into-one-output` if one thread makes all voices.
- See the path `blocks-kept-in-a-list-by-the-allocator` if the threads change one linked list.
- Measured with blocks of 32 and 512 samples. Each thread had a core of its own, 8 threads on both dies of the processor.
- With 8 threads, blocks of 512 and cheap samples G was 1.14 to 1.20 times as fast as E; elsewhere they lie within 6%.
- D: if a thread loses its core while it holds the flag, the others wait in a loop until it comes back. This was not measured.
- Not exactly the same result: within the rounding of real numbers, which depends on the order of the additions.
