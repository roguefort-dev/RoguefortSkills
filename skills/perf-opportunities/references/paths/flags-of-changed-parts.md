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
- **K** `pebble-041` + `mgba-037` + `dolphin-173`: as I, but one more bit for each cache line of 512 bits, whose eight words are all read

## Go straight to

- rate: about one part in 10,000 marked: **J** (`haproxy-012`). Gain over A 127-1178x, B 20-201x, C 8.0-41x, D 2.4-28x, E 3.5-18x, F 2.8-8.8x, G 4.0-26x, H 2.8-28x, I 1.11-1.60x, K 1.00-2.3x.
- size: up to some 100,000 parts; rate: about one part in 100 marked, anywhere: **J** (`haproxy-012`). Gain over A 3.1-5.2x, B 1.74-2.3x, C 1.26-1.65x, D 3.3-4.3x, E 3.0-3.6x, F 1.69-2.1x, G 3.5-4.2x, H 1.56-1.79x, I 1.24-1.44x, K 1.66-1.93x.
- size: millions of parts; rate: about one part in 100 marked, anywhere: **I** (`pebble-041` + `mgba-037` + `dolphin-173`). Gain over A 2.2-2.9x, B 1.44-1.80x, C 1.13-1.30x, D 2.2-2.4x, E 1.93-2.2x, F 1.26-1.28x, G 2.3x, H 1.24-1.34x, J 1.43-1.49x, K 1.24-1.30x.
- rate: about one part in 100 marked, in runs: **C** (`simdjson-067`). Gain over A 6.7-12x, B 1.45-2.4x, D 1.11-1.27x, E 1.04-1.25x, F 0.96-1.34x, G 2.5-3.7x, H 2.4-3.5x, I 2.3-3.7x, J 2.4-3.3x, K 2.3-3.7x.
- rate: about a third of the parts marked: **C** (`simdjson-067`). Gain over A 0.90-3.3x, B 0.87-2.9x, D 1.14-3.8x, E 1.47-3.6x, F 1.09-1.60x, G 3.0-6.7x, H 2.1-5.0x, I 2.1-5.2x, J 2.4-4.9x, K 2.0-5.1x. Slower than B in "262144 flags, 30% set in runs of 64" (compiled with AVX-512).
- use: only marking counts: **A**. Gain over D 1.29-3.1x, G 1.82-7.5x, I 1.90-6.8x, K 1.86-7.7x.
- Anything else: **D** (`pebble-041`), the best over all measured cases without special needs. Gain over A 0.33-150x. Slower than A in "262144 flags, only the marks, for each mark" (compiled for plain x86-64).

## Notes

- See the path `objects-that-reach-into-the-next-page` if the changed pages are known, and long objects are visited once for each page.
- See the path `places-in-old-pages-to-look-at-again` if each stored slot must be visited, and only once.
- See the path `stores-of-young-objects-into-old-ones` if the question is whether a store must set a mark at all.
- The table of flags must be filled up to a multiple of 8 flags in B, of 64 in C and in G to I, of 256 in D to F, of 512 in K.
- G and H mark in the same way; only the collecting differs. In G to K each mark is tested first, and while many of them are new this branch is often guessed wrong.
- The list of J can take several bytes for each part, more than the flags themselves.
- If several threads mark parts, bits share a word and need atomic operations; bytes do not.
- Not exactly the same result: within the order of the parts: J gives them in the order in which they were first marked.
