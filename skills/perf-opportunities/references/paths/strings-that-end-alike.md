# Strings that end alike

Problem: A filter gives places in a text and the strings that may end there; test them when some strings are the ends of others.

Search words: multi-pattern, suffix, verify, literal, bucket

## Versions

- **A**: each string is compared for itself
- **B**: after a match the strings that it contains are reported without a test
- **C** `vectorscan-008`: the length of the match with the longest string is found; it decides all strings that are ends of it
- **D** `vectorscan-040`: all strings stand in a tree that is read backwards from the place. Takes more memory.

## Go straight to

- shape: no string is the end of another, or only pairs: **A**. Gain over B 1.00-1.14x, C 0.97-1.62x, D 1.46-3.9x.
- shape: chains of eight strings, each the end of the next; size: up to 200 bytes, or about 2,000 bytes at places of which many match nothing: **C** (`vectorscan-008`). Gain over A 1.66-3.9x, B 1.59-4.0x, D 1.12-52x.
- shape: chains of eight strings, each the end of the next; size: about 2,000 bytes, only places where a string does end: **A**. Gain over B 0.92-0.96x, C 1.22-1.55x, D 98-106x.
- Anything else: **C** (`vectorscan-008`), the best over all measured cases without special needs. Gain over A 0.62-3.9x. Slower than A in "no string inside another, only places where a string ends" (compiled with AVX-512).

## Notes

- See the path `many-strings-in-a-text` if the filter itself is still to be chosen.
- A node of the tree has 256 places of four bytes, so it takes 1 KB.
- Not exactly the same result: within the order of the reports at one place.
