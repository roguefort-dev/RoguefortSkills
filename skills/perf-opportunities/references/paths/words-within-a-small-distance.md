# Words within a small distance

Problem: Which words of a list can be turned into a given word by at most 1 or 2 changed, added or missing letters.

Search words: levenshtein, edit distance, spell check, automaton, symspell

## Versions

- **A**: a full table of distances for each word
- **B**: lengths are compared first, then only the cells near the diagonal are filled, with an end as soon as all are too large
- **C** `datafusion-085`: a column of the table is held as bits of one word (Myers). Not if the given word may have more than 64 letters.
- **D** `datafusion-085`: as C, lengths are compared first. Not if the given word may have more than 64 letters.
- **E** `bun-093` + `datafusion-085`: first the longest common subsequence as bits sorts out most words, the rest as C. Not if the given word may have more than 64 letters.
- **F** `bun-093` + `datafusion-085`: the same, lengths are compared first. Not if the given word may have more than 64 letters.
- **G** `datafusion-085`: lengths and then the sets of letters sort out most words, the rest as C. Not if the given word may have more than 64 letters.
- **H** `lucene-020`: the rows of the table become states of an automaton, made when they are first needed
- **I** `lucene-020` + `tantivy-041`: the same, and the states of the beginning shared with the word before are kept. Not if the words are not sorted.
- **J** `tantivy-041`: rows of the table, those of the shared beginning are kept. Not if the words are not sorted.

## Go straight to

- size: 100,000 words: **I** (`lucene-020` + `tantivy-041`). Gain over A 20-87x, B 3.0-8.5x, C 9.8-22x, D 2.8-8.9x, E 4.4-9.6x, F 1.18-5.6x, G 1.88-5.2x, H 1.80-2.4x, J 1.04-1.78x.
  - If the words are not sorted: **H** (`lucene-020`). Gain over A 11-42x, B 1.42-3.8x, C 4.8-9.5x, D 1.37-3.7x, E 2.2-4.2x, F 0.58-2.3x, G 0.90-2.1x. Slower than F in "100,000 words, query of 10 to 14 letters, distance 2, ns per word" (compiled with AVX-512).
- size: up to a few thousand words: **G** (`datafusion-085`). Gain over A 17-42x, B 2.1-2.5x, C 6.2-8.6x, D 2.3-2.8x, E 1.84-2.8x, F 1.12-1.17x, H 1.88-35x, I 1.58-34x, J 1.36-7.3x.
  - If the given word may have more than 64 letters: **B**. Gain over A 7.6-17x, H 0.85-14x, I 0.72-14x, J 0.62-3.4x. Slower than H in "3000 words, distance 1, ns per word" (compiled with AVX-512), I in "3000 words, distance 1, ns per word" (compiled for plain x86-64), J in "3000 words, distance 1, ns per word" (compiled for plain x86-64).
- Anything else: **H** (`lucene-020`), the best over all measured cases without special needs. Gain over A 0.76-42x. Slower than A in "100 words, distance 1, ns per word" (compiled for plain x86-64).

## Notes

- Counted in bytes: a letter of several bytes counts as several changes.
- I and J need the length of the beginning that each word shares with the one before; store it with the list.
- An empty given word needs a test of its own in C to G. The kept rows or states of I and J need room for the longest word.
