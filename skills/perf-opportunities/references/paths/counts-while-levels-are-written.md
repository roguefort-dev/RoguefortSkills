# Counts while levels are written

Problem: Count how often each of a few small values (0 to 1, or 0 to 7) occurs in a list of 16-bit numbers.

Search words: mode, frequency

## Versions

- **A**: one table of counters
- **B** `zstd-119`: four tables in turn, added up at the end
- **C**: one pass for each value, equal numbers added to a counter of 64 bits
- **D** `highway-073`: one pass for each value, with counters of 16 bits that are emptied before they can overflow
- **E** `zlibng-051`: for each number a row of eight lanes with a single 1 is added to eight counters
- **F** `highway-073`: the sum of the numbers is the count of the ones, the rest are zeros. Not if values above 1 can occur.

## Go straight to

- size: two values: **D** (`highway-073`). Gain over A 11-51x, B 8.9-52x, C 1.29-5.8x, E 7.6-19x, F 0.87-1.05x. Slower than F in "1000 levels of 0 to 1, in runs, count" (compiled with AVX-512).
- size: eight values: **D** (`highway-073`). Gain over A 1.48-5.4x, B 1.20-7.5x, C 1.25-7.1x, E 1.14-3.3x.
- Anything else: **D** (`highway-073`), the best over all measured cases without special needs. Gain over A 1.48-51x.

## Notes

- See the path `levels-packed-and-counted` if the list is also written in packed form.
- See the path `values-of-one-byte-counted` if all 256 values of a byte can occur.
- See the path `bytes-counted-into-uneven-bins` if the bytes exist already and are counted in a few wide bins.
- The passes for each value give the last count as what is left over: a value outside of the range would be counted there.
- The time of C and D grows with the number of values.
