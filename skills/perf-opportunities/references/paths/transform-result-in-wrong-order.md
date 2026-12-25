# Transform result in wrong order

Problem: A Fourier transform on the device takes two passes over device memory, and a transposition is needed to put the result in order.

Search words: fft, reorder, shared memory

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a third pass at the end transposes, in tiles of 16 through shared memory
- **B**: the pass that transposes stands at the start
- **C**: at the end, with tiles of 32
- **D**: at the start, with tiles of 32
- **E** `kfr-040`: the last pass of the transform writes each point straight to its final place
- **F** `kfr-040`: the first pass writes its columns as rows, so that the second one can load columns and store them in order

## Go straight to

- size: any: **F** (`kfr-040`). Gain over A 1.10-1.59x, B 1.10-1.57x, C 1.12-1.61x, D 1.12-1.45x, E 0.97-1.06x.

## Notes

- See the path `points-sorted-inside-a-workgroup` if the whole transform runs in one workgroup.
- See the path `matrix-transposed-on-a-device` if the transposition is needed for itself.
- E and F need an output buffer that is not the input buffer of the same pass.
- Let each workgroup take several neighbouring rows or columns, because one side of the pass jumps through memory.
- Not exactly the same result: within rounding.
