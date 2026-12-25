# Names most like a given one

Problem: Find the names of a list that share the largest part of their letters, in order, with a given name.

Search words: fuzzy, sequence matcher, similarity

## Versions

- **A**: the exact share is worked out for each name
- **B** `sqlite-099`: a bound from the two lengths, then one from the letters that both have; the exact share only if both pass
- **C** `sqlite-099` + `duckdb-096`: the same, and the letters of the given name are counted only once
- **D** `tantivy-008`: the exact work stops when the rest of the name cannot reach the limit any more
- **E** `sqlite-099` + `tantivy-008`: both bounds first, then the work that stops early
- **F** `duckdb-096`: for each letter a word of bits says where it stands in the given name; one step of whole words for each letter of the other name. Not if a name can have more letters than a word has bits.
- **G** `sqlite-099` + `duckdb-096`: both bounds first, then the words of bits. Not if a name can have more letters than a word has bits.

## Go straight to

- size: any: **C** (`sqlite-099` + `duckdb-096`). Gain over A 2.9-15x, B 0.97-1.23x, D 2.4-4.1x, E 0.95-1.11x, F 2.2-14x, G 0.84-1.00x. Slower than G in "20 best of all" (compiled for plain x86-64).

## Notes

- The words of bits here have 16 bits, for names of up to 16 letters.
- With "the best few", the limit is the worst of the best so far; good names first make it sharp early.
