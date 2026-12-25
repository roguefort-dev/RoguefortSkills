# Signs of markup written as names

Problem: Copy a text into a page and write the signs & < > and " as their names (&amp; and so on).

Search words: html escape, xml, memchr

## Versions

- **A**: each byte is looked up in a table; the name of a sign or the byte itself is appended
- **B** `luajit-080`: the replace function of the library is called once for each of the four signs
- **C** `luajit-080`: the same, but only for the signs that a search finds in the text
- **D** `jpegturbo-032`: 8 bytes are tested as one word and appended at once if there is no sign among them, else byte by byte
- **E** `simdjson-095`: 16 bytes are stored to the output and tested; at the first sign the output is set back to its place, the name is written, and the loop goes on behind it
- **F** `simdjson-095` + `yyjson-010`: a flag beside the text says that it holds no sign, and it is copied as one block; else as E. Not if nothing says beforehand which texts hold no sign.
- **G** `haproxy-086`: the next sign is searched with 8 bytes in a word, and the piece before it is copied with one call

## Go straight to

- hits: most texts hold no sign: **F** (`simdjson-095` + `yyjson-010`). Gain over A 2.8-42x, B 17-36x, C 4.5-12x, D 1.66-8.7x, E 1.35-4.2x, G 1.67-6.7x.
  - If nothing says beforehand which texts hold no sign: **E** (`simdjson-095`). Gain over A 2.0-11x, B 4.0-22x, C 2.2-4.3x, D 1.16-2.4x, G 0.94-1.81x.
- hits: most texts hold signs: **E** (`simdjson-095`). Gain over A 1.12-5.1x, B 3.0-6.6x, C 3.1-5.6x, D 1.14-2.3x, F 0.90-1.01x, G 1.40-2.2x.
- Anything else: **E** (`simdjson-095`), the best over all measured cases without special needs. Gain over A 1.12-11x.

## Notes

- See the path `copy-text-with-rare-escapes` if the other direction is wanted: signs with a backslash are turned back.
- See the path `text-for-a-page-mostly-clean` if each text is handed on by itself, and most of them hold no sign.
- See the path `text-written-with-escapes` if the text is written as JSON.
- E writes up to 16 bytes behind the end of its output, so make room for them. The last bytes of the text are done one by one.
- The flag of F was set when the text was read; that is not in the time. Every change of the text must clear it.
- In B and C the sign & must be replaced first, or the names of the other signs are changed again.
