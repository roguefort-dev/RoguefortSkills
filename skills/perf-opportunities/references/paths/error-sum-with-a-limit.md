# Error sum with a limit

Problem: Find the candidate with the smallest sum of squared errors against one block.

Search words: ssd, motion search, distance

## Versions

- **A**: every sum is added up to its end
- **B**: a test against the best sum so far after every 8 items
- **C** `x264-005`: the sum starts with the fixed cost of the candidate, a test after every 8 items
- **D** `x264-005`: the same with a test after every 32 items
- **E** `astcenc-032`: one test after a quarter of the items
- **F** `astcenc-032`: two tests at fixed places
- **G** `faiss-008`: one test after a quarter, with a lower limit for the rest from stored lengths
- **H** `x264-067` + `x264-065`: four candidates against one load of the block, 8 lanes, no test. Needs AVX2.

## Go straight to

- size: about 36 items: **H** (`x264-067` + `x264-065`). Gain over A 1.22-1.60x, B 1.19-4.2x, C 1.17-4.3x, D 1.57-2.8x, E 1.02-2.0x, F 1.04-2.4x, G 1.13-2.3x.
  - On a processor without AVX2: **A**. Gain over B 0.80-2.6x, C 0.82-2.7x, D 1.31-1.75x, E 0.76-1.28x, F 0.73-1.51x, G 0.84-1.43x. Slower than B in "36 items, near to far: ns per candidate" (compiled for plain x86-64), C in "36 items, near to far: ns per candidate" (compiled for plain x86-64), E in "36 items, near to far: ns per candidate" (compiled for plain x86-64), F in "36 items, near to far: ns per candidate" (compiled for plain x86-64), G in "36 items, near to far: ns per candidate" (compiled for plain x86-64).
- size: about 144 items; order: most candidates are far off and a good one comes first: **C** (`x264-005`). Gain over A 2.2-4.0x, B 0.94-1.20x, D 1.74-2.6x, E 1.42-2.2x, F 1.17-1.47x, G 1.50-2.3x, H 1.81-2.4x.
- size: about 144 items; order: any other: **H** (`x264-067` + `x264-065`). Gain over A 1.17-1.72x, B 0.96-5.4x, C 0.91-5.3x, D 1.05-3.1x, E 0.82-1.90x, F 0.75-2.1x, G 0.85-1.94x. Slower than E in "144 items, near to far: ns per candidate" (compiled with AVX-512), F in "144 items, near to far: ns per candidate" (compiled with AVX-512), G in "144 items, near to far: ns per candidate" (compiled with AVX-512).
  - On a processor without AVX2: **A**. Gain over B 0.59-3.1x, C 0.54-3.1x, D 0.74-1.83x, E 0.60-1.11x, F 0.48-1.21x, G 0.63-1.14x. Slower than B in "144 items, near to far: ns per candidate" (compiled for plain x86-64), C in "144 items, near to far: ns per candidate" (compiled for plain x86-64), D in "144 items, near to far: ns per candidate" (compiled for plain x86-64), E in "144 items, near to far: ns per candidate" (compiled for plain x86-64), F in "144 items, near to far: ns per candidate" (compiled for plain x86-64), G in "144 items, near to far: ns per candidate" (compiled for plain x86-64).
- size: about 1,000 items; order: candidates from near to far: **F** (`astcenc-032`). Gain over A 2.8-3.3x, B 1.42-1.79x, C 1.29-1.67x, D 0.97-1.09x, E 1.39-1.40x, G 1.39-1.44x, H 1.36-1.93x.
- size: about 1,000 items; order: all far off, all about equal, or the error at the end: **H** (`x264-067` + `x264-065`). Gain over A 1.68-2.1x, B 2.1-6.0x, C 2.1-6.0x, D 1.25-3.7x, E 1.26-2.1x, F 0.98-2.2x, G 1.12-2.1x.
  - On a processor without AVX2: **F** (`astcenc-032`). Gain over A 0.96-1.52x, B 1.71-2.8x, C 1.71-2.8x, D 1.15-1.73x, E 0.98-1.16x, G 0.99-1.08x.
- Anything else: **F** (`astcenc-032`), the best over all measured cases without special needs. Gain over A 0.58-3.3x. Slower than A in "36 items, all about equal: ns per candidate" (compiled with AVX-512).

## Notes

- See the path `sum-that-is-compared-with-a-limit` if the sum has cheap and expensive terms and a fixed limit.
- Carry the best sum of an earlier search in as the first limit (`x264-013`): the tests pay only with a good limit.
- The same result holds for whole numbers. With other floats another order of additions changes the last digits, and the limit from stored lengths (G) needs a small margin.
