# Ratio of long to short blocks

Problem: A long response runs in short blocks for its beginning and in long blocks for the rest; choose how many short blocks make a long one.

Search words: partitioned convolution, reverb, fft size, cost model

## Versions

- **A** `tan-026` + `tigerbeetle-091`: always 8, and the stages and products of a long block are spread evenly over the next 8 calls
- **B** `speexdsp-060`: no long blocks: the whole response in short ones
- **C** `tan-026` + `tigerbeetle-091` + `r8brain-032`: spread as in A; the ratio is the power of two with the least work by formula 1, where one block size is a candidate too
- **D** `tan-026` + `tigerbeetle-091` + `r8brain-032`: the same with formula 2, which counts transforms as dearer and picks smaller ratios
- **E** `tan-026`: ratio 8; the call that completes a long block does all of its work, so only half as many short blocks are needed at the beginning. Not if no single call may take much longer than the others.
- **F** `tan-026` + `tigerbeetle-091`: ratio 8; the first call does the forward transform, the last one the inverse, and those between share the products

## Go straight to

- use: mean time of a call; size: a response of up to about 20 short blocks: **B** (`speexdsp-060`). Gain over A 1.00-1.81x, C 1.00x, D 1.00x, E 1.54-1.95x, F 1.69-1.80x.
- use: mean time of a call; size: a response of about 75 to 750 short blocks: **A** (`tan-026` + `tigerbeetle-091`). Gain over B 1.13-4.6x, C 0.86-1.00x, D 0.98-1.14x, E 0.89-0.96x, F 1.00-1.02x. Slower than C in "blocks of 64, response of 48000: mean" (compiled with AVX-512), E in "blocks of 64, response of 4800: mean" (compiled for plain x86-64).
- use: mean time of a call; size: a response of about 500 short blocks or more, several seconds long: **C** (`tan-026` + `tigerbeetle-091` + `r8brain-032`). Gain over A 1.17-3.3x, B 3.1-20x, D 1.17-1.46x, E 1.12-4.1x, F 1.14-4.1x.
- use: the slowest call; size: a response of up to about 20 short blocks: **B** (`speexdsp-060`). Gain over A 1.00-2.9x, C 1.00x, D 1.00x, E 6.7-8.6x, F 3.9-4.3x.
- use: the slowest call; size: a response of about 75 to 750 short blocks: **D** (`tan-026` + `tigerbeetle-091` + `r8brain-032`). Gain over A 1.00-1.37x, B 0.94-3.7x, C 1.09-1.37x, E 3.3-5.0x, F 0.95-1.80x.
- use: the slowest call; size: a response of about 500 short blocks or more, several seconds long: **D** (`tan-026` + `tigerbeetle-091` + `r8brain-032`). Gain over A 1.00-2.3x, B 1.96-13x, C 0.91-1.18x, E 4.7-19x, F 0.91-4.2x.
- Anything else: **C** (`tan-026` + `tigerbeetle-091` + `r8brain-032`), the best over all measured cases without special needs. Gain over A 0.85-3.3x. Slower than A in "blocks of 64, response of 48000: slowest" (compiled for plain x86-64).

## Notes

- See the path `long-response-under-a-deadline` if it is open whether the response is cut into parts at all.
- See the path `response-that-changes-with-a-fade` if the response changes while the sound goes on.
- Formula 1, with short blocks of B samples, a response of L and a ratio m: 1.25 * log2(2 m B) + 2 m + (L - 2 m B) / (m B), against L / B for one block size, as long as 2 m B is below L.
- Formula 2: 2 m * ln(2 m B) + 2 L / (m B), as long as m is below L / (8 B).
- The factor in formula 1 was counted for a plain transform of radix 2. A faster transform wants a smaller one.
- Other fixed ratios from 2 to 128 were measured as well: in the mean time formula 1 came close to the best of those whose work is spread.
- Spreading needs a beginning of two long blocks, so that the result of a long block is ready in time.
- Not exactly the same result: within rounding.
