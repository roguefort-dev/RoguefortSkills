# Sum of many long numbers

Problem: Add up a list of whole numbers of 256 bits; the sum fits into 256 bits.

Search words: bignum, decimal, limb, addition, adc

## Versions

- **A**: four words of 64 bits; each carry is taken from an addition with 128 bits
- **B**: four words of 64 bits with the carry flag of the processor, by the function of the compiler for it
- **C** `seastar-085`: a sum of 128 bits for each column of words; the carries are settled at the end
- **D** `seastar-085`: each word is cut into halves, with a 64-bit sum for each column of halves
- **E** `boringssl-059`: the numbers are stored in five pieces of 51 bits; the pieces are added without a carry, which is settled after 4,096 numbers. Needs a storage order of its own.
- **F** `boringssl-059`: the same, but each number is cut into the pieces when it is added

## Go straight to

- size: any: **B**. Gain over A 0.96-1.61x, C 1.27-1.38x, D 0.98-2.5x, E 1.19-1.77x, F 1.01-2.6x.

## Notes

- See the path `products-and-sums-for-curve25519` if products are formed between the sums.
- See the path `difference-that-needs-one-more-bit` if long numbers are subtracted.
- See the path `two-long-numbers-added` if two numbers of any length give a new number, and the question is how much room it gets.
- Leaving the carries for later was not clearly ahead of B in any size.
