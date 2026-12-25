# Exact key in sorted texts

Problem: Look up a text in a sorted list of texts, and tell its place or that it is missing.

Search words: strcmp

## Versions

- **A**: a search for the first text that is not less, then a test for equality
- **B**: the same, and the last test compares the order again
- **C** `scylladb-002`: the search notes that a comparison gave equal, so no test follows
- **D**: the search stops at the first equal text it meets. Not if the first one of several equal texts is wanted.
- **E** `pebble-047` + `scylladb-002`: the first eight bytes of each text stand in the list as a number, and equality is noted
- **F** `libdeflate-007`: the length of the known equal start is carried along, and these bytes are not compared again. Not if the first one of several equal texts is wanted.
- **G**: the binary search of the library. Not if the first one of several equal texts is wanted.

## Go straight to

- shape: texts that differ in their first bytes: **E** (`pebble-047` + `scylladb-002`). Gain over A 1.52-2.1x, B 1.55-2.1x, C 1.37-2.0x, D 1.13-1.91x, F 1.05-2.1x, G 1.50-2.5x.
- shape: long texts with the same start: **F** (`libdeflate-007`). Gain over A 1.14-1.52x, B 1.13-1.53x, C 1.10-1.44x, D 1.02-1.27x, E 1.22-1.49x, G 1.51-1.92x.
  - If the first one of several equal texts is wanted: **A**. Gain over B 0.99-1.03x, C 0.90-0.99x, E 0.85-1.20x. Slower than E in "12 long texts, same start, half present" (compiled with AVX-512).
- Anything else: **E** (`pebble-047` + `scylladb-002`), the best over all measured cases without special needs. Gain over A 0.84-2.1x. Slower than A in "300000 long texts, same start, all present" (compiled with AVX-512).

## Notes

- See the path `keys-that-begin-alike` if the first key that is not below the wanted one is needed, or all texts of a block begin alike.
- E and F need texts that are sorted by the values of their bytes, not by the rules of a language.
- Not exactly the same result: within which of several equal texts is found; the same if no text stands in the list twice.
