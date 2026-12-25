# Response that is mostly zero

Problem: Copy a response that is mostly zero to a shared work buffer, apply it to a signal as a weighted sum, and leave the buffer all zero for the next call.

Search words: impulse response, dirty range, fir, leading zeros

## Versions

- **A**: copy, sum and clear over the whole length
- **B** `tan-004`: the producer hands over the first and the last place that is not zero; copy, sum and clear only between them. Not if the code that makes the response cannot tell where it begins and ends.
- **C** `kfr-007`: the same, but each call searches the two places from both ends
- **D**: blocks of 64 values are tested, neighbours are joined to runs, and only the runs are copied, applied and cleared
- **E** `brotli-023`: each value is tested; one that is not zero is multiplied and added to all outputs

## Go straight to

- shape: the values lie in one run; use: many outputs for each response: **B** (`tan-004`). Gain over A 1.63-25x, C 1.01-1.25x, D 0.94-1.63x, E 1.06-4.8x.
  - If the code that makes the response cannot tell where it begins and ends: **C** (`kfr-007`). Gain over A 1.57-20x, D 0.91-1.38x, E 1.04-3.9x.
- shape: the values lie in one run; use: a single output for each response: **B** (`tan-004`). Gain over A 1.51-22x, C 1.25-5.8x, D 1.38-5.9x, E 18-91x.
  - If the code that makes the response cannot tell where it begins and ends: **C** (`kfr-007`). Gain over A 1.04-3.7x, D 0.85-1.12x, E 6.8-17x. Slower than D in "1024 values, one run of 5 percent, 1 output" (compiled with AVX-512).
- shape: two short runs near both ends: **D**. Gain over A 1.34-23x, B 1.46-22x, C 1.54-21x, E 0.81-16x. Slower than E in "1024 values, two runs near the ends, 5 percent, 64 outputs" (compiled for plain x86-64).
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.01-23x.

## Notes

- See the path `mostly-zero-bytes-times-a-small-matrix` if the values that are not zero lie scattered.
- What it costs the producer to note the two places of B is not in the time.
- The time of B and C grows with the distance between the first and the last value. A single far value makes them as slow as A; D stays fast.
- B to D count on a buffer that holds only zeros before each call. Clear exactly the places that were written.
- Not exactly the same result: within rounding.
