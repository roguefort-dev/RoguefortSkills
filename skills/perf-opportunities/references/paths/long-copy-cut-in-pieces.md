# Long copy cut in pieces

Problem: Cut a copy that is longer than one item can hold into several items.

Search words: match length, lz77, encoder, deflate

## Versions

- **A**: pieces of 64 as long as more than 64 are left, then the rest, which can be too short for the cheap form
- **B** `snappy-007`: the last full piece is made shorter, so that the rest is at least 4 long

## Go straight to

- use: the size of the output counts; shape: near copies just above the limit (fewest bytes): **B** (`snappy-007`). Gain over A 1.04x.
- use: the size of the output counts; shape: far or much longer copies (fewest bytes): **A**. Gain over B 1.00x.
- use: only the time to write counts: **A**. Gain over B 1.03-1.87x.

## Notes

- See the path `copy-written-in-a-short-or-long-form` for the writing of one item.
- Not exactly the same result: within the place of the cuts; what is decoded is the same.
