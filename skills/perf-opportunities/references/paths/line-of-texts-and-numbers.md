# Line of texts and numbers

Problem: Append a line made of a few texts and numbers to an output buffer.

Search words: format string, itoa, printf, snprintf

## Versions

- **A**: a format string makes a new text, which is appended
- **B**: a format string writes into the output
- **C** `envoy-150`: one append for each part, with functions made for texts and for whole numbers

## Go straight to

- size: any: **C** (`envoy-150`). Gain over A 6.3-6.5x, B 3.2x.

## Notes

- See the path `log-line-from-its-parts` if the line also holds a date and time.
