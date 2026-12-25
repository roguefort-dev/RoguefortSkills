# Join codes of two dictionaries

Problem: Join two columns of texts that are stored as codes, each with a dictionary of its own.

Search words: dictionary encoding, hash join, remap, columnar

## Versions

- **A**: the text of every row is hashed and compared, on both sides
- **B** `duckdb-093`: the right side is grouped by code; the hash of each entry of the left dictionary is kept, texts are still compared
- **C** `questdb-041`: a left code is translated into a right code when it is met first, and the answer is kept, also for texts that are absent
- **D** `questdb-041`: the whole left dictionary is translated before the first row

## Go straight to

- shape: several rows for each text in the dictionary: **D** (`questdb-041`). Gain over A 2.7-18x, B 2.2-13x, C 1.54-4.2x.
- shape: far more texts in the dictionary than rows: **A**. Gain over B 4.2-4.5x, C 2.7-2.9x, D 5.0-5.5x.
- Anything else: **D** (`questdb-041`), the best over all measured cases without special needs. Gain over A 0.18-18x. Slower than A in "1000 rows join 1000, 10000 texts, 100% shared" (compiled for plain x86-64).

## Notes

- See the path `counts-over-parts-with-own-dictionaries` if equal texts are counted over many parts, each with a dictionary of its own.
- See the path `dictionaries-merged-into-one` if the parts must become one column with one dictionary.
- B, C and D need a dictionary of the right side that holds no text twice.
- Each left row got only the first right row with the same text. For all pairs keep a list of right rows for each code.
