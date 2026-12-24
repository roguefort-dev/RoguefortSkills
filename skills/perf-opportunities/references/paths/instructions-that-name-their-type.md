# Instructions that name their type

Problem: Run code whose instructions name a type by a number, when the size of the type stands in a hash table behind a lock.

## Versions

- **A**: each execution takes the lock and looks the type up in the hash table
- **B** `postgresql-103`: all instructions of a function are looked up when the function is translated, before its first run
- **C** `postgresql-103`: each instruction is looked up at its first execution and keeps the answer
- **D** `jemalloc-006`: 256 entries, found by 8 bits of a hash of the type number, are asked before the hash table

## Go straight to

- use: a function runs once: **D** (`jemalloc-006`). Gain over A 1.07-3.0x, B 1.26-14x, C 1.11-3.2x.
- use: a function runs a few times; size: a few dozen types: **D** (`jemalloc-006`). Gain over A 3.8-5.1x, B 1.74-5.7x, C 1.73-1.99x.
- use: a function runs a few times; size: thousands of types: **C** (`postgresql-103`). Gain over A 2.0-2.5x, B 0.94-3.9x, D 1.09-1.53x.
- use: a function runs hundreds of times: **B** (`postgresql-103`). Gain over A 5.7-14x, C 0.82-1.69x, D 1.28-4.7x. Slower than C in "20000 types, 15% executed, 200 runs" (compiled with AVX-512).
- Anything else: **D** (`jemalloc-006`), the best over all measured cases without special needs.

## Notes

- See the path `imports-of-every-new-instance` if the names are looked up once for each start and not for each execution.
- B, C and D keep an answer. They are right only while a type number always means the same type.
- C needs a value that means "not looked up yet" and that no real answer has.
- With several threads, D needs a small table for each thread, and C must write the answer in one step.
- B also looks up the types of instructions that never run. If such a type can be missing or is loaded only when needed, B fails or loads it where A does not; take C.
- The empty entries of D must hold a number that no type has.
