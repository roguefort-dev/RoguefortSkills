# Repeated text parsing

Problem: Parse a column of texts such as dates, where the same text can stand again and again.

Search words: distinct, timestamp, dictionary

## Versions

- **A**: every text is parsed
- **B** `duckdb-094`: the last text and its value are kept
- **C** `polars-038`: a small table with about as many places as the root of the number of texts; a collision overwrites the place
- **D**: a hash map with all texts seen so far. Takes more memory.

## Go straight to

- hits: all texts differ: **A**. Gain over B 1.02-1.13x, C 1.06-1.33x, D 1.49-12x.
- hits: about 20 different texts in random order; size: 500 texts; use: a parser that follows a format string: **D**. Gain over A 4.0-4.2x, B 4.0-4.3x, C 1.84-1.94x.
  - If memory is tight: **C** (`polars-038`). Gain over A 2.2x, B 2.2x.
- hits: about 20 different texts in random order; size: 30,000 texts or more: **C** (`polars-038`). Gain over A 1.57-9.4x, B 1.74-9.5x, D 0.84-1.68x. Slower than D in "30,000 texts parsed by format, 20 values" (compiled for plain x86-64).
- hits: about 20 different texts, in runs: **C** (`polars-038`). Gain over A 1.64-9.5x, B 0.95-2.2x, D 1.31-1.67x.
- hits: each text about 20 times in random order; use: a parser that follows a format string: **D**. Gain over A 2.2-4.0x, B 2.2-4.2x, C 1.99-3.8x.
  - If memory is tight: **C** (`polars-038`). Gain over A 0.94-1.91x, B 0.98-1.94x.
- hits: each text about 20 times in random order, or 500 texts with about 20 different ones; use: a quick parser for one fixed layout: **A**. Gain over B 1.12-1.13x, C 0.98-1.38x, D 0.91-1.94x.
- hits: each text about 20 times, in runs: **B** (`duckdb-094`). Gain over A 1.57-4.4x, C 0.83-1.36x, D 1.02-2.3x. Slower than C in "500 texts parsed by format, a twentieth as many values in runs of about 8" (compiled with AVX-512).
- Anything else: **C** (`polars-038`), the best over all measured cases without special needs. Gain over A 0.73-9.5x. Slower than A in "30,000 texts parsed with a fixed layout, a twentieth as many values" (compiled with AVX-512).

## Notes

- See the path `one-choice-from-a-long-index-reply` if one record is wanted out of a long text.
- See the path `dates-in-a-given-pattern` to make the parser itself faster.
- The texts have 19 bytes. A table pays only if the hash and the comparison of a text cost much less than the parser.
- The hash is a quick one. If strangers choose the texts, D can become slow; C only finds less.
- The result may depend on nothing but the text: a changed time zone or format needs an empty table.
- In B and C an empty text stands for a place that is still empty, so an empty text in the column would match without being parsed: test for it before. The hash here reads at least 8 bytes.
