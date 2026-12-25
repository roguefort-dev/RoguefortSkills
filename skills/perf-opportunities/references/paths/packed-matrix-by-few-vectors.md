# Packed matrix by few vectors

Problem: A matrix in packed blocks of 4-bit codes, each block with its scales, is multiplied with 1 to 16 vectors by a kernel.

Search words: dequantize, quantized weights, gguf, gemv

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the loop over the vectors stands outside, so that a lane decodes its row once for each vector
- **B** `ggmlvk-001`: the loop over the vectors stands inside: each word is decoded once and goes into the sums of all vectors
- **C**: a lane for each pair of row and vector, which decodes the row for itself
- **D**: a first dispatch decodes the whole matrix into a buffer of 32-bit floats, a second one multiplies. Takes more memory.

## Go straight to

- size: any: **B** (`ggmlvk-001`). Gain over A 1.11-2.7x, C 1.02-2.6x, D 0.95-5.8x.

## Notes

- See the path `products-of-packed-bytes` if the matrix has whole bytes and the vectors are rounded too.
- See the path `product-of-half-byte-codes` if the processor does the work.
- The sums of all vectors must fit into the registers. With more than 16 vectors take them in groups.
- D decoded the matrix anew in each run. If the floats can stay, only its second dispatch counts, but they take eight times the memory of the codes.
