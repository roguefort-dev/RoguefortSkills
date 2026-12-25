# Transformed differences of two sizes

Problem: Get the sums of the transformed differences of an 8 x 8 block both for its four 4 x 4 blocks and for the whole block.

Search words: satd, hadamard, encoder

## Versions

- **A**: two calls: four small transforms, and one large transform that begins with the pixels again
- **B** `x264-024`: one call: the large transform is made from the results of the four small ones with one more stage of sums and differences

## Go straight to

- size: any: **B** (`x264-024`). Gain over A 1.15-1.20x.

## Notes

- See the path `transformed-difference-of-blocks` if only one of the two sizes is needed.
- See the path `one-block-against-simple-guesses` if one block is compared with several flat or striped guesses.
- The order of the numbers in the large transform differs, but the sum of their absolute values does not.
