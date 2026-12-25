# Part of an inline text

Problem: Cut a part out of a text of at most 12 bytes that is stored inside its 16-byte view.

Search words: substring, small string, string view

## Versions

- **A**: the copy routine with the length of the part
- **B**: a loop over the bytes
- **C** `datafusion-127`: the text as one number of 128 bits: a shift by the start and a mask for the length
- **D** `croaring-054`: 16 bytes are loaded from the start of the part, and a mask from a table clears the rest. Not if nothing behind the view may be read.

## Go straight to

- size: any: **D** (`croaring-054`). Gain over A 7.0-10x, B 7.6-9.5x, C 2.9-3.5x.
  - If nothing behind the view may be read: **C** (`datafusion-127`). Gain over A 2.3-3.4x, B 2.5-3.2x.

## Notes

- The load of 16 bytes reaches up to 12 bytes behind the view: take another way for the last one of an array.
- The bytes behind the text in a view must be zero, or equal texts will not be equal.
- With two words of 64 bits instead of one of 128, a shift by the full width needs care: many languages leave it undefined.
- The part must lie inside the text, so cut its start and its length first. For a part that reaches too far the copy routine stops with an error, but the shift gives a wrong text.
