# Random identifiers for each row

Problem: Write a new random identifier, 16 bytes as 32 hexadecimal digits, for each row of a column.

Search words: uuid, csprng, nibble

## Versions

- **A**: the generator is asked for 16 bytes in each row; the digits are made one by one in a small buffer, which is appended to the column
- **B** `sqlite-053`: the random bytes for all rows are made with one call; digits one by one
- **C** `mesen2-166`: the generator is asked in each row; both digits of a byte come from a table with 256 pairs
- **D** `sqlite-053` + `mesen2-166`: one call for the bytes of all rows, pairs of digits from the table
- **E** `sqlite-053`: one call for the bytes of all rows; the digits are worked out with shifts, a compare and additions in a loop without a table, which the compiler turns into vectors
- **F** `folly-012` + `mesen2-166`: two hashes of a counter with a key give the 16 bytes; pairs of digits from the table. Not if nobody may be able to guess an identifier (sessions, tokens, secret links).
- **G** `folly-012`: two hashes of a counter with a key; digits by arithmetic. Not if nobody may be able to guess an identifier (sessions, tokens, secret links).

## Go straight to

- size: any:
  - Compiled for plain x86-64: **F** (`folly-012` + `mesen2-166`). Gain over A 9.5-9.7x, B 9.0-9.1x, C 3.5-3.6x, D 2.6x, E 2.2x, G 2.8-2.9x.
    - If nobody may be able to guess an identifier (sessions, tokens, secret links): **E** (`sqlite-053`). Gain over A 4.4x, B 4.1-4.2x, C 1.62-1.63x, D 1.18-1.19x.
  - Compiled with AVX-512 allowed: **E** (`sqlite-053`). Gain over A 16-17x, B 14x, C 5.5-5.8x, D 2.2x, F 1.92-1.97x, G 4.8-5.4x.

## Notes

- See the path `bytes-as-hexadecimal-with-separators` if the bytes exist already and only the digits are to be written.
- See the path `few-random-bytes-at-a-time` if a request needs the bytes themselves.
- Random bytes that wait in a buffer must be wiped after use and thrown away in a child process, or two processes hand out the same identifiers.
- The versions with a counter need a new random key at every start of the program: with the same key the same identifiers come again.
- The digits by arithmetic gain so much only over the bytes of many rows in one loop; row by row, as after the counter, they were slower than the table.
- Not exactly the same result: within the identifiers themselves: they are random; the versions with a counter give other ones than the versions with a generator.
