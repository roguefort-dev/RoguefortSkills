# Bytes gathered into blocks

Problem: A hash takes data in pieces of any length and works on blocks of 64 bytes.

Search words: sha, streaming, block buffer, digest

## Versions

- **A**: each byte is put into the buffer, with a test whether it is full
- **B** `dolphin-315`: as many bytes as fit are copied into the buffer at once; every block goes through it
- **C** `dolphin-315`: a block that was begun is filled, then whole blocks are taken from the input, only the rest is copied
- **D** `dolphin-315` + `highway-067`: the same, the length of the rest is masked to 0 to 63 before the copy
- **E** `dolphin-315` + `highway-067`: the same, the rest is copied by a small loop
- **F** `dolphin-315`: the same as C, the rest is copied with two loads that overlap

## Go straight to

- size: pieces of 1 to 8 bytes: **A**. Gain over B 1.22-1.28x, C 1.09-1.16x, D 1.11-1.33x, E 1.10-1.17x, F 1.07-1.13x.
- size: pieces of 1 to 100 bytes, most of them small: **F** (`dolphin-315`). Gain over A 1.44-1.47x, B 1.13-1.18x, C 1.05x, D 1.06-1.11x, E 1.15-1.17x.
- size: pieces of a whole block or more: **F** (`dolphin-315`). Gain over A 3.6-20x, B 1.45-3.3x, C 1.00-1.14x, D 1.00-1.13x, E 0.92-1.02x.
- Anything else: **F** (`dolphin-315`), the best over all measured cases without special needs. Gain over A 0.88-20x. Slower than A in "pieces of 1 to 8 bytes" (compiled with AVX-512).

## Notes

- See the path `blocks-of-32-for-requests-of-any-size` if whole blocks come in and any number is asked for.
- See the path `batches-through-an-output-buffer` if the receiver takes any number but each call is dear.
- The input of C to F may lie at any address: the block function must read it without alignment.
- Some hashes must keep the last full block back for the end: test the order there.
