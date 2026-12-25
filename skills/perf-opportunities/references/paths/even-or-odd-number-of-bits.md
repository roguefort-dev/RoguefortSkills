# Even or odd number of bits

Problem: Tell whether the number of set bits of a masked 32-bit word is even or odd.

Search words: parity, popcount, xor, simulation

## Versions

- **A**: a general function counts all bits with four table loads; the result is taken modulo two
- **B** `liquiddsp-027`: only the two or three bytes that can hold a bit are looked up, in a table of parities
- **C** `blake3-018`: a loop clears the lowest set bit until nothing is left
- **D** `rocksdb-131`: the word is folded by shifts and XOR to four bits, and a constant holds the 16 answers
- **E** `mgba-142`: the bit count of the language (`count_ones`, `popcount`), and its lowest bit

## Go straight to

- size: any: **E** (`mgba-142`). Gain over A 3.1-38x, B 1.38-34x, C 11-161x, D 1.13-2.1x.

## Notes

- See the path `none-one-or-several-members` if the question is whether there are none, one or several.
- The words came in lists, one after the other with the same mask.
- B gives a wrong answer without a warning if a bit lies outside the bytes that it reads.
