# Small records shared by threads

Problem: Several threads report numbers, and one shared record keeps the best of them.

Search words: compare-and-swap, thread-local, reduction, contention

## Versions

- **A**: the lock of the record is taken for each report
- **B** `haproxy-118` + `ppsspp-159`: the number is compared without the lock; only a better one takes the lock and is compared again
- **C** `mold-075`: an atomic maximum for each report. Not if more than one word belongs to the best number.
- **D** `mold-075` + `libuv-044`: the number is compared by a plain load, and only a better one makes the atomic maximum. Not if more than one word belongs to the best number.
- **E**: each thread keeps its own best number, and they are compared at the end. Not if the best number so far must be known while the threads still work.

## Go straight to

- threads: one: **E**. Gain over A 1.09-2.7x, B 0.91-2.7x, C 1.01-1.91x, D 0.91-1.91x.
  - If the best number so far must be known while the threads still work: **D** (`mold-075` + `libuv-044`). Gain over A 1.02-2.5x, B 0.93-1.40x, C 0.95-1.74x.
    - If more than one word belongs to the best number: **B** (`haproxy-118` + `ppsspp-159`). Gain over A 1.00-2.5x.
- threads: several; rate: few reports are better: **B** (`haproxy-118` + `ppsspp-159`). Gain over A 2.2-479x, C 2.7-92x, D 0.78-1.54x, E 0.78-1.10x. Slower than D in "best value, 8 threads, rarely better" (compiled with AVX-512), E in "best value, 8 threads, rarely better" (compiled with AVX-512).
- threads: several; rate: most reports are better: **E**. Gain over A 109-463x, B 78-100x, C 23-131x, D 22-81x.
  - If the best number so far must be known while the threads still work: **D** (`mold-075` + `libuv-044`). Gain over A 4.9-5.7x, B 1.18-3.8x, C 1.03-1.61x.
    - If more than one word belongs to the best number: **B** (`haproxy-118` + `ppsspp-159`). Gain over A 1.31-4.9x.
- Anything else: **B** (`haproxy-118` + `ppsspp-159`), the best over all measured cases without special needs. Gain over A 1.00-479x.

## Notes

- See the path `mark-set-by-many-threads` if the threads only leave a mark.
- See the path `count-from-many-threads` if the threads count.
- The load outside of the lock must be an atomic one, and it must not follow a pointer that another thread can free.
- If other data is published together with the number, the plain load needs acquire order.
