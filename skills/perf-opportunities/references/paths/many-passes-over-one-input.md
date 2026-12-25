# Many passes over one input

Problem: Run a hundred passes over one sequence of ids; each pass looks for its own small set of ids and replaces or counts them.

Search words: bitmask

## Versions

- **A**: every pass goes over the whole sequence
- **B** `harfbuzz-002`: three words of bits summarise the ids of the sequence; a pass is skipped if one of its own three words shares no bit with them; made again after a change
- **C** `harfbuzz-002` + `dolphin-077`: the same summary, made again only when the next pass asks for it
- **D** `harfbuzz-002`: the same summary; new ids are only added to it, nothing is ever taken out
- **E** `ppsspp-253`: one byte of bits for 8 kinds of id; a pass that wants none of these kinds is skipped
- **F** `tantivy-009`: a bitmap with one bit for each possible id; a pass asks for each of its ids. Not if the ids are not numbers from a small known range.
- **G** `tantivy-009` + `h2o-025`: the bitmap, but sequences below 24 ids go through every pass. Not if the ids are not numbers from a small known range.

## Go straight to

- size: sequences of about 5 ids: **D** (`harfbuzz-002`). Gain over A 0.83-4.0x, B 0.96-1.06x, C 1.01-1.18x, E 1.05-5.5x, F 2.2-9.3x, G 1.05-7.3x. Slower than A in "nearly all can apply, only counting; 5 of text of 80 distinct ids, ns per pass" (compiled for plain x86-64).
- size: sequences of 40 ids or more: **F** (`tantivy-009`). Gain over A 0.92-35x, B 0.88-12x, C 0.88-12x, D 0.89-12x, E 0.92-29x, G 0.84-1.01x. Slower than B in "1 of 50 can apply, 400 ids each; 40 of text of 80 distinct ids, ns per pass" (compiled for plain x86-64), C in "1 of 50 can apply, 400 ids each; 40 of text of 80 distinct ids, ns per pass" (compiled for plain x86-64), D in "1 of 50 can apply, 400 ids each; 40 of text of 80 distinct ids, ns per pass" (compiled for plain x86-64), G in "a third can apply, 6 ids each; 40 of text of 80 distinct ids, ns per pass" (compiled with AVX-512).
  - If the ids are not numbers from a small known range: **D** (`harfbuzz-002`). Gain over A 0.98-6.0x, B 1.00-1.26x, C 0.99-1.27x, E 0.99-5.0x.
- size: sequences of about 40 ids; shape: few different ids; hits: one pass in 50 can apply, up to 30 ids each: **D** (`harfbuzz-002`). Gain over A 9.7-10x, B 1.29x, C 1.10-1.11x, E 7.8-8.4x, F 1.40-1.69x, G 1.41-1.64x.
- Anything else: **D** (`harfbuzz-002`), the best over all measured cases without special needs. Gain over A 0.83-10x. Slower than A in "nearly all can apply, only counting; 5 of text of 80 distinct ids, ns per pass" (compiled for plain x86-64).

## Notes

- After use of the bitmap, clear only the bits that were set, those of the new ids too.
