# Start of a pattern of classes

Problem: Find all places where a pattern of fixed length begins, if each place of the pattern allows a class of bytes, such as letter, letter, digit, comma.

Search words: regex, shift-or, bit-parallel, character class

## Versions

- **A**: a search for the next byte of the first class, 16 positions at a time, then a test of the whole pattern there
- **B**: every position of the text is tested, place after place, without a filter
- **C** `memchr-002`: a search for the class with the fewest bytes in it, wherever it stands in the pattern
- **D** `memchr-002`: a search for the class whose bytes are rarest by a fixed table of byte frequencies
- **E** `memchr-002`: the class with the fewest bytes and the rarest one by that table are searched together, 16 positions at a time; if they are the same, the class behind it is the second
- **F** `simdjson-069`: the first three classes are searched together, 16 positions at a time, with small tables for the two halves of a byte
- **G** `memchr-009`: one word holds a bit for each place of the pattern; each byte of the text shifts it and masks it with the entry of a table

## Go straight to

- shape: one place allows only a few bytes, and these are rare in the data: **C** (`memchr-002`). Gain over A 4.7-55x, B 4.2-47x, D 0.99-1.05x, E 0.76-1.79x, F 0.73-2.3x, G 0.91-18x. Slower than E in "word, word, @, word: 16384 B of random bytes" (compiled with AVX-512), F in "letter, letter, digit, comma: 16384 B of text" (compiled with AVX-512).
- shape: the smallest class holds a frequent byte, such as "e": **E** (`memchr-002`). Gain over A 2.5-25x, B 3.1-36x, C 1.10-10x, D 0.88-7.8x, F 0.92-1.29x, G 0.99-11x. Slower than D in "small class is frequent: letter, e, digit: 16384 B of text" (compiled for plain x86-64).
- shape: a few frequent bytes at every place, such as vowels and blanks: **F** (`simdjson-069`). Gain over A 2.5-7.0x, B 5.4-15x, C 1.35-5.4x, D 1.34-5.4x, E 0.79-2.2x, G 1.24-9.1x. Slower than E in "vowels and blanks only: 16384 B of random bytes" (compiled for plain x86-64).
- shape: a wide class at every place; use: text or numbers, where most positions fit the first places: **G** (`memchr-009`). Gain over A 1.78-4.1x, B 1.41-4.7x, C 1.32-1.98x, D 1.32-2.1x, E 1.22-1.84x, F 1.00-1.78x.
- shape: a wide class at every place; use: random bytes, most of which are in no class: **F** (`simdjson-069`). Gain over A 4.7-4.9x, B 11-13x, C 4.1-4.3x, D 4.0-4.2x, E 2.0-2.4x, G 2.6-3.8x.
- Anything else: **F** (`simdjson-069`), the best over all measured cases without special needs. Gain over A 1.11-28x.

## Notes

- See the path `string-that-begins-with-a-run` if each place of the pattern allows one byte.
- See the path `find-substring` if you look for one fixed text.
- C and D run the same code if the smallest class is also the rarest. They differ only where the smallest class is frequent.
- The table of D and E was made for English text and code. With other data D can choose the wrong class, as the random bytes show; count the bytes of a sample of the real data instead.
- A and C to F use shuffle instructions of 16 bytes (SSSE3). A class may have at most 8 different rows in the table of byte halves.
- F needs a pattern of three places or more, G one of at most 32 places for a word of 32 bits.
