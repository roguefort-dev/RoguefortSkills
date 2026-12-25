# Chain of loose differences

Problem: Subtract many numbers modulo 2^255 - 19 one after the other from the same number.

Search words: reduction, field arithmetic, elliptic curve

## Versions

- **A**: five pieces of 51 bits; the second number is settled before each subtraction and the result after it
- **B**: a multiple of the prime is added, then the difference is settled with carries
- **C** `boringssl-054`: a multiple of the prime is added each time, and the pieces are settled only after every 8 differences
- **D** `boringssl-040`: four full words; the borrow at the end is taken back as a constant under a mask. Not if the numbers must stay in pieces of 51 bits.

## Go straight to

- size: any: **C** (`boringssl-054`). Gain over A 3.1-3.7x, B 2.6-3.1x, D 1.21-1.45x.

## Notes

- See the path `differences-in-loose-words` if a product follows each difference or two.
- See the path `chain-of-squares-modulo-a-prime` if a number is multiplied by itself.
- See the path `products-and-sums-for-curve25519` if products stand between the sums and differences.
- Work out how far a piece can grow with each difference before you settle less often.
- B and C need settled numbers to subtract; otherwise a piece can fall below zero.
- Not exactly the same result: within the form of a number between the steps: the settled result is the same.
