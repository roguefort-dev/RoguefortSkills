# Products modulo a prime in a chain

Problem: Multiply numbers of 255 bits modulo 2^255 - 19, where each product needs the one before.

Search words: field arithmetic, curve25519, limb, addition chain

## Versions

- **A** `libsodium-034`: four words of 64 bits, a carry after each partial product; the upper half comes back times 38
- **B** `libsodium-034` + `boringssl-059`: five pieces of 51 bits, carries only at the end
- **C** `golang-108`: four words in scaled form (Montgomery)

## Go straight to

- size: any: **A** (`libsodium-034`). Gain over B 1.10x, C 1.57-1.73x.

## Notes

- See the path `chain-of-squares-modulo-a-prime` if the two factors are the same number.
- See the path `power-modulo-a-long-number` if the modulus has several words.
- See the path `products-and-sums-for-curve25519` if sums and differences stand between the products.
- See the path `sum-of-loose-differences` if differences are added up before the product, and their carries cost.
- Pieces of 51 bits also allow a few additions between two products without a carry, which this timing does not show.
- The scaled form is for a modulus that is not close to a power of two.
