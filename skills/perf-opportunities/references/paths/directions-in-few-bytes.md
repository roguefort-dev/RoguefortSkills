# Directions in few bytes

Problem: Store vectors of length 1 in 4 bytes each and get them back.

Search words: octahedral, normal map, quantize, normalize, square root

## Versions

- **A** `bevy-098`: the vector is folded onto a flat square and stored as two numbers of 16 bits
- **B** `jolt-082`: the largest part is left out and rebuilt with a square root; branches choose which part it is
- **C** `jolt-082`: the same, the parts are chosen with masks instead of branches

## Go straight to

- use: vectors are packed: **C** (`jolt-082`). Gain over A 1.09-1.31x, B 5.7-9.2x.
- use: vectors are unpacked into a list: **C** (`jolt-082`). Gain over A 1.07-1.36x, B 1.02-1.46x.
- use: each vector is unpacked and used at once: **C** (`jolt-082`). Gain over A 1.44-1.54x, B 2.0-2.5x.
- Anything else: **C** (`jolt-082`), the best over all measured cases without special needs. Gain over A 1.07-1.54x.

## Notes

- Three plain floats take 12 bytes but no work: they were faster to pack and to read and use, even with 4 million vectors. Pack only if the bytes count.
- Input must have length 1: a zero vector or NaN gives no useful result.
- B is faster than C only if the same vectors, up to about 16,000, come again and again in the same order: the processor then learns its branches.
- The packed bits of A differ from those of B and C: writer and reader must use the same form.
- Not exactly the same result: within a small angle: about a hundredth of a degree at most.
