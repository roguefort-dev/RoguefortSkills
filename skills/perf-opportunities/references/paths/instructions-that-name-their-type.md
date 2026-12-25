# Instructions that name their type

Problem: Run code whose instructions name a type by a number, when the size of the type stands in a hash table behind a lock.

Search words: generics, inline cache, type size

## Versions

- **A**: each execution takes the lock and looks the type up in the hash table
- **B** `postgresql-103`: all instructions of a function are looked up when the function is translated, before its first run
- **C** `postgresql-103`: each instruction is looked up at its first execution and keeps the answer
- **D** `jemalloc-006`: 256 entries, found by 8 bits of a hash of the type number, are asked before the hash table

## Go straight to

- use: a function runs once: **D** (`jemalloc-006`). Gain over A 0.83-1.95x, B 1.09-8.7x, C 0.90-2.1x. Slower than A in "20000 types, 100% executed, 1 runs" (compiled for plain x86-64).
- use: a function runs a few times; size: a few dozen types: **D** (`jemalloc-006`). Gain over A 2.3-3.0x, B 1.28-3.7x, C 1.48-1.59x.
- use: a function runs a few times; size: thousands of types: **C** (`postgresql-103`). Gain over A 1.56-1.90x, B 0.87-3.2x, D 1.18-1.57x. Slower than B in "20000 types, 100% executed, 5 runs" (compiled for plain x86-64).
- use: a function runs hundreds of times: **B** (`postgresql-103`). Gain over A 4.5-8.0x, C 0.94-1.43x, D 1.68-3.4x.
- Anything else: **C** (`postgresql-103`), the best over all measured cases without special needs. Gain over A 0.87-6.0x. Slower than A in "40 types, 15% executed, 1 runs" (compiled with AVX-512).

## Notes

- See the path `imports-of-every-new-instance` if the names are looked up once for each start and not for each execution.
- B, C and D keep an answer. They are right only while a type number always means the same type.
- C needs a value that means "not looked up yet" and that no real answer has.
- With several threads, D needs a small table for each thread, and C must write the answer in one step.
- B also looks up the types of instructions that never run. If such a type can be missing or is loaded only when needed, B fails or loads it where A does not; take C.
- The empty entries of D must hold a number that no type has.
