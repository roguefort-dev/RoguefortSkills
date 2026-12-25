# One bit of a wide register

Problem: Make a vector in which only bit n is set, to switch or test one bit of a set that lives in a register.

Search words: bitboard, xor

## Versions

- **A**: a byte is written into a block of zeros in memory, and the block is loaded
- **B** `pcsx2-262`: a load without alignment slides over a small table with one row for each of the eight bits of a byte
- **C**: a table with the finished vector for each n
- **D**: two words are made by shifts and moved into the register
- **E** `svtav1-094`: the number of the byte is compared with the numbers of the lanes, and the result is cut down to the bit
- **F**: four words, each shifted by an amount of its own. Needs AVX2.

## Go straight to

- size: 128 bits; use: the numbers of the bits are known ahead: **C**. Gain over A 18-26x, B 1.37-1.57x, D 1.80-2.7x, E 1.69-3.2x.
- size: 128 bits; use: the next number depends on the last result: **D**. Gain over A 3.9-4.7x, B 1.48-1.92x, C 1.21-1.49x, E 2.1-2.2x.
- size: 256 bits; use: the numbers of the bits are known ahead: **B** (`pcsx2-262`). Gain over A 11-15x, E 1.38-1.91x, F 1.04-1.28x.
- Anything else: **B** (`pcsx2-262`), the best over all measured cases without special needs. Gain over A 2.4-17x.

## Notes

- See the path `lanes-inside-the-row` if all lanes between two limits must be set.
- The table of C takes 2 KB of the first cache, that of B 256 bytes. The times hold with nothing else in the cache.
- A is slow because the load must wait until the single byte has reached the cache.
- The number must lie inside the register. Beyond it E and F give an empty vector, the others another bit or a read past the table.
