# Long chains of states

Problem: Run a machine that looks for long strings in a text; most of its states have a single way forward.

Search words: aho-corasick, trie

## Versions

- **A**: a table with a row of 256 entries for each state, one step for each byte
- **B** `vectorscan-095`: a state holds one symbol with its next state, and shares one full row with the others for all other bytes. Not if the states of a chain differ in where a wrong byte leads, or a match can end inside a chain.
- **C** `vectorscan-014`: the machine keeps the first states only; the rest of the string is compared with the text, 16 bytes at a time. Not if the states of a chain differ in where a wrong byte leads, or a match can end inside a chain.

## Go straight to

- hits: strings are rare in the text: **C** (`vectorscan-014`). Gain over A 2.7-39x, B 1.81-4.9x.
  - If the states of a chain differ in where a wrong byte leads, or a match can end inside a chain: **A**.
- hits: whole strings one after the other; size: strings of about 12 bytes: **B** (`vectorscan-095`). Gain over A 2.1-2.5x, C 1.19-1.46x.
  - If the states of a chain differ in where a wrong byte leads, or a match can end inside a chain: **A**.
- hits: whole strings one after the other; size: strings of 60 bytes or more: **C** (`vectorscan-014`). Gain over A 8.0-151x, B 1.78-16x.
  - If the states of a chain differ in where a wrong byte leads, or a match can end inside a chain: **A**.
- hits: beginnings that break off after a few bytes: **A**. Gain over B 0.89-1.12x, C 2.1-2.5x. Slower than B in "strings of 800, strings broken off early, pieces of 16384" (compiled for plain x86-64).
- hits: beginnings that break off anywhere; size: strings of about 12 bytes: **B** (`vectorscan-095`). Gain over A 1.56-1.74x, C 1.60-1.80x.
  - If the states of a chain differ in where a wrong byte leads, or a match can end inside a chain: **A**.
- hits: beginnings that break off anywhere; size: strings of 60 bytes or more: **C** (`vectorscan-014`). Gain over A 3.7-110x, B 1.05-11x.
  - If the states of a chain differ in where a wrong byte leads, or a match can end inside a chain: **A**.
- size: any; use: a small table counts (fewest KB): **C** (`vectorscan-014`). Gain over A 157-496x, B 1.52-2.9x.
  - If the states of a chain differ in where a wrong byte leads, or a match can end inside a chain: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `rows-that-are-nearly-equal` if any two states can differ in a few entries, not only those of a chain.
- See the path `one-machine-from-many-strings` if the time to build the machine counts.
- The states of a chain agree on wrong bytes, for example, if the first byte of a string stands nowhere else in it.
