# Memory of shared buffers

Problem: Add up the memory of many slices, where several slices share a buffer that counts once.

Search words: memory accounting, last seen

## Versions

- **A**: a hash set of the library with the addresses seen so far
- **B**: a hash set of its own: open addressing, the hash is one multiplication
- **C**: a list of the addresses seen, searched from the start
- **D**: all addresses in an array, sorted, repeats dropped
- **E** `datafusion-130`: room for 16 addresses on the stack, searched one by one; only the 17th opens a set of the library
- **F** `datafusion-130`: room for 16 addresses on the stack; only the 17th opens a hash set of its own

## Go straight to

- size: up to about 64 slices of up to 16 buffers: **F** (`datafusion-130`). Gain over A 2.1-15x, B 1.17-5.4x, C 1.32-4.8x, D 2.2-9.7x, E 0.95-1.15x.
- size: about 64 slices of up to 64 buffers, few of them shared: **C**. Gain over A 1.75-4.2x, B 1.22-2.0x, D 1.39-2.3x, E 1.78-4.2x, F 1.01-1.58x.
- size: thousands of slices of up to 16 buffers; order: the buffers come in the same turn again and again:
  - Compiled for plain x86-64: **E** (`datafusion-130`). Gain over A 5.7x, B 1.88x, C 1.23x, D 4.0x, F 1.10x.
  - Compiled with AVX-512 allowed: **F** (`datafusion-130`). Gain over A 8.6x, B 2.9x, C 1.20x, D 5.9x, E 1.26x.
- size: thousands of slices of up to 16 buffers; order: mixed: **B**. Gain over A 2.5x, C 2.0-2.7x, D 1.71-1.77x, E 2.0-2.3x, F 1.97-2.4x.
- size: thousands of slices of thousands of buffers: **B**. Gain over A 1.10-2.8x, C 5.0-30x, D 1.19-2.0x, E 1.11-2.7x, F 0.99-1.04x.
- Anything else: **F** (`datafusion-130`), the best over all measured cases without special needs. Gain over A 1.05-15x.

## Notes

- Compare the address of the buffer, not of the slice. Two buffers can have the same address only if one was freed meanwhile.
