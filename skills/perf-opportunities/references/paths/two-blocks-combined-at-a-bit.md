# Two blocks combined at a bit

Problem: Join two blocks of 16 bytes: the upper n bits come from one, the rest from the other.

Search words: blend, variable shift

## Versions

- **A**: bit by bit
- **B**: byte by byte, with a mask for the byte in which the border lies
- **C** `astcenc-098`: one mask for the whole block: (a and not mask) or (b and mask) on 128 bits

## Go straight to

- size: any: **C** (`astcenc-098`). Gain over A 26-43x, B 2.5-2.8x.

## Notes

- See the path `blocks-with-an-equal-part` if blocks are compared up to a bit.
- n must lie between 1 and 128: a shift by the full width of the word is not defined.
