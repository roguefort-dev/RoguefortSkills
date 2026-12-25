# Fixed set of texts asked often

Problem: Tell whether a text is one of a fixed set, and which one.

Search words: perfect hash, keyword, string match

## Versions

- **A**: an open hash table; all bytes of the text are hashed
- **B** `ripgrep-031`: a mask of the lengths that occur is tested before the table
- **C** `haproxy-009`: the hash reads only the shortest slice in which nearly all texts differ. Not if the set changes often.
- **D** `haproxy-009`: texts are found by their length first, then compared
- **E** `dragonfly-006`: a sorted list is gone through and left as soon as the place is passed
- **F**: a list is gone through for an equal text, lengths first
- **G** `nginx-001`: the number of buckets is searched so that few texts collide. Not if the set changes often.
- **H** `haproxy-009`: a seed for the hash is searched so that no texts collide. Not if the set changes often.
- **I** `haproxy-009` + `croaring-054`: the same; texts of 8 to 16 bytes are compared as two overlapping words. Not if the set changes often.

## Go straight to

- size: about 4 texts; hits: half of the questions or more: **I** (`haproxy-009` + `croaring-054`). Gain over A 0.99-2.0x, B 0.84-1.92x, C 0.89-2.3x, D 0.90-4.1x, E 1.46-4.8x, F 1.01-3.7x, G 1.18-2.1x, H 0.91-1.71x. Slower than B in "4 paths, 50% found" (compiled with AVX-512), C in "4 paths, 90% found" (compiled with AVX-512), D in "4 names of headers, 50% found" (compiled with AVX-512).
  - If the set changes often: **B** (`ripgrep-031`). Gain over A 0.94-1.37x, D 0.66-2.1x, E 1.36-2.5x, F 0.88-1.95x. Slower than D in "4 names of headers, 50% found" (compiled for plain x86-64), F in "4 names of headers, 50% found" (compiled for plain x86-64).
- size: about 4 texts; hits: hardly any: **D** (`haproxy-009`). Gain over A 1.19-2.2x, B 0.60-1.31x, C 0.98-1.99x, E 1.64-2.8x, F 1.06-1.25x, G 0.83-1.74x, H 0.81-1.65x, I 0.71-1.73x. Slower than B in "4 codes of 8, 5% found" (compiled for plain x86-64), G in "4 codes of 8, 5% found" (compiled for plain x86-64), H in "4 codes of 8, 5% found" (compiled with AVX-512), I in "4 codes of 8, 5% found" (compiled for plain x86-64).
- size: 30 to 500 texts: **I** (`haproxy-009` + `croaring-054`). Gain over A 1.12-4.2x, B 0.89-4.2x, C 1.03-3.4x, D 1.30-2.1x, E 4.1-18x, F 1.78-10x, G 0.82-1.91x, H 0.80-1.57x. Slower than B in "30 codes of 8, 5% found" (compiled with AVX-512), G in "30 names of headers, 5% found" (compiled with AVX-512), H in "30 names of headers, 5% found" (compiled with AVX-512).
  - If the set changes often: **B** (`ripgrep-031`). Gain over A 0.95-2.4x, D 0.93-1.20x, E 3.0-9.6x, F 1.23-8.2x.
- size: tens of thousands of texts: **B** (`ripgrep-031`). Gain over A 0.97-2.1x, C 1.41-2.3x, G 1.03-2.3x.
- size: up to about 30 texts; use: the time to build counts: **F**. Gain over A 1.14-1.62x, B 1.16-1.70x, C 2.1-74x, D 1.14-1.60x, E 1.79-4.5x, G 1.77-7.1x, H 1.36-274x, I 1.16-278x.
- size: 500 texts or more; use: the time to build counts: **A**. Gain over B 0.93-1.46x, C 13-63x, G 161-515x, H 697-1086x, I 699-1083x.
- size: up to about 30 texts; use: memory counts (fewest bytes): **F**.
- size: 500 texts or more; use: memory counts (fewest bytes): **A**. Gain over B 1.00x, C 1.00x, G 1.50-2.2x, H 8.0-16x, I 8.0-16x.
- Anything else: **B** (`ripgrep-031`), the best over all measured cases without special needs. Gain over A 0.69-2.4x. Slower than A in "20000 paths: building" (compiled for plain x86-64).

## Notes

- See the path `is-a-name-a-keyword` if the texts are a few dozen keywords that are known when the program is built.
- See the path `same-name-in-a-short-list` if the list is short and differs from place to place.
- See the path `short-tags-to-values` if all texts have at most 8 bytes, so that each fits into one number.
- See the path `fixed-set-of-numbers-asked-often` if the keys are whole numbers.
- See the path `values-of-known-keys-without-the-keys` if only texts of the set are asked for and the values are small.
- C cannot be made if no slice of up to 8 bytes tells the texts apart. H and I were built only up to 500 texts.
- Always compare the whole text at the end: other texts can have the same hash.
- D needs room for all texts of one length; it was built only for sets with at most 5 of them.
