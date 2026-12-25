# Settings written again with the same value

Problem: Settings are written often, mostly with the value they already have; a table is made from some of them.

Search words: dirty flag, coefficient, invalidation

## Versions

- **A**: the table is made again at each write
- **B** `snes9x-043`: the new value is compared with the old one; nothing is done if they are equal
- **C** `dolphin-018`: a write sets a mark; the table is made when it is read and the mark is set. Not if the places that read the table cannot test anything first.
- **D** `snes9x-043` + `dolphin-018`: the value is compared first, and only a new one sets the mark. Not if the places that read the table cannot test anything first.
- **E**: a write only stores the value; whoever reads the table compares the value with the one for which it was made. Not if the places that read the table cannot test anything first.

## Go straight to

- rate: the table is read after each write; hits: every write brings a new value: **E**. Gain over A 0.94-1.38x, B 0.92-1.38x, C 1.03-1.07x, D 1.01-1.03x.
  - If the places that read the table cannot test anything first: **A**. Gain over B 0.99-1.00x.
- rate: the table is read after each write; hits: 9 writes in 10 or more bring the old value: **B** (`snes9x-043`). Gain over A 4.3-56x, C 5.3-42x, D 1.05-1.41x, E 0.91-1.01x.
- rate: the table is read after 1 write in 16 or fewer: **E**. Gain over A 7.0-104x, B 1.39-69x, C 1.39-10x, D 1.32-5.2x.
  - If the places that read the table cannot test anything first: **B** (`snes9x-043`). Gain over A 1.01-72x.
- use: the table is dear, and only how often it is made counts (fewest tables): **E**. Gain over A 1.48-1276x, B 1.00-179x, C 1.00-516x, D 1.00-1.01x.
  - If the places that read the table cannot test anything first: **B** (`snes9x-043`). Gain over A 1.00-1075x.
- Anything else: **B** (`snes9x-043`), the best over all measured cases without special needs. Gain over A 1.00-72x.

## Notes

- See the path `links-between-blocks-after-each-pass` if lists have to follow changes of a program.
- E needs a value that can be kept beside the table. If a table hangs on many values, take D.
- A value that is changed and changed back before the table is read costs D a new table, and E none.
- A table was 256 entries, made in much less than a microsecond.
- If every write brings a new value and a table is read after each one, C to E save only the tables that are written again before they are read, about one in three here. That pays only if a table is dear: in the build with AVX-512 allowed, where a table was made several times faster, A and B were as fast or faster.
