# Corner of a transform without energy

Problem: Transform a block of samples and keep only the corner with the low frequencies.

Search words: dct, pruned, partial transform, frequency

## Versions

- **A**: all outputs computed, the result turned, then the corner cut out
- **B** `svtav1-125`: only the outputs that lead to the corner computed, in both directions
- **C** `jpegturbo-084`: the block shrunk to half its size by means of 2 x 2 samples, then a small transform. Not exact.

## Go straight to

- size: any: **C** (`jpegturbo-084`). Gain over A 3.6-14x, B 1.70-3.7x.
  - If the result must be exact: **B** (`svtav1-125`). Gain over A 1.75-3.8x.

## Notes

- See the path `corner-of-a-transform` if the energy of the dropped part is needed.
- The measured A also adds up the energy of the rest, a small part of its time.
- C is another picture, not only another rounding: right for a small preview, wrong if a decoder expects the corner of the full transform.
- Not exactly the same result: within the corner of C, which differs by several percent up to half of its size; A and B are equal.
