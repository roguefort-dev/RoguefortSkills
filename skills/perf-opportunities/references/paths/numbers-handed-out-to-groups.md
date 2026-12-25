# Numbers handed out to groups

Problem: Give each selected item in groups of eight a number of its own from one counter that all threads share.

Search words: append buffer, compute shader

## Versions

- **A**: a lock around the counter for each item
- **B**: an atomic addition for each item
- **C** `ffx-045`: the selected items of a group are counted, one atomic addition takes that many numbers, and they are shared out in the group
- **D** `filament-055`: each thread first counts all its selected items; sums of these counts give each thread its own range of numbers. Not if numbers are needed before all groups are there.

## Go straight to

- threads: one; hits: 1 item of 8 is selected: **B**. Gain over A 1.21-1.26x, C 1.06-1.09x, D 1.12-1.23x.
- threads: one; hits: half of the items or more are selected:
  - Compiled for plain x86-64: **C** (`ffx-045`). Gain over A 1.35-9.1x, B 1.10-4.9x, D 0.97-1.05x.
  - Compiled with AVX-512 allowed: **D** (`filament-055`). Gain over A 1.37-13x, B 1.10-6.8x, C 0.99-1.37x.
    - If numbers are needed before all groups are there: **C** (`ffx-045`). Gain over A 1.38-9.4x, B 1.11-5.0x.
- threads: eight: **D** (`filament-055`). Gain over A 101-1784x, B 7.1-161x, C 3.5-24x.
  - If numbers are needed before all groups are there: **C** (`ffx-045`). Gain over A 12-73x, B 0.86-6.6x. Slower than B in "numbers, 8 threads, 1 of 8 selected: ns per item" (compiled with AVX-512).
- Anything else: **C** (`ffx-045`), the best over all measured cases without special needs. Gain over A 1.11-73x.

## Notes

- See the path `largest-value-of-all-threads` if the threads share a largest value and not a counter.
- D gives the same numbers in every run.
- Not exactly the same result: within the order: each number is given once, but which thread gets which numbers is open.
