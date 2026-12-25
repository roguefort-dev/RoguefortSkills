# Sum of loose differences

Problem: Add up many differences of numbers modulo 2^255 - 19 before one product.

Search words: lazy reduction, field arithmetic, limb, subtraction

## Versions

- **A**: the second number is settled before each subtraction, the sum after each addition
- **B**: each difference is settled, and the sum after each addition
- **C** `boringssl-054`: no carry in the difference, the sum settled after each addition
- **D** `boringssl-054`: no carry in differences and sum; settled once before the product
- **E** `boringssl-040`: four full words, the borrow taken back under a mask

## Go straight to

- size: any: **D** (`boringssl-054`). Gain over A 1.72-2.5x, B 1.77-2.6x, C 1.42-2.1x, E 1.75-2.5x.

## Notes

- See the path `differences-in-loose-words` if a product follows each difference or two.
- See the path `chain-of-loose-differences` if nothing is added up.
- See the path `products-and-sums-for-curve25519` if there are only a few sums for each product.
- See the path `products-modulo-a-prime-in-a-chain` if products follow each other without sums between them.
- Work out how far a piece can grow before you settle only once; 16 differences fit into pieces of 51 bits.
- B, C and D need settled numbers to subtract; otherwise a piece can fall below zero.
- Not exactly the same result: within the form of a number between the steps: the settled result is the same.
