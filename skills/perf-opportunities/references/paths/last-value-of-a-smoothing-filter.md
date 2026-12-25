# Last value of a smoothing filter

Problem: Run a filter that keeps a part of its old value over a block of samples, when only the value at the end is needed.

Search words: one-pole, iir, closed form, recursive filter

## Versions

- **A** `opus-058`: one sample after the other in 32-bit numbers
- **B**: one sample after the other in 64-bit numbers
- **C** `csound-053`: 4 sums side by side that are joined with their weights at the end
- **D** `csound-053`: 8 sums side by side
- **E** `csound-053`: 16 sums side by side
- **F** `csound-053`: the weight of each sample stands in a table; 8 sums side by side. Not if the factor changes all the time.
- **G** `csound-053`: the table with 32 sums side by side. Not if the factor changes all the time.
- **H** `cmsisdsp-034`: the recursion written out for four steps at once
- **I** `cmsisdsp-034`: the recursion written out for sixteen steps at once

## Go straight to

- size: blocks of about 16 samples: **C** (`csound-053`). Gain over A 1.94-4.9x, B 2.4-4.9x, D 1.13-1.41x, E 2.3-2.5x, F 1.11-1.16x, G 1.58-1.78x, H 1.12-1.56x, I 1.65-1.83x.
- size: blocks of about 64 samples: **F** (`csound-053`). Gain over A 5.5-12x, B 6.0-12x, C 1.10-1.52x, D 1.17-1.31x, E 1.64-2.1x, G 1.86-2.1x, H 1.92-3.3x, I 1.73-2.9x.
  - If the factor changes all the time: **D** (`csound-053`). Gain over A 4.7-10x, B 5.1-10x, C 0.91-1.18x, E 1.40-1.68x, H 1.65-2.7x, I 1.47-2.3x.
- size: blocks of about 1,000 samples:
  - Compiled for plain x86-64: **F** (`csound-053`). Gain over A 15x, B 15x, C 2.1x, D 1.26x, E 1.10x, G 0.99-1.05x, H 3.7-3.8x, I 1.94-1.95x.
    - If the factor changes all the time: **E** (`csound-053`). Gain over A 13-14x, B 13-14x, C 1.87x, D 1.14x, H 3.4x, I 1.76-1.77x.
  - Compiled with AVX-512 allowed: **E** (`csound-053`). Gain over A 19-20x, B 19-20x, C 2.7x, D 1.39x, F 1.16-1.20x, G 0.94-0.98x, H 4.9-5.0x, I 2.7x.
- Anything else: **D** (`csound-053`), the best over all measured cases without special needs. Gain over A 1.49-14x.

## Notes

- See the path `second-order-recursion-on-a-signal` if every output of a second-order filter is needed.
- One table, made for the longest block, serves all shorter ones: its last weights are used.
- Not exactly the same result: within rounding errors.
