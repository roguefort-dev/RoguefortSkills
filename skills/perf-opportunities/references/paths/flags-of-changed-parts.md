# Flags of changed parts

Problem: Mark changed parts of a heap, then collect all marked parts and clear the marks.

Search words: card table, dirty card, remembered set, write barrier

## Versions

- **A**: a byte for each part, all are read
- **B** `redis-130`: byte flags are read 8 at a time and clear words are skipped
- **C** `simdjson-067`: 64 byte flags at a time with vector compares, which give a mask of the set ones
- **D** `pebble-041`: a coarse flag for each 256 parts beside the byte flags
- **E** `pebble-041` + `redis-130`: the coarse flags, and inside a marked group 8 flags at a time
- **F** `pebble-041` + `simdjson-067`: the coarse flags, and inside a marked group 64 flags at a time
- **G** `mgba-037`: one bit for each part, tested before it is written; a word is gone through place by place
- **H** `mgba-037` + `dolphin-173`: the same, but only the set bits of a word are visited
- **I** `pebble-041` + `mgba-037` + `dolphin-173`: the same, with one more bit for each word of 64
- **J** `haproxy-012`: byte flags, and a flag that was clear puts its number into a list

## Go straight to

- rate: about one part in 10,000 marked: **J** (`haproxy-012`). Gain over A 152-1193x, B 24-203x, C 7.6-41x, D 2.5-29x, E 3.5-18x, F 2.9-9.0x, G 5.1-30x, H 3.3-28x, I 1.11-1.60x.
- size: up to some 100,000 parts; rate: about one part in 100 marked, anywhere: **J** (`haproxy-012`). Gain over A 3.1-14x, B 1.72-3.3x, C 1.23-1.34x, D 3.2-10x, E 2.9-4.6x, F 1.65-2.0x, G 2.8-4.0x, H 1.29-1.59x, I 1.16-1.30x.
- size: millions of parts; rate: about one part in 100 marked, anywhere: **I** (`pebble-041` + `mgba-037` + `dolphin-173`). Gain over A 2.1-2.9x, B 1.44-1.62x, C 1.16-1.26x, D 1.89-2.3x, E 1.76-1.93x, F 1.13-1.21x, G 1.83-1.94x, H 1.17-1.21x, J 1.39-1.52x.
- rate: about one part in 100 marked, in runs: **C** (`simdjson-067`). Gain over A 8.2-12x, B 1.72-2.5x, D 1.12-1.35x, E 1.05-1.33x, F 0.97-1.26x, G 1.40-3.2x, H 1.46-3.1x, I 1.36-3.2x, J 1.37-3.0x.
- rate: about a third of the parts marked: **C** (`simdjson-067`). Gain over A 0.94-2.9x, B 0.85-2.6x, D 1.15-3.1x, E 1.46-3.1x, F 1.19-1.58x, G 2.0-6.2x, H 2.1-5.0x, I 2.2-5.3x, J 2.5-4.9x. Slower than B in "262144 flags, 30% set in runs of 64" (compiled with AVX-512).
- size: up to some 100,000 parts; use: only marking counts: **A**. Gain over D 1.67-1.82x, G 1.57-1.83x, I 1.55-1.83x.
- size: millions of parts; use: only marking counts: **G** (`mgba-037`). Gain over A 1.65-1.84x, D 1.71-1.88x, I 0.93-1.00x.
- Anything else: **I** (`pebble-041` + `mgba-037` + `dolphin-173`), the best over all measured cases without special needs. Gain over A 0.24-745x. Slower than A in "262144 flags, 30% set in runs of 64" (compiled with AVX-512).

## Notes

- See the path `objects-that-reach-into-the-next-page` if the changed pages are known, and long objects are visited once for each page.
- See the path `places-in-old-pages-to-look-at-again` if each stored slot must be visited, and only once.
- See the path `stores-of-young-objects-into-old-ones` if the question is whether a store must set a mark at all.
- The table of flags must be filled up to a multiple of 8 flags in B, of 64 in C, of 256 in D to F.
- The list of J can take several bytes for each part, more than the flags themselves.
- If several threads mark parts, bits share a word and need atomic operations; bytes do not.
- Not exactly the same result: within the order of the parts: J gives them in the order in which they were first marked.
