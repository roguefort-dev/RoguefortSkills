# Kind of an item from its flags

Problem: The kind of an item follows from a word with several flag bits: work out the kind for each item.

Search words: branch, lookup table, packet type, bitmask

## Versions

- **A**: one test and branch after the other for each flag
- **B** `nginx-089`: the bits that count are compared as a whole with the frequent patterns first; all others go the long way
- **C** `duckdb-094`: the bits and the answer of the last item are kept; equal bits get the same answer
- **D** `redis-111`: the 5 bits that count are the place in a table of 32 bytes
- **E** `redis-111`: two tables of 64 KB, one for each half of a 32-bit word; the two answers are joined by XOR. Not if a condition needs bits from both halves of the word, or the answer cannot be joined from two parts.

## Go straight to

- size: about 5 flags side by side: **D** (`redis-111`). Gain over A 1.17-6.1x, B 1.18-7.6x, C 1.13-6.1x.
- size: about 14 flags spread over 32 bits; rate: 97 of 100 items have the same flags: **E** (`redis-111`). Gain over A 4.3x, B 1.33-1.34x, C 1.38-1.47x.
  - If a condition needs bits from both halves of the word, or the answer cannot be joined from two parts: **B** (`nginx-089`). Gain over A 3.2x, C 1.04-1.10x.
- size: about 14 flags spread over 32 bits; rate: several kinds are frequent: **E** (`redis-111`). Gain over A 4.7-12x, B 4.4-12x, C 5.2-12x.
  - If a condition needs bits from both halves of the word, or the answer cannot be joined from two parts: **A**. Gain over B 0.94-1.07x, C 1.00-1.12x.
- Anything else: **C** (`duckdb-094`), the best over all measured cases without special needs. Gain over A 0.70-3.1x. Slower than A in "three common kinds" (compiled for plain x86-64).

## Notes

- See the path `one-frequent-case-among-many` if the kind is known already and the question is how to branch by it.
- D was measured with 5 flags only, E with 14 only.
- Clear the bits that do not count before the word is compared, kept or used as a place in the small table.
- The two tables take 128 KB, and nothing else needed the caches here.
- The items were handled one at a time; the compiler was kept from making vectors of the loop.
