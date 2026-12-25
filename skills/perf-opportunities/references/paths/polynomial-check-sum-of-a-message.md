# Polynomial check sum of a message

Problem: Work out the check sum h = (h + block) * r modulo 2^130 - 5 (Poly1305) of one message with a key of its own.

Search words: mac, limb, reduction

## Versions

- **A**: one block after the other; the numbers fill two words of 64 bits, with a carry
- **B**: one block after the other; the numbers are cut into pieces of 26 bits
- **C** `boringssl-059`: one block after the other; pieces of 44 bits, and the carries are settled once in each step
- **D** `mold-047` + `h2o-075`: four blocks are multiplied by the fourth, third, second and first power of r, added, and reduced once
- **E** `mold-047`: four blocks side by side in vector lanes, each lane goes on by the fourth power of r. Needs AVX2.
- **F** `h2o-025` + `mold-047`: full words below 1,024 bytes, the four lanes from there on. Needs AVX2.

## Go straight to

- size: messages of up to about 200 bytes: **A**. Gain over B 2.2-2.4x, C 1.73-2.6x, D 1.72-2.7x, E 1.15-2.7x, F 0.99-1.02x.
- size: messages of about 500 bytes:
  - Compiled for plain x86-64: **A**. Gain over B 2.4x, C 1.71x, D 1.51x, E 1.16x, F 1.00x.
  - Compiled with AVX-512 allowed: **E** (`mold-047`). Gain over A 1.32x, B 3.2x, C 2.7x, D 1.94x, F 1.32x.
- size: messages of 1,024 bytes or more: **E** (`mold-047`). Gain over A 0.98-2.2x, B 2.3-5.2x, C 1.69-4.4x, D 1.38-2.8x, F 1.00x.
  - On a processor without AVX2: **A**. Gain over B 2.4x, C 1.72-1.76x, D 1.31-1.41x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `check-sum-with-powers-made-when-needed` if a key serves several messages.
- See the path `check-sum-over-binary-polynomials` if the sum is GHASH or POLYVAL.
- See the path `products-and-sums-for-curve25519` if the modulus is 2^255 - 19.
- Each message has a new key, so the powers of r are part of the time. All versions take the same steps for every key and every content, but for the last subtraction of the modulus: the program writes it as a test, and a real one must choose there with a mask, not with a branch.
- For messages of mixed length take the version with the limit, and find the limit on your own processor. With AVX-512 allowed the lanes already won at 512 bytes.
