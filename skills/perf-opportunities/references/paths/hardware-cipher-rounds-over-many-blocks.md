# Hardware cipher rounds over many blocks

Problem: Encrypt blocks of 16 bytes that do not depend on each other with the AES instructions of the processor.

Search words: ctr, pipeline, latency

## Versions

- **A**: one block after the other; the round instruction gets zero as its key and an XOR adds the key
- **B** `libsodium-025`: one block after the other; the round key is given to the instruction, which adds it itself
- **C** `libsodium-025` + `redis-116`: groups of 4 blocks go through the rounds together, the rest one by one
- **D** `libsodium-025` + `redis-116`: the same with groups of 8
- **E** `redis-116`: groups of 8, but the key is added by an XOR of its own
- **F** `libsodium-025` + `redis-116`: groups of 16, the rest one by one
- **G** `libsodium-025` + `redis-116` + `opus-094`: groups of 8, then one of 4, one of 2 and one block
- **H** `libsodium-025` + `redis-116` + `opus-094`: groups of 16, 8, 4, 2 and one block

## Go straight to

- size: any: **B** (`libsodium-025`). Gain over A 1.09-1.93x, C 0.90-1.13x, D 0.89-1.12x, E 1.16-1.92x, F 0.87-1.21x, G 0.91-1.18x, H 0.91-1.31x. Slower than C in "16 MB, 8,192 blocks at a time" (compiled with AVX-512), D in "16 MB, 8,192 blocks at a time" (compiled with AVX-512), F in "16 MB, 8,192 blocks at a time" (compiled with AVX-512).

## Notes

- This is for blocks that do not depend on each other, such as counter mode. If each block needs the result of the one before, they cannot run side by side.
- The instruction of x86 adds the key at the end of a round. Others add it at the start: there the loop is shifted by one key.
- All versions take the same steps for all data and keys of a length.
