# String that begins with a run

Problem: Find every place of a string in a text, where the string holds a run of equal bytes, such as four blanks and a word.

Search words: memmem, substring search, memchr, rare byte, false positive

## Versions

- **A**: the first two bytes are compared at one place after another, then the rest
- **B** `memchr-001`: the first two bytes are compared at 16 places at once, then the rest at each hit
- **C** `memchr-001`: the same with the first and the last byte
- **D** `memchr-001` + `memchr-002`: the same with two unequal bytes of the string that are the rarest by a fixed table
- **E** `memchr-001` + `memchr-002`: the same with the first two neighbours that are not equal
- **F** `memchr-009`: one bit for each place in the string, moved along with each byte of the text; strings of up to 64 bytes

## Go straight to

- size: a text of about 256 bytes: **E** (`memchr-001` + `memchr-002`). Gain over A 8.5-8.8x, B 5.2-5.5x, C 1.36-1.45x, D 1.16-1.22x, F 2.7-3.0x.
- size: 64 KB of text; order: the run stands at the start or inside the string, or the string has none: **D** (`memchr-001` + `memchr-002`). Gain over A 12-61x, B 1.07-57x, C 0.90-16x, E 0.98-1.85x, F 3.1-11x.
- size: 64 KB of text; order: the rare byte comes first, the run behind it: **B** (`memchr-001`). Gain over A 13-14x, C 1.10-1.42x, D 1.19-1.37x, E 1.17-1.38x, F 13-14x.
- size: 64 KB of text; shape: text and string are one byte only: **F** (`memchr-009`). Gain over A 4.7-5.9x, B 4.4-5.5x, C 4.4-5.4x, D 4.4-5.5x, E 4.4-5.5x.
- Anything else: **D** (`memchr-001` + `memchr-002`), the best over all measured cases without special needs. Gain over A 1.07-61x.

## Notes

- See the path `find-substring` if the string holds no run.
- See the path `start-of-a-pattern-of-classes` if a place of the pattern allows several bytes.
- See the path `closing-tag-in-a-string` if the only question is whether one short phrase occurs.
- See the path `word-in-16-bit-text-any-case` if the text is stored in units of 16 bits and capitals do not matter.
- B to E can take the time of text times string if most places pass the first test. If somebody else chooses text and string, F has a time that does not depend on them.
- The string must have at least two bytes; one byte needs a plain byte search.
- The table for D holds how often each byte occurs in usual texts and programs.
- If the rare byte comes first, D and E test the same two bytes as B.
- D and E choose their two bytes in each call, also for the short texts. Who looks for one string in many texts needs to choose only once.
