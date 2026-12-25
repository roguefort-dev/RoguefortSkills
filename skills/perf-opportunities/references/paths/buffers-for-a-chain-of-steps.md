# Buffers for a chain of steps

Problem: A block of numbers goes through a chain of steps, and each step writes its result into a buffer.

Search words: in-place, ping-pong

## Versions

- **A**: a new buffer for each step and call
- **B** `duckdb-078`: a buffer for each step, kept from call to call
- **C** `kfr-042`: the buffer of the caller and one more take turns; the first is chosen so that the last step ends in that of the caller. Not if the length of a result is not known before its step runs.
- **D** `kfr-042`: two buffers take turns, each as large as the largest result that lands in it. Not if the length of a result is not known before its step runs.

## Go straight to

- size: any; use: time counts:
  - Compiled for plain x86-64: **B** (`duckdb-078`). Gain over A 1.15-11x, C 0.71-1.14x, D 0.83-1.05x. Slower than C in "8 steps of equal length, 16384 samples, ns for each number written" (compiled for plain x86-64), D in "8 steps of equal length, 16384 samples, ns for each number written" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D** (`kfr-042`). Gain over A 1.45-8.0x, B 1.02-1.33x, C 0.96-1.28x.
    - If the length of a result is not known before its step runs: **B** (`duckdb-078`). Gain over A 1.32-7.4x.
- size: any; use: memory counts (fewest KB): **D** (`kfr-042`). Gain over A 1.29-4.0x, B 1.29-4.0x, C 1.00-1.33x.
  - If the length of a result is not known before its step runs: **A**. Gain over B 1.00x.

## Notes

- Kept buffers belong to one chain at a time: two threads need two sets.
- In C the buffer of the caller must hold the largest result that lands in it, not only the last one.
