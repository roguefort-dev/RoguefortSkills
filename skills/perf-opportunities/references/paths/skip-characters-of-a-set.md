# Skip characters of a set

Problem: Split a text into fields: skip characters of one set, then find the next character of a second set. The caller gives both sets.

Search words: strtok, delimiter, tokenizer

## Versions

- **A**: each character is searched in the set
- **B** `haproxy-097`: a table with 256 entries is made for each set
- **C** `haproxy-097`: one table with 256 entries for both sets, one bit for each
- **D** `sqlite-100`: one table gives the class of a character, and one loop over the text branches on the class
- **E** `simdjson-037`: two tables of 16 entries for each set, asked for 16 characters at once with a shuffle instruction. Not if a set can have more than eight different patterns in the low halves of its characters.

## Go straight to

- size: any: **E** (`simdjson-037`). Gain over A 1.43-19x, B 1.42-3.5x, C 1.46-3.4x, D 1.47-5.2x.
  - If a set can have more than eight different patterns in the low halves of its characters: **B** (`haproxy-097`). Gain over A 0.99-6.7x, C 0.88-1.14x, D 0.98-1.75x. Slower than C in "sets of 1, fields of 60, gaps of 30, in cache" (compiled for plain x86-64).

## Notes

- See the path `end-of-a-name-in-source-text` if the search is for the end of a name, with ranges known beforehand.
- See the path `first-byte-of-a-class` if the characters are known when the program is compiled.
- See the path `split-line-into-fields` if one known character, such as the space, separates the fields.
- The tables are made in each call, for 8,000 characters or more. For much shorter texts make them once and keep them.
- E needs SSSE3, which all processors with AVX have. The last 15 characters are done one by one.
- Eight patterns are always enough for a set of up to eight characters.
- In D a character can belong to only one of the two sets.
- Not exactly the same result: within the end of the text: if only blanks follow the last separator, D reports no field there, the others an empty one.
