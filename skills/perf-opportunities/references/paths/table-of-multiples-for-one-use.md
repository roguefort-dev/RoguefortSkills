# Table of multiples for one use

Problem: Multiply a point of a curve by a public number, with a small table of odd multiples of this point made first.

Search words: wnaf, scalar multiplication, field multiplication

## Versions

- **A** `boringssl-037`: entries with scale factor 1, one modular inverse for each entry
- **B** `boringssl-037` + `boringssl-009`: entries with scale factor 1, one inverse for all entries together
- **C** `libsodium-037`: entries keep the scale factor that they come with, no inverse

## Go straight to

- use: the table is used once: **C** (`libsodium-037`). Gain over A 1.58-1.63x, B 1.08-1.09x.
- use: the table is used about 4 times: **C** (`libsodium-037`). Gain over A 1.15-1.16x, B 1.01x.
- use: the table is used 16 times or more: **A** (`boringssl-037`). Gain over B 0.96-0.99x, C 0.97-1.00x.
- Anything else: **C** (`libsodium-037`), the best over all measured cases without special needs. Gain over A 1.00-1.63x.

## Notes

- See the path `table-of-one-base-with-scale-one` if the table is for a fixed point and many products, or the numbers are secret.
- The result is the same point; the entries of C have one field more, so its table is a third larger.
- Only for public numbers: which entry is read, and when, depends on the digits of the number.
- In B one scale factor of 0 (the point at infinity on some curves) spoils all entries: leave it out of the product.
