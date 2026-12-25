# First row of a long product

Problem: Multiply two long whole numbers.

Search words: limb, uninitialized, schoolbook, multiplication, accumulate

## Versions

- **A**: the space for the result is cleared, then every row is added to it
- **B** `ppsspp-028` + `tokio-039`: nothing is cleared; the first row stores its products, the other rows add
- **C** `ppsspp-196`: column by column: all products for one word are added up, and each finished word is written once
- **D**: zeroed space from the allocator, then every row is added

## Go straight to

- size: up to about 32 words of 64 bits: **B** (`ppsspp-028` + `tokio-039`). Gain over A 1.01-1.47x, C 1.04-1.70x, D 1.01-1.13x.
- size: about 256 words:
  - Compiled for plain x86-64: **C** (`ppsspp-196`). Gain over A 1.10x, B 1.11x, D 1.10x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 0.99x, C 0.99x, D 1.00x.
- Anything else: **B** (`ppsspp-028` + `tokio-039`), the best over all measured cases without special needs. Gain over A 1.00-1.47x.

## Notes

- B fails if the first number has no words, C if both have none.
- The space of the result must not overlap the two numbers.
