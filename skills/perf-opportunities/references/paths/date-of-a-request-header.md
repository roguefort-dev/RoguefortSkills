# Date of a request header

Problem: Read the date of a header line (Sun, 06 Nov 1994 08:49:37 GMT, or one of two old layouts) as seconds since 1970.

Search words: http date, rfc, strptime, timestamp

## Versions

- **A**: a general reader walks over the pattern of each allowed layout until one fits
- **B** `folly-048`: the usual layout is read at fixed places; any text that does not fit goes to the general reader
- **C** `folly-048` + `simdjson-089`: the same, but the digits are gathered in one 64-bit word, tested and joined together
- **D** `duckdb-094`: the last text and its result are kept; a new text goes to the general reader
- **E** `duckdb-094` + `folly-048`: the last text is kept; a new text is read at fixed places
- **F** `duckdb-094` + `folly-048`: four texts are kept, the place chosen by a few characters; a new text is read at fixed places

## Go straight to

- hits: most dates differ from the ones before: **C** (`folly-048` + `simdjson-089`). Gain over A 1.46-1.56x, B 1.10-1.14x, D 1.52-1.62x, E 1.12-1.18x, F 1.16-1.18x.
- hits: about 9 of 10 dates have the same text as the one before:
  - Compiled for plain x86-64: **E** (`duckdb-094` + `folly-048`). Gain over A 3.4x, B 2.3x, C 2.1x, D 1.10x, F 1.09x.
  - Compiled with AVX-512 allowed: **D** (`duckdb-094`). Gain over A 3.1x, B 1.96x, C 1.86x, E 0.91x, F 1.00x.
- hits: dates repeat, but two or more senders take turns: **F** (`duckdb-094` + `folly-048`). Gain over A 2.3-2.4x, B 1.44-1.55x, C 1.35-1.39x, D 2.5-2.6x, E 1.54-1.67x.
- Anything else: **F** (`duckdb-094` + `folly-048`), the best over all measured cases without special needs. Gain over A 1.24-3.1x.

## Notes

- See the path `dates-in-a-given-pattern` if the pattern is only known at run time, or a whole column is read.
- Keep only results of texts that could be read, and compare the whole text with its length.
- Each thread needs its own kept texts.
