# Products and sums for curve25519

Problem: Work modulo 2^255 - 19, as signatures and key exchange do: products with some sums and differences between them.

Search words: field arithmetic, limb, reduction

## Versions

- **A**: four words of 64 bits; each sum has its carries and is brought below the modulus
- **B** `boringssl-059`: five pieces of 51 bits; sums leave their carries to the next product. Needs a storage order of its own.

## Go straight to

- rate: one sum for each product: **A**. Gain over B 1.07-1.29x.
- rate: three sums for each product: **B** (`boringssl-059`). Gain over A 1.20-1.40x.
  - If the storage order is given: **A**.
- rate: nine sums for each product: **B** (`boringssl-059`). Gain over A 2.4-2.8x.
  - If the storage order is given: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `products-modulo-a-prime-in-a-chain` if there are only products.
- See the path `sum-of-many-long-numbers` if there are only sums.
- See the path `chain-of-loose-differences` if only differences follow each other.
- See the path `differences-in-loose-words` if the form of 51 bits is settled, and the differences between two products carry too often.
- See the path `sum-of-loose-differences` if many differences are added up before a single product.
- See the path `polynomial-check-sum-of-a-message` if the modulus is 2^130 - 5, for a check sum.
- In one of five runs of the build with AVX-512 B was slower in all three cases, and with three sums A was ahead there.
- Only a few sums may follow each other before a product, or the pieces overflow.
- Change to four words at the end and bring the number below the modulus before it is compared or stored.
