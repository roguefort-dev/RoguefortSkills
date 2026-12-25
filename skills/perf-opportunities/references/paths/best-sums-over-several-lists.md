# Best sums over several lists

Problem: Find the k documents with the largest sum of scores over several lists sorted by document number.

Search words: top-k, wand, maxscore, inverted index, disjunction

## Versions

- **A**: all lists are walked together, every document in any of them is scored
- **B** `lucene-086`: one list after the other adds its scores to an array for a window of 4,096 documents; then the window is searched
- **C** `lucene-030`: the lists are ordered by their next document; all go forward to the first one where the maxima together can beat the worst kept sum. Not if the highest score of each list is not known in advance.
- **D** `lucene-030`: the same, and the maxima of the blocks are added up before a list moves. Not if the highest score of each block of a list is not known in advance. Not if the highest score of each list is not known in advance.
- **E** `lucene-031`: lists whose maxima together cannot beat the worst kept sum give no candidates; they are only asked. Not if the highest score of each list is not known in advance.
- **F** `lucene-031` + `tantivy-008`: the same, with a test before each further list whether the sum can still be reached. Not if the highest score of each list is not known in advance.
- **G** `lucene-031` + `lucene-086` + `duckdb-095`: strong lists are chosen anew for each window of blocks; candidates stand in arrays and are dropped without a branch. Not if the highest score of each block of a list is not known in advance. Not if the highest score of each list is not known in advance.
- **H** `lucene-031` + `lucene-086` + `duckdb-095` + `lucene-063`: the same, and small windows are joined. Not if the highest score of each block of a list is not known in advance. Not if the highest score of each list is not known in advance.

## Go straight to

- shape: rare lists with high scores beside frequent ones with low scores; use: k of about 10 and up to about four lists: **F** (`lucene-031` + `tantivy-008`). Gain over A 19-78x, B 4.9-38x, C 3.4-4.6x, D 3.0-3.3x, E 2.8-2.9x, G 4.2-5.1x, H 1.28-4.8x.
  - If the highest score of each list is not known in advance: **B** (`lucene-086`). Gain over A 2.0-3.8x.
- shape: two frequent lists; use: k of about 10: **G** (`lucene-031` + `lucene-086` + `duckdb-095`). Gain over A 13x, B 3.6-4.0x, C 32x, D 5.7x, E 17-18x, F 5.2-5.4x, H 1.02-1.04x.
  - If the highest score of each block of a list is not known in advance: **B** (`lucene-086`). Gain over A 3.3-3.5x, C 8.0-8.9x, E 4.3-4.9x, F 1.30-1.50x.
- use: k of about 1,000, or eight lists or more, or lists that are all alike: **B** (`lucene-086`). Gain over A 2.9-7.1x, C 3.4-12x, D 2.1-15x, E 2.4-7.8x, F 1.07-5.1x, G 1.73-5.8x, H 1.61-5.7x.
- Anything else: **B** (`lucene-086`), the best over all measured cases without special needs. Gain over A 2.0-7.1x.

## Notes

- See the path `best-hits-with-an-optional-part` if one of the lists is required.
- The scores must not be negative.
- Scores that are real numbers: the versions add them in another order, so sums can differ in the last digit, and a bound needs a small margin.
- Documents whose sum is 0: A keeps them while fewer than k are found, the others leave them out.
