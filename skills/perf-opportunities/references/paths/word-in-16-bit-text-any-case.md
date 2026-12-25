# Word in 16 bit text any case

Problem: Count the places where a word stands in a text of 16-bit units, in any mix of large and small ASCII letters.

Search words: case-insensitive, substring search, utf-16, rare byte

## Versions

- **A**: at each place letter after letter is compared, both forms
- **B** `postgresql-021`: Horspool: a table with 256 entries says how far to go on after the letter under the end of the word
- **C** `duckdb-018`: a vector search for the first letter in both forms; then the word is compared
- **D** `memchr-001`: the first and the last letter are tested for 8 places at once, with two comparisons for each letter
- **E** `memchr-001` + `vectorscan-080`: the same, but the bit in which the two forms differ is set in the text, so one comparison for each letter is enough
- **F** `memchr-001` + `vectorscan-080` + `netty-098`: the same, and a hit is compared in machine words
- **G** `memchr-001` + `vectorscan-080` + `netty-098` + `memchr-002`: the same, but the two letters that are rarest in usual text are tested instead of the first and the last
- **H** `memchr-001` + `vectorscan-080` + `netty-098` + `memchr-002` + `dotnet-003`: the same, and for a word of two letters the test of both letters is the whole comparison

## Go straight to

- size: words of 2 letters: **H** (`memchr-001` + `vectorscan-080` + `netty-098` + `memchr-002` + `dotnet-003`). Gain over A 2.2-12x, B 2.9-25x, C 0.92-2.1x, D 1.11-2.1x, E 1.12-1.32x, F 1.03-1.28x, G 1.13-1.42x.
- size: words of 5 to 13 letters: **G** (`memchr-001` + `vectorscan-080` + `netty-098` + `memchr-002`). Gain over A 1.58-20x, B 1.01-10x, C 1.81-13x, D 0.95-3.2x, E 0.90-3.1x, F 0.82-2.1x, H 0.86-1.10x. Slower than E in "30 units; 13 letters, begins like others" (compiled with AVX-512), F in "1000 units; 13 letters, begins like others" (compiled with AVX-512), H in "1000 units; 5 letters, frequent" (compiled for plain x86-64).
- Anything else: **G** (`memchr-001` + `vectorscan-080` + `netty-098` + `memchr-002`), the best over all measured cases without special needs. Gain over A 1.58-20x.

## Notes

- See the path `find-substring` if large and small letters are different.
- See the path `closing-tag-in-a-string` if a fixed phrase that begins with a rare sign is looked for in a text of bytes.
- See the path `string-that-begins-with-a-run` if the word looked for begins with a run of equal bytes.
- Setting the bit is exact only for letters. A sign such as "@" in the word needs a comparison without it.
- Letters outside ASCII are compared as they are.
