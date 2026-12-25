# Values stored until the rest fits

Problem: Too many values are alive at once: choose values to be stored in memory, the one with the largest gain for its cost first, until the rest fits into the registers.

Search words: spill, register pressure, linear scan, register allocation

## Versions

- **A**: after each choice the gain of every value is computed anew
- **B** `zstd-041`: four values are chosen, then the gains are computed anew. Not if the stored values must be as cheap as those the start chooses.
- **C** `zstd-041`: sixteen values are chosen, then the gains are computed anew. Not if the stored values must be as cheap as those the start chooses.
- **D** `faiss-015`: after a choice only the counts along the stored value change, and with them the gains of the values alive there

## Go straight to

- size: about 300 values, 64 registers; use: time: **C** (`zstd-041`). Gain over A 2.4-2.5x, B 1.32-1.38x, D 4.3-4.7x.
  - If the stored values must be as cheap as those the start chooses: **A**. Gain over D 1.81-1.85x.
- size: about 300 values with 16 registers, or 2,000 values; use: time: **C** (`zstd-041`). Gain over A 2.3-3.4x, B 1.27-1.44x, D 1.08-2.1x.
  - If the stored values must be as cheap as those the start chooses: **D** (`faiss-015`). Gain over A 1.10-3.1x.
- size: 10,000 values; use: time: **D** (`faiss-015`). Gain over A 4.3x, B 1.76-1.78x, C 1.15-1.16x.
- size: any; use: the stored values should be cheap (fewest cost): **A**. Gain over B 1.01-1.10x, C 1.06-1.40x, D 1.00x.
- Anything else: **D** (`faiss-015`), the best over all measured cases without special needs. Gain over A 0.54-4.3x. Slower than A in "300 values, 64 registers" (compiled with AVX-512).

## Notes

- See the path `values-in-few-registers` if the choice is made while the code is written, one instruction after the other.
- See the path `order-of-steps-with-few-registers` if the steps can still change places.
- The groups choose dearer values than the start, and larger groups dearer ones than small groups. Groups of 64 were hardly faster than groups of 16 and chose worse.
- The version that changes only counts needs a list of the values alive at each place. Making it is in the time.
- Not exactly the same result: within the cost of the stored values: the start and the version that changes only counts choose alike, the groups choose a little worse.
