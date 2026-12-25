# Template filled for every match

Problem: Fill a template such as "\2, \1" for each match in a text and append it to the result.

Search words: regex, replacement, substitution, parse once, capture group

## Versions

- **A**: the template is read again for each match, its pieces are joined to a new text, and that is appended
- **B** `curl-097` + `duckdb-096`: the template is taken apart once before the loop over the matches; its pieces are joined to a new text for each match
- **C** `envoy-083`: the prepared template is kept in a table by its text, and the table is emptied when it is full; its pieces are joined to a new text for each match. Not if new templates arrive all the time, so that a table of prepared ones seldom holds the one that is asked for.
- **D**: the template is read again for each match, but each piece is appended to the result at once
- **E** `curl-097` + `duckdb-096` + `pebble-058`: taken apart once before the loop; the pieces are appended to the result at once
- **F** `envoy-083` + `pebble-058`: the prepared template from the table; the pieces are appended to the result at once. Not if new templates arrive all the time, so that a table of prepared ones seldom holds the one that is asked for.

## Go straight to

- size: 1 match in a text; shape: no reference or 2 in the template: **D**. Gain over A 2.3-3.7x, B 2.3-3.7x, C 1.65-1.99x, E 1.73-2.8x, F 1.01-1.15x.
- size: 1 match in a text; shape: 8 references in the template: **F** (`envoy-083` + `pebble-058`). Gain over A 2.8-2.9x, B 2.8-2.9x, C 1.17-1.22x, D 1.10-1.12x, E 2.6-2.7x.
  - If new templates arrive all the time, so that a table of prepared ones seldom holds the one that is asked for: **D**. Gain over A 2.5-2.6x, B 2.5-2.6x, E 2.3-2.4x.
- size: 30 matches in a text and more: **E** (`curl-097` + `duckdb-096` + `pebble-058`). Gain over A 2.7-7.7x, B 1.21-3.2x, C 1.15-3.2x, D 1.03-1.72x, F 0.89-1.01x. Slower than F in "no reference, 30 matches" (compiled for plain x86-64).
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 2.3-5.1x.

## Notes

- The table was measured with a cheap hash. With the safe hash of a library each look costs more, which counts if a text has only one match.
- The table is asked once for each text, not for each match.
- The templates here were ASCII. All versions but D read a template byte by byte; for other letters copy whole pieces.
