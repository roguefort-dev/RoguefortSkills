# Clusters of a text

Problem: Find where each character that a user sees begins in UTF-16 text (combining marks, joined pictures, CR LF).

Search words: grapheme, unicode, surrogate

## Versions

- **A**: the rule for the borders is called for every character
- **B** `skia-056`: a bit map of all units that are never joined with each other; two such neighbours need no rule
- **C** `sqlite-111`: two ASCII neighbours need no rule
- **D** `duckdb-105`: the whole text is tested once; if all is ASCII, every unit stands alone
- **E**: eight units and the next one are tested at once for the range 0x20 to 0x2FF; two neighbours in the range need no rule

## Go straight to

- shape: Latin text, also with accents, marks or some pictures: **E**. Gain over A 1.30-49x, B 0.99-5.7x, C 1.03-18x, D 1.13-56x.
- shape: Chinese: **B** (`skia-056`). Gain over A 6.7-8.8x, C 7.0-9.0x, D 6.9-9.5x, E 6.8-9.0x.
- shape: Korean: **A**. Gain over B 0.96-0.98x, C 0.97-0.98x, D 1.04-1.13x, E 0.97-0.99x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.98-49x.

## Notes

- See the path `place-of-the-nth-character` if characters are counted to a place in UTF-8 text.
- See the path `column-in-16-bit-units` if a place in UTF-8 text is wanted as a number of 16-bit units.
- See the path `validate-mostly-plain-text` if the text is only tested for valid UTF-8.
- CR must not count as simple: it is joined with LF.
- The rule here was a short form with a small table. The one of a library costs more, so the tests in front of it gain more.
- Make the bit map from the same version of Unicode as the rule.
