# Stream with few changed places

Problem: Write a text again in which some calls get a new value and everything else stays the same.

Search words: splice, substitution, source map

## Versions

- **A**: the text is cut into tokens that own their bytes; all tokens are written
- **B**: the tokens point into the source; all tokens are written
- **C** `harfbuzz-032`: one pass makes a list of the calls and of the stretches between them; each stretch is copied as a block
- **D** `curl-088`: the text is parsed at each writing; what lies before a call is copied as a block
- **E**: the places of the calls are kept; the whole text is copied, then the new values are written over the copy. Not if a new value can be longer or shorter than the old one.

## Go straight to

- use: each text is written once: **D** (`curl-088`). Gain over A 3.2-7.9x, B 2.1-5.2x, C 1.08-1.93x, E 0.79-1.13x. Slower than E in "400000 bytes, half are calls, 1 written, ns per byte" (compiled for plain x86-64).
- use: each text is written about ten times: **E**. Gain over A 1.88-27x, B 1.57-27x, C 1.08-4.5x, D 1.05-7.9x.
  - If a new value can be longer or shorter than the old one: **C** (`harfbuzz-032`). Gain over A 1.62-20x, B 1.43-20x, D 0.85-5.5x. Slower than D in "5000 bytes, half are calls, 10 written, ns per byte" (compiled with AVX-512).
- Anything else: **C** (`harfbuzz-032`), the best over all measured cases without special needs. Gain over A 1.62-20x.

## Notes

- See the path `rewrite-a-sequence-with-few-changes` if records are replaced instead of parts of a text.
- See the path `text-with-many-places-replaced` if the places are known and sorted beforehand.
- The source must live as long as the lists that point into it, in all versions but A.
- 1 in 50 to half of the tokens were calls.
