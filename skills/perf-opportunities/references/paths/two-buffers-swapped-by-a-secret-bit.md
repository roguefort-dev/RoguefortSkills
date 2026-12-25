# Two buffers swapped by a secret bit

Problem: Swap two buffers or leave them as a secret bit says, without showing by time or addresses which of both was done.

Search words: conditional swap, side channel, cswap, montgomery ladder

## Versions

- **A**: byte by byte with a mask from the bit; the mask is hidden from the compiler for each byte
- **B** `boringssl-065`: byte by byte; the mask is hidden from the compiler once before the loop
- **C** `netty-097`: eight bytes at a time; the mask is hidden for each step
- **D** `netty-097` + `boringssl-065`: eight bytes at a time; the mask is hidden once
- **E** `netty-097` + `boringssl-065`: 32 bytes at a time; the mask is hidden once. Needs AVX2.

## Go straight to

- size: any: **E** (`netty-097` + `boringssl-065`). Gain over A 5.0-36x, B 0.85-1.86x, C 1.44-4.7x, D 0.69-1.92x. Slower than B in "1000 bytes" (compiled with AVX-512), D in "1000 bytes" (compiled with AVX-512).
  - On a processor without AVX2: **B** (`boringssl-065`). Gain over A 5.0-19x, C 1.37-2.5x, D 1.03-1.19x.

## Notes

- See the path `row-of-a-table-read-in-secret` if one of several rows is read.
- See the path `equality-of-secret-bytes` if two secret byte strings are compared.
- A branch on the bit, or two pointers that are chosen by it (`duckstation-301`), takes less time but shows the bit by its time or by the addresses that are read. Take them only if the bit is no secret.
- Look at the machine code of each compiler and each version of it: it may still turn the mask into a branch.
- The bit must be exactly 0 or 1. Any other number makes a wrong mask, and both buffers are spoiled.
