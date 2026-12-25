# Is a name a keyword

Problem: Tell for each name of a source text whether it is one of a few dozen fixed keywords, and which.

Search words: perfect hash, lexer

## Versions

- **A**: compared with each keyword in turn, byte by byte when the lengths agree
- **B**: one match or switch over the texts, left to the compiler
- **C** `nginx-001`: a general hash table that is filled once
- **D** `haproxy-009`: only the keywords of the same length are compared, with the comparison of the library
- **E** `haproxy-009` + `croaring-054`: the same, but 16 bytes are loaded, the bytes behind the name cleared, and compared in one step. Not if up to 15 bytes behind the name may not be read.
- **F** `haproxy-009`: a hash of length, first two and last letters without collisions among the keywords, then one comparison by the library
- **G** `haproxy-009` + `croaring-054`: the same hash, then one comparison of 16 loaded bytes under a mask. Not if up to 15 bytes behind the name may not be read.
- **H** `haproxy-009` + `folly-060`: the same hash, then two loads that overlap, chosen by the length
- **I** `haproxy-009`: generated code: a branch by the length, then comparisons with constants

## Go straight to

- size: any: **G** (`haproxy-009` + `croaring-054`). Gain over A 3.5-8.0x, B 1.89-4.2x, C 1.82-2.4x, D 2.9-7.5x, E 1.55-2.9x, F 1.37-2.1x, H 1.08-2.0x, I 1.72-3.0x.
  - If up to 15 bytes behind the name may not be read: **H** (`haproxy-009` + `folly-060`). Gain over A 2.7-4.7x, B 1.42-2.2x, C 1.20-1.97x, D 2.4-4.0x, F 0.96-1.42x, I 1.33-1.81x.

## Notes

- See the path `fixed-set-of-texts-asked-often` if the texts are known only when the program runs, or there are hundreds of them.
- The hash without collisions must be searched anew when the list of keywords changes.
- Refuse names that are shorter than the shortest keyword or longer than the longest one first: the hash reads the first two letters, and the mask of E and G works for 1 to 16 bytes.
- G does not compare the length by itself. A name that can hold bytes of zero needs that test too.
