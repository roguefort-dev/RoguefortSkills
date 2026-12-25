# Wide matrix packed in slices

Problem: Multiply by a wide matrix that must be packed into panels first.

Search words: gemm, matrix multiply, blas

## Versions

- **A**: the whole block is packed, then all panels are used
- **B** `kfr-012`: each panel is packed and used at once by the first rows; later rows find it packed
- **C** `kfr-012`: the same with three panels at a time
- **D** `faiss-068`: each panel is packed into one small buffer, used and overwritten; only if all rows are one block

## Go straight to

- size: any: **A**. Gain over B 0.99-1.06x, C 1.00-1.03x, D 1.00-1.08x.

## Notes

- See the path `packing-of-a-product-in-blocks` if the same matrix is packed again and again.
- See the path `threads-on-a-wide-or-square-product` if the product is shared among threads.
- The one small buffer saves the memory of the packed block, but with few rows it was a little slower in every run. Apart from that the versions take nearly the same time, so choose by memory.
