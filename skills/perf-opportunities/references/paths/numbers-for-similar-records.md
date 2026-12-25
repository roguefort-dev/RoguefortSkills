# Numbers for similar records

Problem: Choose the numbers of records so that the lists of record numbers for each term become small and few blocks must be read.

Search words: bisection, reorder, inverted index

## Versions

- **A**: the records are numbered as they arrive
- **B** `lucene-046`: the records are split into two halves again and again, and records change sides as long as this brings common terms together. Not if the numbers of the records are given.
- **C**: the records are sorted by the two smallest hashes of their terms. Not if the numbers of the records are given.
- **D**: the records are sorted by their terms, the most frequent term first. Not if the numbers of the records are given.

## Go straight to

- use: the size counts, and each block has one width (fewest bits per number): **D**. Gain over A 0.98-1.11x, B 1.04-1.12x, C 1.00-1.05x.
  - If the numbers of the records are given: **A**.
- use: the size counts, and large gaps are stored apart; shape: records of several topics in mixed order (fewest bits per number): **B** (`lucene-046`). Gain over A 1.23-1.27x, C 1.22-1.26x, D 1.20-1.25x.
  - If the numbers of the records are given: **A**.
- use: the size counts, and large gaps are stored apart; shape: the records arrive by topic, or have no topics (fewest bits per number): **A**. Gain over B 1.02-1.05x, C 0.98-1.28x, D 0.97-1.29x.
- use: blocks read for records with two terms; shape: about 20 topics in mixed order (fewest per query): **B** (`lucene-046`). Gain over A 2.2x, C 2.0x, D 2.1x.
  - If the numbers of the records are given: **A**.
- use: blocks read for records with two terms; shape: the records arrive by topic, or there are very many topics or none (fewest per query): **A**. Gain over B 0.98-1.04x, C 0.95-2.1x, D 0.93-2.2x.

## Notes

- Not exactly the same result: within the numbering of the records.
