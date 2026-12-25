# Next of a few special bytes

Problem: Walk through a text from one special byte (comma, equals sign, space, line break and a few more) to the next one.

## Versions

- **A**: one byte at a time, with a chain of comparisons
- **B** `sqlite-100`: one byte at a time, with a table that says for each of the 256 bytes whether it is special
- **C** `haproxy-086` + `abseil-083`: 8 bytes at a time in an ordinary register, with arithmetic that marks equal bytes; only the lowest mark is used
- **D** `duckdb-115`: 16 bytes at a time, one vector comparison for each special byte; the search starts again behind each hit
- **E** `simdjson-037`: 16 bytes at a time, classified by two tables of 16 entries that are looked up with a shuffle. Not if the processor has no byte shuffle (SSSE3).
- **F** `duckdb-115`: 64 bytes are marked at once in a 64-bit number, which is kept, so that the next hits come out of it without reading the text again

## Go straight to

- size: any distance from one special byte to the next: **F** (`duckdb-115`). Gain over A 12-47x, B 2.1-9.0x, C 1.71-6.4x, D 0.80-3.7x, E 0.97-4.6x. Slower than D in "32768 KB, plain runs of 300 bytes" (compiled with AVX-512).

## Notes

- See the path `end-of-a-name-in-source-text` if the search is for the first byte that is not part of a name.
- See the path `first-byte-of-a-class` if the bytes are digits, letters or another large class, or if AVX2 can be used.
- See the path `replace-one-character` if one byte value is replaced by another in the whole text.
- See the path `skip-characters-of-a-set` if the caller names the characters at run time.
- See the path `wide-letter-found-by-one-byte` if one letter is looked for in a text with 16 bits for each.
- F keeps the marks and their place between two calls. They are wrong as soon as the text changes.
- E has one bit for each special byte, so its tables hold eight of them, or eight groups.
- In the AVX-512 build the compiler puts the answers of the comparisons of D and F into mask registers, and both took up to 2.1x as long. The times are for answers that stay in vector registers, which an assembly instruction makes sure of.
