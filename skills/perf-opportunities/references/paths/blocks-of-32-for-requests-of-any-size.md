# Blocks of 32 for requests of any size

Problem: A source gives its items in blocks of up to 32, and callers ask for any number of them.

Search words: buffered reader, read buffer, burst, staging

## Versions

- **A**: each block is written into a buffer of the reader and copied from there to the caller
- **B** `dpdk-095`: what the caller still wants is written straight into the caller's array, only the rest of the block into the buffer. Not if the source can only write a whole block to one place.
- **C** `blake3-034`: a block is written straight to the caller if a full block of 32 has room there, else into the buffer

## Go straight to

- size: requests for a few items (about 4): **C** (`blake3-034`). Gain over A 1.04-1.07x, B 0.89-1.01x. Slower than B in "blocks of 1 to 32, requests for 4" (compiled with AVX-512).
- size: requests for as many items as a block can hold; shape: blocks always full: **C** (`blake3-034`). Gain over A 1.25-1.56x, B 1.00-1.01x.
- size: requests for as many items as a block can hold; shape: blocks partly filled: **B** (`dpdk-095`). Gain over A 1.38-1.52x, C 1.37-1.48x.
  - If the source can only write a whole block to one place: **A**. Gain over C 0.98-1.00x.
- size: requests for the items of several blocks: **C** (`blake3-034`). Gain over A 1.48-2.0x, B 0.85-1.02x. Slower than B in "blocks of 1 to 32, requests for 256" (compiled for plain x86-64).
- size: requests for any number from 1 to 64: **B** (`dpdk-095`). Gain over A 1.10-1.22x, C 1.04-1.16x.
  - If the source can only write a whole block to one place: **A**. Gain over C 0.94-0.98x.
- Anything else: **C** (`blake3-034`), the best over all measured cases without special needs. Gain over A 1.00-2.0x.

## Notes

- See the path `bytes-gathered-into-blocks` for the other direction: pieces of any length come in, whole blocks go out.
- See the path `batches-through-an-output-buffer` if batches go out to a sender.
- In all versions what is left in the buffer is given out first, so the order is the same.
- The source makes each item on its own here, with two operations. If a block is made in one step (a cipher, a decoder of whole blocks), take C.
