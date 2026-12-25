# Position of a byte in thirty two

Problem: Find the place of a byte among 32 bytes with two vector compares of 16 bytes; if it is not there, the answer is the length.

Search words: trailing zeros, bit scan, movemask, memchr

## Versions

- **A**: a loop over the bytes
- **B** `hashbrown-028`: a branch returns the length if the mask is zero, then the zeros below the first bit are counted
- **C** `fmt-041`: the mask of 32 bits is put into a word of 64 bits, with bit 32 always set
- **D** `folly-043`: the count of a zero mask of 32 bits is already 32

## Go straight to

- size: 32 bytes: **C** (`fmt-041`). Gain over A 4.4-8.2x, B 0.93-6.3x, D 0.99-1.06x.

## Notes

- See the path `position-of-a-byte-in-sixteen` if there are 16 bytes.
- See the path `starts-of-words-in-a-text` if all starts of words in a long text are wanted.
- The two forms without a branch take the same time. The branch costs much only where the byte is there in some calls and not in others.
- All 32 bytes must be readable, also behind a shorter list; there cut off the upper bits of the mask first.
- Version D needs a count of zeros that is defined for zero (tzcnt, countr_zero); the builtin of C compilers is not.
