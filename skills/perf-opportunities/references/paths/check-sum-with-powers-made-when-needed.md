# Check sum with powers made when needed

Problem: Work out check sums modulo 2^130 - 5 (Poly1305) with a loop for four blocks at once that needs powers of the key, for keys with few or many messages.

Search words: mac, field arithmetic

## Versions

- **A** `mold-047` + `h2o-075`: the four-block loop from 64 bytes on; the powers are made at the first such message. Needs AVX2.
- **B** `mold-047` + `h2o-075`: the same loop; the powers are made together with the key. Needs AVX2.
- **C**: no powers: one block at a time for every length
- **D** `mold-047` + `h2o-075` + `h2o-025`: the four-block loop from 256 bytes on, powers at the first such message. Needs AVX2.
- **E** `mold-047` + `h2o-075` + `h2o-025`: from 256 bytes while there are no powers, from 128 afterwards. Needs AVX2.
- **F** `mold-047` + `h2o-075` + `h2o-025`: from 512 bytes while there are no powers, from 128 afterwards. Needs AVX2.

## Go straight to

- size: up to 64 bytes; use: one to about 8 messages for each key: **C**. Gain over A 0.99-1.33x, B 1.04-2.4x, D 0.98-1.02x, E 1.00-1.03x, F 1.01-1.03x.
- size: up to 64 bytes; use: hundreds of messages for each key: **A** (`mold-047` + `h2o-075`). Gain over B 0.99x, C 1.06-1.18x, D 1.07-1.16x, E 1.08-1.17x, F 1.08-1.15x.
  - On a processor without AVX2: **C**.
- size: 16 bytes to 4 KB, small ones much more frequent: **A** (`mold-047` + `h2o-075`). Gain over B 0.99-1.09x, C 1.54-3.3x, D 0.96-1.12x, E 0.97-1.04x, F 0.98-1.11x.
  - On a processor without AVX2: **C**.
- size: 1 KB or more: **A** (`mold-047` + `h2o-075`). Gain over B 0.97-1.04x, C 1.96-4.2x, D 0.98-1.03x, E 0.99-1.04x, F 0.98-1.00x.
  - On a processor without AVX2: **C**.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.24-1.33x. Slower than A in "long messages, 500 for each key" (compiled with AVX-512).

## Notes

- See the path `check-sum-over-binary-polynomials` if the check sum is one of binary polynomials (GHASH, POLYVAL).
- See the path `polynomial-check-sum-of-a-message` if each message has a key of its own.
- The choice may depend on the length of a message, never on its contents.
- Where in doubt make the powers late (A): a key that only sees short messages then never pays for them.
- A, D, E and F change the record of the key while they work: if several threads use one key, make the powers with the key (B) or guard their making.
