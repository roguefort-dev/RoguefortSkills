# Sums of several buffers

Problem: Work out sums of 2 to 8 buffers, some with a gain, that come from a description at run time.

Search words: mixer, bytecode, node graph, interpreter

## Versions

- **A**: a tree of operations: one pass over the samples for each addition and each gain
- **B** `sqlite-129`: the same tree, but with operations for three and four terms and one that multiplies and adds
- **C** `kfr-009`: one loop over the samples that adds all terms at once, compiled for 2 to 8 terms
- **D**: the operations are interpreted for pieces of 64 samples

## Go straight to

- shape: no term has a gain: **B** (`sqlite-129`). Gain over A 1.13-1.38x, C 0.93-1.40x, D 1.50-2.6x.
- shape: about half of the terms have a gain: **C** (`kfr-009`). Gain over A 1.31-2.0x, B 1.12-1.46x, D 1.63-3.4x.
- Anything else: **C** (`kfr-009`), the best over all measured cases without special needs. Gain over A 0.86-2.0x. Slower than A in "2 to 4 plain terms, blocks of 64" (compiled with AVX-512).

## Notes

- See the path `many-inputs-mixed-into-one-buffer` if only plain inputs are mixed.
- See the path `formula-over-arrays` if the formula is known when the program is compiled.
- All versions add the terms in the same order, and here a multiply-and-add rounds twice, so floats give the same bits. An instruction that rounds only once gives slightly other sums.
