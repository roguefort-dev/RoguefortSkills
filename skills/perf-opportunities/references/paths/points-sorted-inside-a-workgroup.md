# Points sorted inside a workgroup

Problem: A Fourier transform of 4,096 points runs in place in the shared memory of one workgroup, which leaves the points in an order with reversed digits.

Search words: fft, bit reversal, digit reversal, stockham

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: after the load a step of its own sorts the points in shared memory, with barriers around it
- **B** `kfr-040`: the load puts each point into shared memory at its sorted place
- **C** `kfr-040`: the first stage loads straight into registers, and the store writes each point to its sorted place
- **D** `kfr-052`: every stage writes its results a step nearer to their place, so nothing is left to sort

## Go straight to

- size: any: **D** (`kfr-052`). Gain over A 1.80x, B 1.65x, C 1.21x.

## Notes

- See the path `rows-of-a-batch-in-shared-memory` if several rows share a workgroup and the question is where they lie.
- See the path `columns-of-a-matrix-in-shared-memory` if several columns share a workgroup and the question is where they lie.
- See the path `transform-result-in-wrong-order` if the transform takes several passes over device memory.
- See the path `order-of-the-steps-of-a-transform` if a processor computes the transform.
- See the path `transform-inside-a-workgroup` if the question is how many stages run between two trips through shared memory.
- C and D also save the trip through shared memory after the load, so not all of their gain comes from the sorting.
- In D every lane must hold its points in registers while the others write, with a barrier between writing and reading.
- Not exactly the same result: within rounding.
