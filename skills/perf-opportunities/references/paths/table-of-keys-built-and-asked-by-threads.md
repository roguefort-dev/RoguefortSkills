# Table of keys built and asked by threads

Problem: Join two lists: put the keys of the smaller one into a hash table and look up each key of the larger one.

Search words: hash join, radix partition, build side, chained

## Versions

- **A**: one thread builds the table and looks up all keys
- **B**: each of 8 threads builds the whole table for itself and looks up its part of the keys. Needs several free threads. Takes more memory.
- **C** `postgresql-043`: 8 threads fill one table together with an atomic exchange for each key; when it is full, all read it without a lock. Needs several free threads.

## Go straight to

- size: a table of 1,000 keys, 5,000 keys to look up: **B**. Gain over A 4.1-4.3x, C 1.55-1.58x.
  - On one thread: **A**.
- size: a table of 200,000 keys, a million keys to look up: **C** (`postgresql-043`). Gain over A 5.9-6.0x, B 1.62-1.74x.
  - On one thread: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `parts-and-slots-from-one-hash` if the keys are split into parts already, and each part has a table of its own.
- The threads were awake already. A pool that sleeps costs more at each start.
- All threads must have finished the table before one of them looks up a key.
