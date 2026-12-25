# Result needed in two places

Problem: A kernel computes rows of numbers, which are needed both in the order of the input and in an order that a table gives.

Search words: permutation, scatter, duplicate output

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the kernel writes them in the first order, and a second dispatch copies each row to its other place
- **B** `kfr-040`: the kernel writes each number twice, to both places

## Go straight to

- size: any: **B** (`kfr-040`). Gain over A 1.53x.

## Notes

- See the path `result-copied-to-its-place` if only the second order is needed.
