# Same float sum on any threads

Problem: Add up a long list of floats on several threads so that the sum has the same bits for any number of threads.

Search words: reproducible, deterministic, parallel, reduction

## Versions

- **A**: the list is cut into as many parts as there are threads. Not if the last digits must not depend on the number of threads.
- **B** `opencv-121`: always 16 parts, which are shared out among the threads; one thread adds the 16 sums in order
- **C** `opencv-121`: the same with 64 parts
- **D** `opencv-121`: 64 parts, which the threads take one after the other from a common counter
- **E** `eigen-005`: blocks of 4,096 numbers, shared out among the threads; their sums are added in pairs, then the pairs in pairs

## Go straight to

- size: about 4,000 numbers; threads: one: **E** (`eigen-005`). Gain over A 1.00-1.02x, B 1.10-1.24x, C 1.78-2.1x, D 2.4-2.7x.
- size: about 4,000 numbers; threads: 4 to 6: **B** (`opencv-121`). Gain over A 0.93-0.98x, C 1.18-1.22x, D 4.4-4.7x, E 1.17-1.28x.
- size: 100,000 numbers or more; threads: 1 to 6: **E** (`eigen-005`). Gain over A 0.94-1.22x, B 0.99-1.21x, C 0.99-1.39x, D 0.97-2.1x.
- use: the error counts more than the time (fewest billionths): **E** (`eigen-005`). Gain over A 3.3-8159x, B 1.00-198x, C 2.5-21x, D 2.5-21x.
- Anything else: **E** (`eigen-005`), the best over all measured cases without special needs. Gain over A 0.74-1.22x. Slower than A in "4096 numbers, 4 threads" (compiled for plain x86-64).

## Notes

- See the path `sum-of-floats` if one thread adds up the list.
- The threads were awake and waiting, each on a core of its own. Starting or waking threads for each sum comes on top.
- The sum inside a part must be fixed too: always the same number of lanes, on every processor.
- Let each thread write its sums to cache lines of its own.
- No more threads can help than there are parts: 16 in B. In E a list of up to 4,096 numbers is one block, so one thread does all the work.
- Do not cut a list of about 4,000 numbers: one thread took about half the time of 4 or 6. The case with 4 to 6 threads is for a caller that has to use them.
- Not exactly the same result: within rounding; the sum of A changes with the number of threads, the others do not.
