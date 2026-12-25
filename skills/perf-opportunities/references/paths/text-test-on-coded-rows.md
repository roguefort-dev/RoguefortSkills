# Text test on coded rows

Problem: Find the rows of a column whose text contains a given piece; the texts are stored as codes into a dictionary.

Search words: substring search, like, columnar

## Versions

- **A**: the text of each row is tested
- **B** `duckdb-093`: a text is tested when its code is met for the first time, and the answer is kept
- **C** `duckdb-067`: all texts of the dictionary are tested once for each batch of rows; the rows look up the answer
- **D** `duckdb-093`: all texts are tested once and the answers are kept for all batches with this dictionary
- **E** `duckdb-093`: the same, and each row number is written without a branch; the end of the list moves on by 0 or 1

## Go straight to

- size: no more texts than rows: **E** (`duckdb-093`). Gain over A 1.66-56x, B 1.25-6.2x, C 1.12-26x, D 1.13-5.3x.
- size: about 100 times as many texts as rows: **A**. Gain over B 0.98-1.00x, C 69-70x, D 69-70x, E 69-71x.
- Anything else: **E** (`duckdb-093`), the best over all measured cases without special needs. Gain over A 0.01-56x. Slower than A in "1000 rows in batches of 1000, 100000 texts" (compiled for plain x86-64).

## Notes

- See the path `dictionary-rows-in-small-batches` if each row needs a value worked out from its text.
- See the path `counts-over-parts-with-own-dictionaries` if equal texts are counted over parts with different dictionaries.
- Count texts against all rows that share the dictionary, not against one batch.
- C to E also test texts that no row uses, so the test must not be able to fail.
- E needs room for all rows of a batch in the list of results.
- D and E must know that the dictionary is still the same, by a number or by holding it. A new one at the same address would get old answers.
