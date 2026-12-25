# Text column in one piece

Problem: Change every text of a column to upper case or lower case; the column is one block of bytes with a list of borders, and the length of the texts stays.

Search words: uppercase, lowercase, ascii

## Versions

- **A**: each text cut out and changed with a table
- **B** `abseil-084`: each text cut out, letters changed with a range test
- **C** `polars-077`: all bytes of the block changed at once with a table
- **D** `polars-077` + `abseil-084`: all bytes at once with a range test, borders kept
- **E** `polars-077`: the block copied, then changed in place
- **F** `polars-077`: the same with a branch for each letter

## Go straight to

- size: any: **D** (`polars-077` + `abseil-084`). Gain over A 8.5-108x, B 1.75-132x, C 8.3-17x, E 1.45-2.7x, F 54-148x.

## Notes

- See the path `quoted-length-of-a-text-column` if quotes are counted.
- See the path `utf-8-test-of-a-text-column` if the bytes are tested.
- See the path `ascii-lowercase` if there is only one text.
- The range test leaves bytes of 128 and above as they are; check that the table in the code does the same.
- C to F give the result the borders of the input, and they also change bytes that belong to no text: cut a slice of a column to its own bytes first.
