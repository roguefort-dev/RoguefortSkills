# End of a name in source text

Problem: Find where a name in source text ends.

## Versions

- **A**: each byte is compared with the ranges of letters and digits, with the underscore and with the dollar sign
- **B** `sqlite-100`: a set of 128 bits in four words, tested for each byte
- **C** `sqlite-100`: the same set in two words
- **D** `sqlite-100`: a table of 256 entries, read for each byte
- **E** `haproxy-086`: eight bytes in a register; the ranges are tested by carries
- **F**: 16 bytes compared with the ranges at once, from the start of the name
- **G** `simdjson-037`: 16 bytes at once; both halves of each byte are looked up in a small table in a register
- **H**: the byte loop with ranges for the first 16 bytes, then vectors
- **I** `sqlite-100`: the same with the table for the first bytes

## Go straight to

- size: names as in source text, few long ones:
  - Compiled for plain x86-64: **F**. Gain over A 6.5-9.4x, B 4.2-6.7x, C 4.2-6.6x, D 3.1-5.3x, E 2.2-2.8x, G 1.04-1.45x, H 5.1-9.4x, I 3.4-6.1x.
  - Compiled with AVX-512 allowed: **G** (`simdjson-037`). Gain over A 11-14x, B 6.8-10x, C 6.8-10x, D 5.1-8.0x, E 3.4-4.3x, F 1.30-1.57x, H 8.3-14x, I 6.1-9.6x.
- size: all names long: **G** (`simdjson-037`). Gain over A 13-14x, B 6.8x, C 6.8-6.9x, D 3.8-4.0x, E 3.4-3.5x, F 1.35-1.52x, H 3.4-3.7x, I 1.68-2.0x.
- Anything else: **G** (`simdjson-037`), the best over all measured cases without special needs.

## Notes

- See the path `characters-of-a-set-in-16-bit-text` if the text has 16-bit units and the search is for a few characters.
- See the path `first-byte-of-a-class` if you go through a whole byte text from hit to hit.
- See the path `next-of-a-few-special-bytes` if you walk through a whole text from one special byte to the next.
- See the path `skip-characters-of-a-set` if the caller names the characters at run time.
- See the path `text-without-forbidden-bytes` if nearly all characters are allowed and a bad one is rare.
- Here every byte above 127 ends the name.
- G needs a shuffle of bytes by an index (SSSE3).
