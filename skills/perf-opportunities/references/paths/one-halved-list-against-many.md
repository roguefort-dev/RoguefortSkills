# One halved list against many

Problem: Compute the dot products of one list of bfloat16 numbers with many other lists.

Search words: packing, transpose, bf16, half precision

## Versions

- **A**: the shared list is widened into a new array for each of the others
- **B** `jolt-035` + `openblas-042`: the shared list is widened once, before the loop over the others
- **C** `jolt-035` + `openblas-042`: the same from 3 uses on; for fewer uses as in A

## Go straight to

- use: a single other list: **A**. Gain over B 1.00-1.02x, C 1.00-1.01x.
- use: 2 or more other lists: **B** (`jolt-035` + `openblas-042`). Gain over A 1.43-4.7x, C 0.97-1.61x.
- Anything else: **B** (`jolt-035` + `openblas-042`), the best over all measured cases without special needs. Gain over A 0.98-4.7x.

## Notes

- See the path `dot-of-halved-floats` if both lists are used only once.
