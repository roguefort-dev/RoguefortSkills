# Number of each text

Problem: Give each different text in a column a number, in the order of first appearance.

Search words: intern, dictionary encoding, symbol

## Versions

- **A**: three searches in a hash table (is it there, read its number, put it in), and an allocation for each entry
- **B** `tigerbeetle-001`: one search that gives the entry or the free slot, and an allocation for each entry
- **C** `tigerbeetle-001`: one search; all entries lie one behind the other in one growing array, and a slot holds only the place of its entry
- **D** `tigerbeetle-001` + `duckdb-007`: the same, and the slot also holds 16 bits of the hash, which are compared first
- **E** `tigerbeetle-001` + `duckdb-007`: the same with 32 bits of the hash and a place of 32 bits, so the table grows without reading the texts
- **F** `tigerbeetle-001` + `duckdb-007` + `h2o-039`: the same, and an entry only points to the text in the source. Not if the source texts are freed or changed while the numbers are in use.

## Go straight to

- size: about 100 different texts: **B** (`tigerbeetle-001`). Gain over A 1.50-1.57x, C 1.02-1.03x, D 1.00-1.04x, E 1.00-1.12x, F 1.00-1.10x.
- size: 10,000 to 300,000 different texts among a million rows: **E** (`tigerbeetle-001` + `duckdb-007`). Gain over A 1.86-2.4x, B 1.33-2.2x, C 1.03-1.34x, D 1.01-1.32x, F 1.00-1.20x.
- size: a million rows, all texts different: **F** (`tigerbeetle-001` + `duckdb-007` + `h2o-039`). Gain over A 7.4-7.6x, B 7.3-7.5x, C 2.1-3.5x, D 1.82-3.2x, E 1.23-1.50x.
  - If the source texts are freed or changed while the numbers are in use: **E** (`tigerbeetle-001` + `duckdb-007`). Gain over A 5.1-6.0x, B 4.9-5.9x, C 1.72-2.4x, D 1.46-2.1x.
- Anything else: **E** (`tigerbeetle-001` + `duckdb-007`), the best over all measured cases without special needs. Gain over A 1.40-6.0x.

## Notes

- See the path `short-text-keys-in-a-table` if the texts are short and come one at a time.
- The places of 32 bits in E and F limit the size of the array with the entries.
- If the texts come from strangers, use a hash with a secret seed.
