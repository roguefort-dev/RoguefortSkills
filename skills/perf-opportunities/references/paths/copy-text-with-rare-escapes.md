# Copy text with rare escapes

Problem: Copy a text up to the closing quote and decode the backslash escapes in it.

Search words: json, string parsing, unescape

## Versions

- **A**: nested tests for each byte
- **B** `flycast-213`: a table from state and byte to the next state, with a bit for the slow way
- **C** `postgresql-135`: the end of a run of plain bytes is found with a table of 256 entries, the run is copied with one call
- **D** `postgresql-135` + `haproxy-086`: the same, the end of the run found with 8 bytes in a word
- **E** `postgresql-135` + `duckdb-115`: the same, the end of the run found with 16 bytes in a register
- **F** `duckdb-115`: 16 bytes are loaded, stored to the output at once and tested; on a hit only the place is set back

## Go straight to

- size: any: **F** (`duckdb-115`). Gain over A 1.49-19x, B 1.64-14x, C 1.47-8.2x, D 1.11-4.2x, E 1.07-4.1x.

## Notes

- See the path `replace-one-character` if one byte is replaced by one other byte.
- See the path `signs-of-markup-written-as-names` if the signs are written as names, not read back.
- See the path `text-written-with-escapes` if the escapes are written, not read.
- See the path `wide-letter-found-by-one-byte` if one letter is looked for in a text with 16 bits for each.
- D, E and F read past the end of the text, and F also writes past the end of the output: keep at least 16 spare bytes behind both, or do the last bytes one by one.
- F needs an output apart from the input: in place, it writes over bytes that were not read yet.
- All versions rely on a closing quote. If it may be missing, test for the end as well.
