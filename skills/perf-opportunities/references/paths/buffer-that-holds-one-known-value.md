# Buffer that holds one known value

Problem: Does every byte of a buffer have one given value?

Search words: memcmp, zero, uniform, memchr

## Versions

- **A**: each byte is compared, with an exit at the first other one
- **B** `wasmtime-058`: pieces of up to 4,096 bytes are compared with a constant block of that value (a library compare)
- **C**: the first byte is tested, then the buffer without its first byte is compared with the buffer without its last one
- **D**: each byte is XORed with the value, all differences are joined with OR and tested once at the end
- **E** `ispc-051`: each 32 bytes are compared with a vector of the value, with an exit after each; the rest byte by byte. Needs AVX2.
- **F** `memchr-021`: the answers of four vectors are joined before each exit; the rest as in E. Needs AVX2.

## Go straight to

- hits: most buffers differ within the first few bytes: **A**. Gain over B 1.75-2.7x, C 1.06-1.55x, D 2.6-773x, E 1.09-1.70x, F 1.12-1.97x.
- hits: most buffers hold the value everywhere or nearly; size: about 20 bytes: **D**. Gain over A 1.30-2.6x, B 1.10-1.47x, C 0.96-1.25x, E 1.39-2.7x, F 1.45-2.8x.
- hits: most buffers hold the value everywhere or nearly; size: hundreds of bytes or more: **F** (`memchr-021`). Gain over A 8.8-40x, B 0.86-1.89x, C 0.80-1.83x, D 0.65-3.4x, E 0.90-1.64x. Slower than B in "300 bytes, one known value, all hold it: ns per buffer" (compiled for plain x86-64), C in "300 bytes, one known value, all hold it: ns per buffer" (compiled with AVX-512), D in "300 bytes, one known value, all hold it: ns per buffer" (compiled with AVX-512).
  - On a processor without AVX2: **C**. Gain over A 7.5-30x, B 0.88-1.10x, D 0.95-2.4x. Slower than B in "4000 bytes, one known value, one differs: ns per buffer" (compiled for plain x86-64).
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.65-40x. Slower than A in "20 bytes, one known value, random: ns per buffer" (compiled with AVX-512).

## Notes

- See the path `all-items-of-a-group-equal` if the value is not known, only that all are to be alike.
- If both kinds come, test the first byte or two alone and then go on with the target for the nearly equal ones.
- For secret data take D, which never leaves early.
