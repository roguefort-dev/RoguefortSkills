# Tree search by several threads

Problem: Search a game tree with alpha-beta and a table of results on several threads.

Search words: shared cache, parallel search, lazy smp

## Versions

- **A**: the moves at the root are divided into fixed parts; each thread has a table and a best value of its own. Needs several free threads.
- **B**: one thread searches the whole tree
- **C** `rayon-014`: the threads take the moves at the root from one queue and share the best value; each has a table of its own. Needs several free threads.
- **D** `rayon-014`: the same queue, but all threads use one table. Needs several free threads.
- **E** `stockfish-122`: every thread searches the whole tree, with the moves in another order; they only share one table. Needs several free threads.
- **F** `rayon-014`: the same fixed parts and tables, but all threads share the best value so far. Needs several free threads.

## Go straight to

- size: many moves at the root (14 here): **D** (`rayon-014`). Gain over A 1.48-2.3x, B 1.55-3.7x, C 1.41-2.0x, E 1.01-1.24x, F 1.45-2.4x.
  - On one thread: **B**.
- size: fewer moves at the root than threads (3 moves here); threads: 4 or 8: **E** (`stockfish-122`). Gain over A 1.47-2.4x, B 2.1-3.5x, C 1.45-2.4x, D 1.14-1.91x, F 1.37-2.3x.
  - On one thread: **B**.
- size: few moves at the root (3 here); threads: 2: **D** (`rayon-014`). Gain over A 1.17x, B 1.47x, C 1.15-1.16x, E 1.05x, F 1.17x.
  - On one thread: **B**.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.64-0.96x. Slower than A in "costly last states, 8 threads" (compiled for plain x86-64).

## Notes

- Each search was run eleven times and the middle time taken, because the work itself differs from run to run.
- The shared table needs no lock: an entry is two words, and the key is stored mixed with the data, so an entry that was half written by another thread is not accepted.
- Sharing the best value alone gained little here. With many moves at the root most of the gain comes from the common table: the threads look at far fewer states.
- Not exactly the same result: within the number of states that are looked at; the value of the root is the same.
