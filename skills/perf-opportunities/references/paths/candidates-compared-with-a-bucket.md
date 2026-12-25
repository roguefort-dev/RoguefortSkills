# Candidates compared with a bucket

Problem: A filter names places in a text; find which strings of a bucket end at each place.

Search words: fingerprint, aho-corasick, multi-pattern

## Versions

- **A**: every string of the bucket is compared byte by byte
- **B**: the strings are grouped by their last byte; only the group of the byte in the text is compared
- **C** `croaring-054`: the last four bytes of the text are read as one number; for each string one AND with its mask and one compare, then the rest of a longer string
- **D** `tigerbeetle-085` + `croaring-054`: the same with masks and words of eight strings in arrays, compared in one loop that the compiler vectorizes
- **E** `mgba-197` + `croaring-054`: two small bit sets, indexed by a hash and by the last byte, are asked first; then the masked words one by one
- **F** `vectorscan-002`: the bits that all masks have in common are hashed to a slot; an empty slot ends the check, a filled one holds the few strings to compare

## Go straight to

- size: about 3 strings: **C** (`croaring-054`). Gain over A 1.16-3.4x, B 1.10-3.0x, D 0.73-1.89x, E 0.79-1.39x, F 0.81-1.62x. Slower than D in "3 strings of 1 to 4 bytes, random bytes, hardly a hit" (compiled for plain x86-64), E in "3 strings of 3 to 12 bytes, random bytes, hardly a hit" (compiled with AVX-512), F in "3 strings of 1 to 4 bytes, random bytes, hardly a hit" (compiled for plain x86-64).
- size: about 30 strings; shape: strings of 1 to 4 bytes in normal text: **D** (`tigerbeetle-085` + `croaring-054`). Gain over A 3.0-4.0x, B 1.29-1.67x, C 1.98-2.5x, E 1.99-2.6x, F 1.25-1.58x.
- size: about 30 strings; shape: longer strings, or bytes without order, or many real hits: **F** (`vectorscan-002`). Gain over A 5.0-8.7x, B 1.83-3.1x, C 3.1-5.1x, D 1.06-1.44x, E 2.4-3.6x.
- size: more than 100 strings: **F** (`vectorscan-002`). Gain over A 6.1-27x, B 1.03-4.9x, C 4.6-20x, D 1.11-4.2x, E 4.6-19x.
- Anything else: **F** (`vectorscan-002`), the best over all measured cases without special needs. Gain over A 0.94-27x.

## Notes

- See the path `candidates-whose-answer-is-not-needed` for many strings no rule is waiting at the moment.
- See the path `many-strings-in-a-text` if there is no filter yet; the whole search is to be chosen.
- C to F read four bytes in front of the place: at the start of the text copy them into a block with room before it, and do not count a string that would begin in that room.
- F needs a common part of all masks: one string of a single byte leaves only the last byte to hash. Give very short strings a bucket of their own.
