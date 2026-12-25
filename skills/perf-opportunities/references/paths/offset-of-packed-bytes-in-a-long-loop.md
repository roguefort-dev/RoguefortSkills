# Offset of packed bytes in a long loop

Problem: An array of 32-bit words holds four small numbers in each; subtract the same offset from every byte in a loop that the compiler may turn into vector instructions.

Search words: simd, zero point, bias, auto-vectorization, int8

## Versions

- **A**: each byte is shifted out of its word, reduced and put back
- **B** `dolphin-307`: bytes 0 and 2 in one word, 1 and 3 in another, with a free bit above each; one subtraction for each word
- **C** `ggmlvk-024`: the highest bit of each byte is set, one subtraction for the whole word, the bit is flipped back. Not if a byte can have its highest bit set.
- **D**: the array is read as bytes: a plain loop with one subtraction for each
- **E**: the subtraction for 32 bytes, written with vector instructions. Needs AVX2.

## Go straight to

- size: fits into the first cache: **E**. Gain over A 1.92-5.2x, B 1.21-3.7x, C 1.06-1.98x, D 1.02-1.94x.
  - On a processor without AVX2: **D**. Gain over A 2.7x, B 1.91x, C 1.02x.
- size: larger than the caches:
  - Compiled for plain x86-64: **E**. Gain over A 1.94x, B 1.43x, C 1.03x, D 1.13x.
    - On a processor without AVX2: **D**. Gain over A 1.72x, B 1.27x, C 0.91x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.04x, C 1.03x, D 1.01x, E 1.01x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 0.99-2.7x.

## Notes

- See the path `offset-of-packed-bytes` if there are no vector instructions, or only a word at a time is at hand.
- C goes wrong without a warning if a byte has its highest bit set.
