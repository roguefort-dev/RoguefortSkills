# Packed parts one after another

Problem: Unpack a file that holds several packed parts one behind the other, when only the decoder finds the end of a part.

Search words: gzip, concatenated, multi-member, streaming

## Versions

- **A**: the decoder gets a copy of all that is left, stops at the end of a part and hands back the rest as a new copy
- **B** `cpython-044`: the first part gets everything, later ones small portions that double in size
- **C** `cpython-044`: small portions that double, also for the first part
- **D**: portions of 512 bytes
- **E**: portions of 8 KB
- **F** `envoy-064`: the decoder reads the input where it lies and returns how much it used. Not if the decoder insists on a copy of its input.

## Go straight to

- shape: 1 part: **E**. Gain over A 1.04-1.05x, B 1.04-1.10x, C 1.00-1.09x, D 1.02-1.05x, F 0.93-0.97x.
- shape: many parts: **F** (`envoy-064`). Gain over A 1.46-7.5x, B 1.18-1.30x, C 1.06-1.26x, D 1.04-1.17x, E 1.06-1.46x.
  - If the decoder insists on a copy of its input: **D**. Gain over A 1.40-6.5x, B 1.07-1.15x, C 1.00-1.10x, E 0.99-1.26x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.00-6.5x.

## Notes

- If the last part is cut off, B to E ask for more bytes forever: stop with an error when the input ends before the part does.
