# Closing tag in a string

Problem: Find out whether a phrase that begins with "<" ("</script", any case) stands in a string.

Search words: substring search, case-insensitive, memchr, html

## Versions

- **A**: the phrase is compared at every place
- **B**: the same with one word of 8 bytes instead of 8 single bytes
- **C** `duckdb-018`: a vector search jumps to the next "<", then the phrase is compared; the search begins again behind it
- **D** `duckdb-018`: the same, but all "<" in a block of 16 bytes are gone through before the next block is loaded
- **E** `duckdb-018`: the vector search only up to the first "<", from there on every place
- **F** `memchr-001`: two vectors: "<" at a place and "/" behind it; only places with both are compared
- **G** `memchr-001` + `memchr-002`: the same with the two rarest bytes of the phrase: "<" and the "p"

## Go straight to

- hits: "<" does not occur: **D** (`duckdb-018`). Gain over A 6.3-27x, B 4.6-21x, C 0.95-2.7x, E 0.78-2.7x, F 0.95-1.59x, G 1.00-1.45x. Slower than E in "20 bytes, words, no tag" (compiled for plain x86-64).
- hits: a "<" for every 100 bytes or so, seldom with "/": **F** (`memchr-001`). Gain over A 5.4-19x, B 3.5-14x, C 1.34-4.0x, D 0.92-3.6x, E 2.4-26x, G 0.80-1.45x. Slower than G in "1000000 bytes, code, no tag" (compiled for plain x86-64).
- hits: a "<" for every 12 bytes or so, often with "/": **G** (`memchr-001` + `memchr-002`). Gain over A 9.1-38x, B 3.6-13x, C 5.4-22x, D 2.8-8.5x, E 8.0-43x, F 2.3-6.2x.
- Anything else: **G** (`memchr-001` + `memchr-002`), the best over all measured cases without special needs. Gain over A 5.0-38x.

## Notes

- See the path `string-that-begins-with-a-run` if every place of a string is wanted.
- See the path `word-in-16-bit-text-any-case` if the text is stored in units of 16 bits.
- C to G read up to 21 bytes behind the end of the string. If these bytes may not be read, do the last ones another way: the last vector ends at the end, or byte by byte.
- Take the rarest bytes from the texts you expect; for a letter set the bit for lower case before the comparison.
