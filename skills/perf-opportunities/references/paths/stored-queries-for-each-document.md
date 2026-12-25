# Stored queries for each document

Problem: Many queries are stored; tell for each new document which of them match. A query is a list of groups, some with a word that must not occur; a document matches if it holds a word of every group and not that word.

Search words: percolator, inverted index, reverse search, alerts

## Versions

- **A**: every query is run on the document
- **B** `re2-025`: a set of 64 bits is made of the words of the document and compared with a set of 64 bits for each group; the query is run only if all fit
- **C** `re2-025`: an index leads from each word to the queries that have it in their first group; only these are run
- **D** `re2-025`: the same, but each query stands in the index under its rarest group. Not if it is not known how often each word occurs.
- **E** `re2-026`: the index holds all words of all groups; each word reports to its queries, and only a query of which all groups have reported is tested for the word that must not occur

## Go straight to

- size: documents of about 20 words: **D** (`re2-025`). Gain over A 7.5-20x, B 5.7-19x, C 1.54-3.5x, E 1.06-1.46x.
  - If it is not known how often each word occurs: **E** (`re2-026`). Gain over A 6.1-15x, B 5.0-13x, C 1.27-3.3x.
- size: documents of about 300 words: **E** (`re2-026`). Gain over A 2.9-7.2x, B 3.2-7.5x, C 1.59-2.8x, D 0.90-1.08x. Slower than D in "200 queries, documents of 300 words, ns per query" (compiled for plain x86-64).
- use: running one query costs far more than a look-up (fewest per document): **E** (`re2-026`). Gain over A 11-34x, B 4.2-13x, C 2.4-3.5x, D 1.02-1.12x.
- Anything else: **E** (`re2-026`), the best over all measured cases without special needs. Gain over A 2.9-15x.

## Notes

- A query without a word that must occur has to be run on every document.
- The index is built before; that time is not in the numbers.
- With E a word that stands twice in a document must count once for a group.
- With 300 words in a document nearly every bit of the set of B is 1, and it rejected hardly any query.
- With 300 words and only 200 queries D was somewhat ahead of E in every run; with 5,000 queries or more the two were close in most runs, mostly with E in front.
