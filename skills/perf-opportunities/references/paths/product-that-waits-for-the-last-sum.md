# Product that waits for the last sum

Problem: Compute a hash or a polynomial of the form h = (h + block) * r over many blocks.

Search words: horner, polynomial hash, dependency chain, interleave

## Versions

- **A**: one block after the other: every product waits for the one before
- **B** `mold-047`: four blocks in one step with stored powers of r; the product that needs the last h comes first in the sum
- **C** `mold-047` + `ffmpeg-095`: the same, but the product that needs the last h is added last
- **D** `mold-047` + `highway-039`: four blocks in one step; the four products are added in two pairs
- **E** `mold-047` + `ffmpeg-095`: eight blocks in one step, and the product that needs the last h is added last
- **F** `redis-116`: four sums side by side, each multiplied by the fourth power of r; they are joined at the end

## Go straight to

- size: any: **E** (`mold-047` + `ffmpeg-095`). Gain over A 4.0-7.6x, B 1.39-5.2x, C 1.15-1.97x, D 1.35-3.7x, F 1.26-3.2x.

## Notes

- Measured with 256 blocks and more. The powers of r have to be made once for each r; that was not timed, and for a few blocks it can cost more than it saves.
- The whole numbers are taken modulo 2^61 - 1. The sum of all products of a step must fit in 128 bits before the remainder is taken; check this for your own modulus.
- The versions for floats use fused multiply-add. A compiler keeps the order of additions of floats as it is written, but may change that of whole numbers.
- The number of blocks must be a multiple of the step; handle the rest one by one.
- Not exactly the same result: within rounding for floats; whole numbers give the same result.
