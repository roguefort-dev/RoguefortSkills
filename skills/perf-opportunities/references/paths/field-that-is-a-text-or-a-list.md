# Field that is a text or a list

Problem: Read a field that may hold a text, a list of texts or a table of texts.

Search words: tagged union

## Versions

- **A**: the value is copied into a general tree; one reader after the other is tried on the tree and copies what it needs
- **B**: the same tree, but a branch on its kind picks the reader, which takes the texts over without a copy
- **C** `curl-014`: no tree: the readers are tried on the input itself, texts first; each starts at the first byte again
- **D** `uv-021`: the first sign of the value (quote, bracket or brace) picks the reader
- **E** `sqlite-086`: the reader that fitted the field before is tried first, then the others

## Go straight to

- size: any: **D** (`uv-021`). Gain over A 1.76-1.98x, B 1.22-1.31x, C 1.02-1.13x, E 0.98-1.04x.

## Notes

- See the path `packages-chosen-with-going-back` if choices depend on each other and earlier ones must be undone.
- Only D knows at once what the value was meant to be, so its error message fits. In C and E the message comes from the last reader that failed.
- Skip blanks before you look at the first sign.
- The texts here had no escape signs, blanks or other kinds of values between them.
