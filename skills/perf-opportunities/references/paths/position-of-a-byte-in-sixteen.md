# Position of a byte in sixteen

Problem: Find the place of a byte among 16 bytes; if it is not there, the answer is the length.

Search words: trailing zeros, bit scan, movemask, memchr

## Versions

- **A**: a loop over the bytes
- **B** `hashbrown-028`: a vector compare gives a mask; a branch returns the length if the mask is zero, then the zeros below the first bit are counted
- **C**: the same in the source, but the compiler is free to make a conditional move of the test
- **D** `fmt-041`: a bit just above the mask is always set, so the count of zeros gives the length without a test
- **E** `folly-043`: the count of a zero mask is the width of its word; the result is cut to 16
- **F** `folly-043`: the mask is put into a word of 16 bits, whose count for zero is already 16

## Go straight to

- size: 16 bytes: **F** (`folly-043`). Gain over A 2.5-7.5x, B 0.92-5.7x, C 0.99-1.01x, D 1.00-1.01x, E 1.00x.

## Notes

- See the path `position-of-a-byte-in-thirty-two` if there are 32 bytes.
- See the path `first-place-of-a-byte-without-a-mask-instruction` if the processor cannot collect one bit from each lane.
- See the path `starts-of-words-in-a-text` if all starts of words in a long text are wanted.
- The forms without a branch take the same time; choose the one that is easiest to read. The branch costs only where it cannot be predicted, when the byte is there in some calls and not in others.
- All 16 bytes must be readable, also behind a shorter list; there cut off the upper bits of the mask first.
- The versions E and F need a count of zeros that is defined for zero (tzcnt, countr_zero); the builtin of C compilers is not.
