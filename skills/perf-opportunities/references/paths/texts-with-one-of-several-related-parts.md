# Texts with one of several related parts

Problem: Tell whether a path must be cleaned: it contains "/./" or "/../", or ends in "/." or "/..".

Search words: path normalization, swar, memchr, dot segments

## Versions

- **A**: four searches, one after the other, each byte by byte
- **B**: four searches of the library
- **C** `re2-025`: "/." is part of all four, so it is searched first, byte by byte; the four searches run only if it is found
- **D** `re2-025`: the same first search, done by the library
- **E**: one loop goes from slash to slash and looks at what follows
- **F** `haproxy-086`: the pair "/." is searched with 8 bytes in a word; only at a hit the bytes behind it are looked at
- **G**: the same with 16 bytes at a time

## Go straight to

- size: 8 to 60 letters: **F** (`haproxy-086`). Gain over A 2.3-3.7x, B 2.1-2.9x, C 1.83-2.6x, D 1.10-1.92x, E 1.79-2.6x, G 1.02-1.27x.
- size: 100 to 400 letters; hits: "/." is absent, or only in the paths that need cleaning (20% of them): **D** (`re2-025`). Gain over A 24-42x, B 1.52-2.2x, C 15-21x, E 15-25x, F 2.3-3.8x, G 1.12-2.1x.
- size: 100 to 400 letters; hits: "/." stands in every path but none needs cleaning, such as "/.git/": **G**. Gain over A 4.9-5.2x, B 1.14-1.23x, C 5.2-5.5x, D 1.40-1.45x, E 3.3-4.1x, F 1.08-1.22x.
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 2.2-22x.

## Notes

- One letter is a poor first test here: "." stands in most file names.
- The same idea fits any group of patterns that all contain one rare piece.
