# Product with many slow factors

Problem: Each sample is multiplied by factors that change only between blocks, and some of them are results of functions such as exp.

Search words: smoothing, uniform, hoist

## Versions

- **A**: the functions are called inside the loop, and the compiler cannot look into them: a call for each sample
- **B**: the functions are called inside the loop, but the compiler knows them as library functions without side effects and moves them out itself
- **C** `ppsspp-005` + `duckstation-068`: the calls stand before the loop; the products inside keep the order of the formula
- **D** `ppsspp-005`: the calls stand before the loop, and all slow factors are multiplied there into one; a single product is left for each sample

## Go straight to

- size: any: **D** (`ppsspp-005`). Gain over A 1.47-101x, B 0.98-1.65x, C 0.98-1.65x.

## Notes

- See the path `plain-factors-that-change-seldom` if the slow factors are plain numbers and no functions are called.
- B is as fast as C only while the compiler can see that the function is pure and that the loop does not write to its argument. Look at the machine code, or write C.
- With blocks of one sample there is nothing to share, and B, C and D differ little.
- If the factors were known when the program is built, the compiler works all of them out.
- The product of all slow factors can leave the range of the numbers although the result in the written order would not.
- Not exactly the same result: within rounding, because D multiplies in another order; A, B and C give the same bits.
