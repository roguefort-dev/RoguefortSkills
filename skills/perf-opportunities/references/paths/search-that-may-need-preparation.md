# Search that may need preparation

Problem: Find the first place of a pattern in a text; the same pattern may come once or many times.

Search words: substring search, memmem, setup cost, strstr

## Versions

- **A**: a skip table (Horspool) is made for each search
- **B**: letter by letter, with no preparation
- **C**: a skip table is made for each pattern and kept
- **D**: the first search with a pattern goes letter by letter; the second makes the skip table and keeps it
- **E** `h2o-025`: letter by letter for texts below 400 bytes in a first search, else the skip table
- **F** `abseil-007`: starts letter by letter and changes to the skip table when the comparisons have cost too much
- **G** `duckdb-018`: a vector search finds the first byte of the pattern, then the rest is compared
- **H** `re2-033`: a state machine whose transitions are computed when they are first needed and then kept

## Go straight to

- size: texts of about 16 bytes: **B**. Gain over A 1.69-2.1x, C 1.04-2.1x, D 1.02-1.11x, E 1.02-1.12x, F 1.12-1.18x, G 1.07-1.14x, H 1.62-6.7x.
- size: texts of about 300 bytes: **G** (`duckdb-018`). Gain over A 1.12-1.25x, B 1.75-2.0x, C 1.02-1.26x, D 0.98-2.1x, E 0.97-1.80x, F 1.28-1.42x, H 3.4-5.9x.
- size: texts of 30,000 bytes; shape: a pattern of 3 letters, or a first letter that is rare in the text, or a match within 100 bytes: **G** (`duckdb-018`). Gain over A 1.61-13x, B 1.65-4.6x, C 1.77-13x, D 1.54-4.3x, E 1.72-12x, F 1.99-12x, H 4.5-12x.
- size: texts of 30,000 bytes; shape: a pattern of about 20 letters, or a first letter that is common in the text and a match that comes early: **A**. Gain over B 0.94-3.9x, C 1.00-1.02x, D 0.96-4.0x, E 0.93-0.98x, F 0.96-1.00x, G 1.32-1.73x, H 2.0-6.9x.
- size: texts of 30,000 bytes; shape: only two letters, and a rare pattern that starts with the common one: **H** (`re2-033`). Gain over A 1.23x, B 1.15-1.62x, C 1.22-1.23x, D 1.16-1.62x, E 1.13-1.16x, F 1.22-1.23x, G 1.68-1.77x.
- Anything else: **G** (`duckdb-018`), the best over all measured cases without special needs. Gain over A 0.58-13x. Slower than A in "texts of 30,000, pattern of 20, 1 search, per text" (compiled with AVX-512).

## Notes

- With a single search C runs the code of A, and D runs the code of B. Differences between them in such a case mean nothing.
- All but H can need text length times pattern length for a hostile text and pattern. H reads each byte once, but needs 512 bytes for each letter of the pattern.
- Treat an empty pattern, and a pattern longer than the text, before the search.
- Kept tables grow with the number of patterns; set a limit if the patterns come from outside.
- H keeps its states in 16 bits, so its pattern must be shorter than 65,535 letters.
