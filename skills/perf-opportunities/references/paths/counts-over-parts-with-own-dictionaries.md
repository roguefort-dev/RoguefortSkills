# Counts over parts with own dictionaries

Problem: Count equal texts over many parts of a table, where each part stores codes and has its own sorted dictionary.

Search words: group by, dictionary encoding, global ordinals, remap

## Versions

- **A**: the text of every row goes into one hash map
- **B** `duckdb-067`: codes are counted in an array for each part, then each text goes once into the hash map
- **C** `duckdb-093`: when a code of a part is met for the first time, the place of its text in the result is noted beside the dictionary
- **D** `questdb-041`: all dictionaries are merged into one for the query; a table for each part leads from its code to the common code
- **E** `questdb-041`: the same tables, made once and kept for later queries. Not if the parts or their dictionaries change from query to query.

## Go straight to

- size: about 100 texts in a dictionary:
  - Compiled for plain x86-64: **E** (`questdb-041`). Gain over A 8.0-16x, B 0.76-1.59x, C 1.48-2.0x, D 1.05-3.0x. Slower than B in "20 parts of 100000 rows, about 100 texts each, the same, ns per counted row" (compiled for plain x86-64).
    - If the parts or their dictionaries change from query to query: **B** (`duckdb-067`). Gain over A 5.0-21x, C 1.27-1.93x, D 1.37-1.91x.
  - Compiled with AVX-512 allowed: **B** (`duckdb-067`). Gain over A 5.0-20x, C 1.26-1.79x, D 1.49-1.95x, E 0.68-1.43x. Slower than E in "20 parts of 100000 rows, about 100 texts each, the same, 1 row in 100, ns per counted row" (compiled with AVX-512).
- size: thousands of texts in a dictionary, mostly the same in all parts; rate: all rows are counted: **E** (`questdb-041`). Gain over A 17-27x, B 4.5-11x, C 7.5-15x, D 8.1-33x.
  - If the parts or their dictionaries change from query to query: **B** (`duckdb-067`). Gain over A 1.78-5.6x, C 1.39-1.68x, D 1.78-3.2x.
- size: thousands of texts in a dictionary, mostly the same in all parts; rate: about one row in 100 is counted: **E** (`questdb-041`). Gain over A 3.7-7.5x, B 6.0-11x, C 4.3-7.0x, D 80-494x.
  - If the parts or their dictionaries change from query to query: **A**. Gain over B 1.04-3.0x, C 0.93-1.16x, D 15-133x.
- size: tens of thousands of texts in a dictionary, mostly different; rate: all rows are counted: **E** (`questdb-041`). Gain over A 5.7-5.8x, B 3.5-3.6x, C 4.8-4.9x, D 4.5-4.7x.
  - If the parts or their dictionaries change from query to query: **B** (`duckdb-067`). Gain over A 1.59-1.62x, C 1.33-1.36x, D 1.24-1.35x.
- size: tens of thousands of texts in a dictionary, mostly different; rate: about one row in 100 is counted: **C** (`duckdb-093`). Gain over A 1.57-1.92x, B 1.63-1.97x, D 85-91x, E 3.6-4.3x.
- Anything else: **B** (`duckdb-067`), the best over all measured cases without special needs. Gain over A 0.33-21x. Slower than A in "20 parts of 5000 rows, about 5000 texts each, mostly the same, 1 row in 100, ns per counted row" (compiled for plain x86-64).

## Notes

- See the path `dictionaries-merged-into-one` if the parts must end up with one common dictionary and new codes.
- See the path `dictionary-rows-in-small-batches` if each row only needs a value worked out from its text.
- See the path `join-codes-of-two-dictionaries` if two columns are joined, each with one dictionary of its own.
- See the path `text-test-on-coded-rows` if rows are found by a test on their text.
- E keeps a number of 32 bits for each text of each part, and the merged dictionary.
- Merging as in D needs sorted dictionaries without repeated texts.
- Not exactly the same result: within the order of the result: D and E find the texts in sorted order.
