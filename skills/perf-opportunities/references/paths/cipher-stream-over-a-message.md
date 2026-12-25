# Cipher stream over a message

Problem: Encrypt or decrypt a message with a cipher that makes numbered blocks of 64 bytes and mixes them into it (ChaCha20).

Search words: structure of arrays, stream cipher, keystream

## Versions

- **A**: one block after the other in ordinary registers
- **B** `envoy-103`: two blocks at once in ordinary registers
- **C**: one block at a time, its four rows in four vector registers
- **D** `envoy-103` + `ppsspp-240`: four blocks side by side, one word of each in a register; the rest as in C
- **E** `envoy-103` + `ppsspp-240` + `opus-094` + `blake3-028`: eight blocks side by side, then four, then single ones; rotations by 16 and 8 as a byte shuffle. Needs AVX2.
- **F** `envoy-103` + `ppsspp-240` + `opus-094`: eight, four, single; all rotations with two shifts. Needs AVX2.
- **G** `envoy-103` + `ppsspp-240` + `blake3-028`: eight, then only single ones. Needs AVX2.
- **H** `envoy-103` + `ppsspp-240` + `blake3-028`: four blocks, rotations by 16 and 8 as a byte shuffle

## Go straight to

- size: up to 200 bytes: **C**. Gain over A 1.17-1.65x, B 1.05-1.66x, D 1.00-1.08x, E 1.00-1.09x, F 1.00-1.10x, G 1.00-1.01x, H 1.00-1.08x.
- size: 900 to 1,500 bytes: **F** (`envoy-103` + `ppsspp-240` + `opus-094`). Gain over A 2.7-4.4x, B 1.69-2.6x, C 2.2-2.8x, D 1.23-1.37x, E 0.99-1.00x, G 1.20-1.43x, H 1.23-1.34x.
  - On a processor without AVX2: **D** (`envoy-103` + `ppsspp-240`). Gain over A 2.1-2.2x, B 1.86-1.90x, C 1.72-1.78x, H 0.98x.
- size: 16 KB or more: **G** (`envoy-103` + `ppsspp-240` + `blake3-028`). Gain over A 5.3-8.7x, B 3.3-4.7x, C 4.2-5.4x, D 1.93-2.0x, E 1.00x, F 1.00-1.03x, H 1.93-1.96x.
  - On a processor without AVX2: **D** (`envoy-103` + `ppsspp-240`). Gain over A 2.6-2.7x, B 2.3x, C 2.1x, H 0.96x.
- Anything else: **D** (`envoy-103` + `ppsspp-240`), the best over all measured cases without special needs. Gain over A 1.16-4.5x.

## Notes

- See the path `message-encrypted-then-summed` if a check sum is made over the encrypted bytes too.
- The long messages were multiples of 512 bytes, so nothing was left for the narrower blocks of E and F.
- Ask the processor at run time and keep the way without AVX2 beside the wide one. The byte shuffle of H needs SSSE3.
- No version reads a table or branches on the key or the message; keep it so.
- The block number has 32 bits: a message must end before it comes back to its start.
