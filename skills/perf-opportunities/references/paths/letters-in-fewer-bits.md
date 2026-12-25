# Letters in fewer bits

Problem: Store texts of small letters, digits and a few signs, and read them back.

Search words: packed string, sixbit, ascii, compact string

## Versions

- **A**: one byte for each character
- **B**: six bits for each character, one after the other
- **C** `lucene-153`: six bits for each character; the last quarter of the text lies in the free bits of the other three, so that plain loops do the work
- **D** `dragonfly-116`: seven bits for each character, eight characters in seven bytes

## Go straight to

- use: the size in memory counts (fewest bits): **C** (`lucene-153`). Gain over A 1.33x, B 1.00x, D 1.17x.
- use: the time to store and to read counts: **A**. Gain over B 4.4-53x, C 1.10-4.4x, D 4.4-41x.

## Notes

- Six bits need an alphabet of at most 64 characters, seven bits need ASCII; other texts must stay as they are, with a mark.
