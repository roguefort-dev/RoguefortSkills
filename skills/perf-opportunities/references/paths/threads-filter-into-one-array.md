# Threads filter into one array

Problem: Threads test the items of an input and write the converted valid ones into one array without gaps.

Search words: compaction, atomic counter, per-thread

## Versions

- **A**: each valid item takes the next place from a shared counter. Not if the order of the input must be kept.
- **B** `netty-034`: a block of 1,024 items is counted, then all its places are taken from the shared counter at once. Not if the order of the input must be kept.
- **C** `filament-055`: each thread counts its part, a running sum gives the starts, then each writes
- **D** `mold-005` + `filament-055`: the same, but the answers of the test are kept as flags for the second pass
- **E** `embree-013`: each valid item is written to the place of its own number; only if one was missing, all is written again with a running sum
- **F**: each thread writes from the start of its own part, then one thread moves the parts together

## Go straight to

- threads: 1:
  - Compiled for plain x86-64: **F**. Gain over A 1.05-3.5x, B 0.94-1.46x, C 1.10-1.23x, D 1.59-2.4x, E 1.15-2.2x.
  - Compiled with AVX-512 allowed: **B** (`netty-034`). Gain over A 1.10-4.2x, C 1.03-1.87x, D 1.46-2.4x, E 0.97-2.7x, F 0.86-1.37x. Slower than F in "1 threads, 4000000 items, 10% valid" (compiled with AVX-512).
    - If the order of the input must be kept: **F**. Gain over C 1.04-1.77x, D 1.58-2.3x, E 0.88-2.1x. Slower than E in "1 threads, 4000000 items, all valid" (compiled with AVX-512).
- threads: 4 or 8; hits: every item is valid nearly always: **E** (`embree-013`). Gain over A 76-258x, B 1.02-2.1x, C 1.14-1.85x, D 1.74-2.0x, F 0.86-1.13x. Slower than F in "8 threads, 4000000 items, all valid" (compiled for plain x86-64).
- threads: 4 or 8; hits: some or many items are not valid: **C** (`filament-055`). Gain over A 12-140x, B 0.64-1.43x, D 1.00-1.85x, E 0.93-2.1x, F 0.64-6.4x. Slower than B in "4 threads, 20000 items, 10% valid" (compiled with AVX-512), F in "4 threads, 20000 items, 10% valid" (compiled with AVX-512).
- Anything else: **C** (`filament-055`), the best over all measured cases without special needs. Gain over A 0.82-141x. Slower than A in "1 threads, 4000000 items, 10% valid" (compiled with AVX-512).

## Notes

- See the path `threads-partition-an-array` if the other items are kept as well.
- See the path `restore-block-order` if the input is cut into blocks that threads take one after another.
- E and F write by the number of the input item: the output needs room for all items.
- If the test is dear, keep its answers (D) instead of testing twice.
- B and C run the test twice, E too if an item is not valid: the test must give the same answer both times, and the items must not change in between.
- Not exactly the same result: within the order of the output: A and B mix the parts of the threads, the others keep the order of the input.
