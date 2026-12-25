# One of many allowed combinations

Problem: A file name carries a few values for each of three parts; is any combination of them in a list of allowed ones?

Search words: posting list, tuple, intersection, tag

## Versions

- **A**: each allowed combination is compared with each combination of the file
- **B**: the same list, but the parts are compared one after the other, so that most fail at the first
- **C** `kafka-067`: three nested tables, one for each part, with the hash of the standard library
- **D** `kafka-067` + `envoy-015`: the same with a light hash
- **E** `kafka-044` + `dolphin-125`: each text becomes a small number; the three numbers in one word are looked up in one hash set
- **F** `duckdb-005`: the three texts are joined and looked up in one hash set
- **G** `dolphin-173`: a table by the first two parts holds a word with one bit for each value of the third. Not if one part has more than 64 different values.
- **H** `mgba-197` + `kafka-067` + `envoy-015`: four words of bits say first that no value of the third part is known; then the nested tables

## Go straight to

- size: some dozen allowed combinations; hits: few files fit, and most of the others have no known value in the third part: **H** (`mgba-197` + `kafka-067` + `envoy-015`). Gain over A 11x, B 9.7-9.8x, C 3.2-3.3x, D 1.74x, E 1.34-1.36x, F 11x, G 1.28-1.32x.
- size: some dozen allowed combinations; hits: about half of the files fit, or more: **E** (`kafka-044` + `dolphin-125`). Gain over A 3.0-5.6x, B 2.8-5.2x, C 1.74-2.0x, D 0.98-1.14x, F 4.3-5.8x, G 0.94-0.98x, H 0.94-1.16x.
- size: many hundreds of allowed combinations: **E** (`kafka-044` + `dolphin-125`). Gain over A 25-105x, B 22-93x, C 1.49-2.4x, D 0.89-1.23x, F 3.8-8.5x, G 0.87-1.03x, H 1.07-1.12x. Slower than D in "845 allowed, 100% fit" (compiled with AVX-512), G in "845 allowed, 100% fit" (compiled with AVX-512).
- Anything else: **E** (`kafka-044` + `dolphin-125`), the best over all measured cases without special needs. Gain over A 3.0-105x.

## Notes

- See the path `pins-of-a-package` if a record must be found or added for a name and a version.
- See the path `names-through-a-chain-of-scopes` if one name is searched in several scopes, one after the other.
- See the path `stored-files-without-a-reader` if the entries are wanted to which nothing refers.
- A light hash can be driven into long searches by names that somebody chose for it. Keep the hash of the library if the allowed list comes from others.
- In F, join the parts with a character that can stand in none of them, or different parts can give the same text.
