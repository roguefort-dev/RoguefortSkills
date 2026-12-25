# Wide letter found by one byte

Problem: Find a letter in a text with 16 bits for each letter.

Search words: memchr, utf-16, swar, movemask

## Versions

- **A**: one letter after the other
- **B** `haproxy-086`: four letters as one 64-bit word; arithmetic marks a lane that is equal
- **C** `duckdb-115`: a fast search for one byte, as in a C library, looks for the lower byte of the letter; each hit is checked; if that byte is 0, as in A
- **D** `duckdb-115`: the same, but after 8 false hits it goes on as in A
- **E** `duckdb-115`: the same search, for the larger of the two bytes of the letter
- **F** `duckdb-115`: 16 letters at a time are compared in two registers of 16 bytes, and the answers are packed into one mask

## Go straight to

- size: 20 to 20,000 letters: **F** (`duckdb-115`). Gain over A 1.13-7.8x, B 0.87-5.0x, C 1.23-125x, D 1.15-9.3x, E 1.24-131x. Slower than B in "every 40th letter, 20 letters" (compiled for plain x86-64).

## Notes

- See the path `copy-text-with-rare-escapes` if a text of bytes is copied up to a quote.
- See the path `first-byte-of-a-class` if several signs are looked for in a text of bytes.
- See the path `replace-one-character` if one byte is replaced by another.
- The search for a byte depends on the text: up to 130 times as slow as F if the byte stands in most letters. F takes the same steps for every text.
- Searches for a byte have to skip a hit that lies across two letters.
- In texts of 20 letters in which every 40th letter is a hit B was the fastest; F took 1.03 to 1.14 times as long.
