# Base64 text in lines

Problem: Decode a Base64 text that may be cut into lines, and find wrong characters.

Search words: mime, whitespace, compress store

## Versions

- **A**: character by character: a table, a buffer of bits and a test for breaks
- **B** `v8-087`: groups of four until the first break, then character by character to the end
- **C** `curl-090` + `luajit-048`: groups of four; at a break character by character, and back to groups as soon as a group begins
- **D** `simdjson-070`: breaks are squeezed out first, 8 characters at a time, then as C. Takes more memory.
- **E**: the lines are joined into a new text first, then as C. Takes more memory.

## Go straight to

- shape: with line breaks: **C** (`curl-090` + `luajit-048`). Gain over A 2.0-2.9x, B 1.98-2.6x, D 2.3-4.3x, E 1.32-3.9x.
- shape: without line breaks: **B** (`v8-087`). Gain over A 2.2-2.8x, C 1.00-1.12x, D 2.3-3.6x, E 1.25-1.38x.
- Anything else: **C** (`curl-090` + `luajit-048`), the best over all measured cases without special needs. Gain over A 1.95-2.9x.

## Notes

- See the path `base64-text-decoded-over-itself` if there are never breaks in the text.
- C goes back to groups only when no bits are left over. If the lines are not a multiple of four long, this happens some characters after the break.
