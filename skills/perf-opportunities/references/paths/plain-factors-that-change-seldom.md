# Plain factors that change seldom

Problem: Each sample is multiplied by one to seven plain factors that change only between blocks.

Search words: uniform, hoist, constant folding, gain

## Versions

- **A**: the factors are read from the settings again for each sample, since the compiler cannot rule out that the output overlaps them
- **B**: the factors are copied to local variables before the loop and multiplied one after the other
- **C** `ppsspp-005`: all factors are multiplied into one before the loop

## Go straight to

- size: blocks of one sample: **A**. Gain over B 1.00-1.31x, C 0.90-1.09x.
- size: blocks of 16 samples or more; shape: one factor: **C** (`ppsspp-005`). Gain over A 3.1-12x, B 1.00-1.02x.
- size: blocks of 16 samples or more; shape: three to seven factors: **C** (`ppsspp-005`). Gain over A 3.2-27x, B 0.94-3.4x.
- Anything else: **C** (`ppsspp-005`), the best over all measured cases without special needs. Gain over A 0.92-27x.

## Notes

- See the path `product-with-many-slow-factors` if some factors are results of functions.
- The product of all factors can leave the range of the numbers although the result in the written order would not.
- Not exactly the same result: within rounding, because C multiplies in another order; with one factor all give the same bits.
