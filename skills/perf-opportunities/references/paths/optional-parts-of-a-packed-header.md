# Optional parts of a packed header

Problem: A packed header has a word of flags and then the optional parts, each of its own length; decode the parts that a caller asks for.

Search words: bitmask, lazy decoding

## Versions

- **A**: the parts are decoded from the front to the end; only a question for a single part stops early
- **B** `redis-049`: a mask holds the parts that are still wanted, and the loop ends when it is empty
- **C** `postgresql-035`: the last wanted part is worked out first, and the loop ends there
- **D** `sqlite-080`: the decoded parts of the last header are kept beside it with the place reached, and the next question goes on from there. Not if the header can change between two questions.

## Go straight to

- use: one question for each header; shape: a single part near the front, or two parts at the end, or all parts: **A**. Gain over B 0.96-1.04x, C 0.96-1.02x, D 1.04-1.17x.
- use: one question for each header; shape: several parts, the last of them not at the end: **B** (`redis-049`). Gain over A 1.61-3.7x, C 0.98-1.05x, D 1.06-1.08x.
- use: several questions in a row for the same header: **D** (`sqlite-080`). Gain over A 1.19-5.9x, B 1.21-2.1x, C 1.22-2.1x.
  - If the header can change between two questions: **C** (`postgresql-035`). Gain over A 0.96-4.0x, B 0.96-1.06x.
- Anything else: **B** (`redis-049`), the best over all measured cases without special needs. Gain over A 0.96-3.8x.

## Notes

- D must forget its parts when another header takes the same place in memory.
