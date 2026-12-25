# Texts that share a beginning

Problem: Unpack a list of texts that is stored as "this many bytes of the text before, then this rest", and give the place and length of each text.

Search words: prefix compression, front coding, parquet

## Versions

- **A**: each text is put together in memory of its own
- **B** `folly-017`: the same, but if one of the two parts is empty, the result points at the other part and nothing is copied. Not if the packed source may be freed or changed while the texts are in use.
- **C** `simdjson-024`: the sizes are added up first; all texts lie one after the other in one block. Not if single texts are freed while others are still in use.
- **D** `simdjson-024` + `folly-017`: one block for the texts that have both parts; else the result points at the only part. Not if the packed source may be freed or changed while the texts are in use. Not if single texts are freed while others are still in use.

## Go straight to

- shape: sorted paths, nearly every text shares a part with the one before: **C** (`simdjson-024`). Gain over A 3.8-5.9x, B 3.8-5.7x, D 1.00-1.07x.
  - If single texts are freed while others are still in use: **A**. Gain over B 0.97-1.00x.
- shape: words that share nothing, or mostly such: **B** (`folly-017`). Gain over A 19-26x, C 5.3-5.9x, D 1.08-1.31x.
  - If the packed source may be freed or changed while the texts are in use: **C** (`simdjson-024`). Gain over A 3.4-4.8x.
    - If single texts are freed while others are still in use: **A**.
- shape: many equal texts in a row: **D** (`simdjson-024` + `folly-017`). Gain over A 11-15x, B 1.21-1.48x, C 2.6-3.2x.
  - If the packed source may be freed or changed while the texts are in use: **C** (`simdjson-024`). Gain over A 4.4-5.3x.
    - If single texts are freed while others are still in use: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `dictionary-with-shared-endings` if the question is how to store the words and how to look one up.
- Measured with 2,000 and 200,000 texts.
- If the list comes from outside, test that no text asks for more bytes than the text before it has.
- In B and D a text can point into the memory of the text before it, so that one must live as long.
