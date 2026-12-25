# Packed half byte counters

Problem: Merge two arrays of 4-bit counters, two in each byte, by the larger value of each pair.

Search words: count-min sketch, nibble, hyperloglog

## Versions

- **A**: a loop over the counters: shift, mask, compare with a branch, put back
- **B** `velox-107`: a loop over the bytes: the upper halves and the lower halves are compared apart and joined again; the compiler makes vectors of it
- **C** `velox-107`: the same split on words of 64 bits, without vectors
- **D** `highway-024`: a table of 64 KB gives the result for each pair of bytes
- **E** `velox-107`: the split with 32 bytes at a time, written with vector instructions. Needs AVX2.
- **F** `dolphin-006`: every counter has a byte of its own, so the larger of two bytes is all there is to do. Needs a storage order of its own. Takes more memory.

## Go straight to

- size: about 16 counters:
  - Compiled for plain x86-64: **B** (`velox-107`). Gain over A 3.7-3.8x, C 1.79x, D 1.79x, E 1.30x.
  - Compiled with AVX-512 allowed: **C** (`velox-107`). Gain over A 2.7-2.8x, B 1.70x, D 1.16-1.18x, E 1.83x.
- size: thousands of counters or more: **E** (`velox-107`). Gain over A 111-239x, B 0.87-1.50x, C 4.1-11x, D 14-17x, F 1.45-3.9x. Slower than B in "2048 counters, in cache, mostly small: ns per counter" (compiled with AVX-512).
  - On a processor without AVX2: **B** (`velox-107`). Gain over A 74-170x, C 6.6-7.5x, D 10-12x, F 1.18-2.9x.
- Anything else: **B** (`velox-107`), the best over all measured cases without special needs. Gain over A 1.60-266x.

## Notes

- Look into the machine code whether the compiler really made vectors of the loop over the bytes.
- The time to bring packed counters into bytes of their own is not measured.
- In the measurement the first version and the one on words are kept from becoming vectors; elsewhere a compiler may turn them into vectors too.
- With about 16 counters one target took many arrays one after the other. Its counters were soon large, and the branch of the first version nearly always went the same way.
