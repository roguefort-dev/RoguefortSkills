# Restore block order

Problem: Eight threads filter the blocks of a column; the kept rows must stand in the output in the order of the input.

Search words: ordered output, morsel

## Versions

- **A**: each thread filters into buffers of its own, then one thread appends them in order. Needs several free threads.
- **B** `onetbb-064`: a finished block is parked by its number; whoever finishes the block that is due appends all that are ready. Needs several free threads.
- **C** `polars-094`: the finished blocks are put in order, their lengths added up, and all threads copy them to their places. Needs several free threads.
- **D**: each thread counts the rows of its blocks first; a running sum gives the places, and the rows are written there directly. Needs several free threads. Not if the test cannot be done twice, or gives another answer the second time.

## Go straight to

- hits: 5% of the rows are kept: **A**. Gain over B 0.86-8.9x, C 0.88-1.55x, D 1.16-1.76x. Slower than B in "1,000,000 values in blocks of 50,000, 5% kept" (compiled for plain x86-64), C in "16,000,000 values in blocks of 50,000, 5% kept" (compiled with AVX-512).
- hits: half of the rows or all are kept; size: blocks of 1,000: **D**. Gain over A 1.20-2.3x, B 2.5-6.8x, C 1.12-1.83x.
- hits: half of the rows or all are kept; size: a million rows or more in blocks of 50,000: **D**. Gain over A 1.28-3.0x, B 1.25-3.7x, C 1.16-1.70x.
- hits: half of the rows are kept; use: a test that costs some nanoseconds:
  - Compiled for plain x86-64: **C** (`polars-094`). Gain over A 0.93-1.25x, B 0.96-3.2x, D 1.00-1.72x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 1.26-1.54x, B 0.99-4.0x, C 1.05-1.35x.

## Notes

- See the path `threads-filter-into-one-array` if the blocks are not cut before, or the order does not matter.
- See the path `blocks-coded-by-threads-written-in-order` if the blocks go to a file.
- The runs differ by up to two fifths in some cases: test on your own machine if two versions are close. With a million rows in blocks of 50,000, half of them kept, C was ahead of D in one run of four.
- B takes a lock for each block, which costs most with small blocks. It can hand rows on before all blocks are done; the others cannot.
- All buffers were kept from call to call, so taking memory is not part of the time.
- With 5% kept, blocks of 50,000 and a million rows or more, B and C were a little ahead of A in all runs.
- The costly test was four multiplications of 64 bits. D does it twice, which is cheap only where the compiler can count many rows at once, probably the reason for the difference between the two builds.
