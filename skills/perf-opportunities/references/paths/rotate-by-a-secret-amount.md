# Rotate by a secret amount

Problem: Rotate a short buffer of bytes by an amount that must not show in time or memory accesses.

Search words: cache timing, tls, barrel shifter, side channel

## Versions

- **A**: for each byte of the output all bytes of the input are read and one is kept by a mask
- **B** `netty-097`: all rotated forms are read word by word, and one of them is kept by a mask
- **C** `boringssl-013`: a pass for each binary digit of the amount: rotate by 1, 2, 4 ..., each result kept by a mask
- **D** `boringssl-013`: the same passes, but the bytes are held twice, so that no place wraps
- **E** `boringssl-013`: the same passes with 16 bytes at a time. Not if the processor has no byte shuffle (SSSE3).
- **F** `ispc-008`: one byte shuffle for each 16 bytes of input, with a computed pattern. Not if the processor has no byte shuffle (SSSE3).

## Go straight to

- size: 16 to 64 bytes: **F** (`ispc-008`). Gain over A 3.7-75x, B 2.8-29x, C 4.8-27x, D 2.1-5.2x, E 2.3-5.3x.
  - If the processor has no byte shuffle (SSSE3): **D** (`boringssl-013`). Gain over A 1.35-24x, B 1.19-6.6x, C 2.1-7.1x.

## Notes

- See the path `rotate-lanes-by-a-count` if the amount is no secret.
- See the path `row-of-a-table-read-in-secret` if one row out of a table is wanted.
- Compute the pattern of the shuffle: a table read at a secret place shows the amount, and so does a copy from an offset in a doubled buffer.
