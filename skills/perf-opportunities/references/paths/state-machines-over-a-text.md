# State machines over a text

Problem: Run many small state machines one after the other over a list of glyph numbers; most machines do nothing for most numbers.

Search words: opentype, bloom, shaping, digest, automaton

## Versions

- **A**: the class of the number is searched by halves in a list of ranges, then the entry for state and class is read
- **B** `jemalloc-006`: a table with 256 places in front of the search keeps the class of numbers seen before
- **C** `duckdb-094`: the class of the last number is kept and used again if the next number is the same
- **D** `harfbuzz-007`: a short loop stays in the start state as long as the entry does nothing
- **E** `harfbuzz-007` + `jemalloc-006`: that loop with the table for the classes
- **F** `mgba-197` + `jemalloc-006`: a small bit filter of the numbers that can start something; all others are stepped over while the machine is in its start state
- **G** `re2-061` + `jemalloc-006`: next state, marks and action of an entry are packed into 32 bits
- **H** `re2-042` + `jemalloc-006`: one word for each class holds the next state for all states; a step is a shift
- **I** `harfbuzz-006`: a bit summary of the whole text is compared with the numbers a machine needs; a machine that cannot start or cannot act is left out. Not if a machine acts at the end of the text or on numbers outside its classes.
- **J** `harfbuzz-006` + `jemalloc-006`: the same, and the table for the classes in the machines that run. Not if a machine acts at the end of the text or on numbers outside its classes.
- **K** `harfbuzz-006` + `mgba-197` + `jemalloc-006`: machines are left out, and those that run step over numbers that cannot start anything. Not if a machine acts at the end of the text or on numbers outside its classes.

## Go straight to

- size: texts of about 8 numbers; shape: a small alphabet of 70 different numbers: **J** (`harfbuzz-006` + `jemalloc-006`). Gain over A 8.3-9.9x, B 1.22-3.2x, C 7.9-10x, D 7.3-11x, E 2.1-2.3x, F 1.13-2.6x, G 1.08-2.9x, H 1.08-2.7x, I 1.36-5.7x, K 1.07-1.46x.
  - If a machine acts at the end of the text or on numbers outside its classes: **H** (`re2-042` + `jemalloc-006`). Gain over A 3.6-7.7x, B 1.04-1.23x, C 3.0-7.9x, D 2.8-9.1x, E 0.81-2.0x, F 0.98-1.27x, G 1.00-1.11x. Slower than E in "2 of 32 machines know common ids; 8 of 70 distinct ids, ns per id and machine" (compiled with AVX-512).
- size: texts of 60 to 2,000 numbers; shape: a small alphabet of 70 different numbers: **K** (`harfbuzz-006` + `mgba-197` + `jemalloc-006`). Gain over A 7.0-24x, B 1.31-10x, C 7.2-24x, D 8.1-17x, E 1.95-5.6x, F 0.99-7.3x, G 1.26-10x, H 1.22-8.0x, I 3.2-7.2x, J 1.20-1.48x.
  - If a machine acts at the end of the text or on numbers outside its classes: **F** (`mgba-197` + `jemalloc-006`). Gain over A 3.3-7.3x, B 1.23-1.49x, C 2.6-7.6x, D 2.3-8.7x, E 0.59-2.2x, G 1.18-1.47x, H 0.91-1.40x. Slower than E in "2 of 32 machines know common ids; 2,000 of 70 distinct ids, ns per id and machine" (compiled for plain x86-64).
- size: texts of 2,000 numbers; shape: thousands of different numbers without a pattern: **F** (`mgba-197` + `jemalloc-006`). Gain over A 2.9-5.3x, B 3.4-5.7x, C 2.5-5.3x, D 2.3-4.4x, E 2.5-5.0x, G 3.4-5.7x, H 3.3-5.8x, I 2.9-5.3x, J 3.4-5.7x, K 0.99-1.03x.
- Anything else: **F** (`mgba-197` + `jemalloc-006`), the best over all measured cases without special needs. Gain over A 2.9-7.5x.

## Notes

- See the path `names-through-a-chain-of-scopes` if a name is looked for in one scope after the other.
- See the path `values-on-few-pages-filtered` if addresses are kept or dropped by a mark of their page.
- If a machine changes the text, the summary of I to K must be made again or extended before the next machine.
- The table for the classes takes 2 KB for each machine, stays from one text to the next, and pays only if numbers come back. With scattered numbers it costs time.
- H needs at most 8 states for 8 bits each in a word of 64 bits.
