# Contexts while values change

Problem: Go through a list of small numbers from the last to the first and lower some by one; the choice depends on a sum over later neighbours, which may just have changed.

Search words: trellis, rate-distortion, quantization

## Versions

- **A**: the sum over the neighbours made again for each number
- **B**: the sum made only for numbers that are not zero
- **C** `astcenc-026`: all sums made once in lanes; a change corrects the sums of the numbers that read it
- **D** `jpegturbo-052` + `astcenc-026`: all sums at once if the list is long for the block, else only on demand
- **E** `ffmpeg-030`: each number, once decided, is added to the sums of the numbers that read it
- **F** `svtav1-016`: only the first part of the list (an eighth of the block) is refined. Not exact.

## Go straight to

- shape: few numbers in the block (the list ends in its first 6 percent): The versions lie close together here and change places from case to case.
  - Compiled for plain x86-64: **A**. Gain over B 0.86-1.17x, C 1.13-1.79x, D 0.88-1.06x, E 0.74-1.31x, F 0.79-1.17x. Slower than B in "32 x 32, few numbers, 30 percent change: ns per block" (compiled for plain x86-64), D in "32 x 32, few numbers, 30 percent change: ns per block" (compiled for plain x86-64), E in "32 x 32, few numbers, 0 percent change: ns per block" (compiled for plain x86-64), F in "32 x 32, few numbers, 0 percent change: ns per block" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **E** (`ffmpeg-030`). Gain over A 0.81-1.71x, B 0.82-1.72x, C 1.18-2.0x, D 0.81-1.71x, F 0.82-1.71x. Slower than A in "16 x 16, few numbers, 0 percent change: ns per block" (compiled with AVX-512), B in "16 x 16, few numbers, 0 percent change: ns per block" (compiled with AVX-512), D in "16 x 16, few numbers, 0 percent change: ns per block" (compiled with AVX-512), F in "16 x 16, few numbers, 0 percent change: ns per block" (compiled with AVX-512).
- shape: half full or full blocks; rate: up to 5 percent of the numbers are lowered: **F** (`svtav1-016`). Gain over A 2.8-6.7x, B 2.8-6.7x, C 2.6-5.1x, D 2.7-4.5x, E 2.7-6.0x.
  - If the result must be exact: **C** (`astcenc-026`). Gain over A 1.04-1.50x, B 1.03-1.50x, D 0.81-1.01x, E 1.02-1.33x. Slower than D in "16 x 16, dense start, 0 percent change: ns per block" (compiled for plain x86-64).
- shape: half full or full blocks; rate: 30 percent or more of the numbers are lowered: **F** (`svtav1-016`). Gain over A 2.8-6.2x, B 2.8-6.3x, C 2.2-6.9x, D 2.2-6.8x, E 1.57-6.0x.
  - If the result must be exact: **E** (`ffmpeg-030`). Gain over A 0.94-3.9x, B 0.98-3.9x, C 1.04-1.41x, D 1.01-1.40x.
- Anything else: **E** (`ffmpeg-030`), the best over all measured cases without special needs. Gain over A 0.76-3.9x. Slower than A in "16 x 16, few numbers, 30 percent change: ns per block" (compiled for plain x86-64).

## Notes

- F misses most of the changes in full blocks; use it only if the head of the list carries nearly all of the value.
- The neighbours are clamped to a largest value before the sum: a change above that value must not touch the sums.
- Not exactly the same result: within the numbers that F does not look at; A to E are equal.
