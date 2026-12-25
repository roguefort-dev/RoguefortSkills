# Flat guess against a block

Problem: Add up the absolute or the squared differences between a block of 16 x 16 to 64 x 64 bytes and one single value.

Search words: sad, sum of absolute differences, dc prediction

## Versions

- **A**: a block is filled with the value, and the two blocks are compared
- **B** `svtav1-028`: no block is written: the value stays in a register, and each row is compared with it

## Go straight to

- size: any: **B** (`svtav1-028`). Gain over A 1.11-1.60x.

## Notes

- See the path `one-block-against-simple-guesses` if the differences are transformed first.
- Measured with absolute and squared differences, by vector instructions of 16 bytes.
