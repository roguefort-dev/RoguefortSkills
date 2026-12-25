# Group numbers with a text in the key

Problem: Give each row the number of its group, where the key is made of columns of whole numbers and one column of texts.

Search words: group by, hash table, composite key, aggregation

## Versions

- **A** `seastar-008`: every row is written into one key of bytes, cell by cell, and looked up; the table keeps the keys of the groups
- **B** `seastar-008`: the same, but the rows of a batch are written before the first lookup, the keys of all rows are kept, and a group points to the key of its first row. Takes more memory.
- **C** `duckdb-005`: a byte string for each row that sorts like the columns (numbers with the highest byte first, text with an end mark); the keys of all rows are kept. Takes more memory.
- **D** `seastar-008` + `duckdb-108`: the rows of a batch are written into keys of bytes, one column after the other
- **E** `arrow-044`: hash and comparison work on the columns; a row is written as bytes only if its key is new
- **F** `arrow-044` + `duckdb-108`: the same, the hashes are made column by column for a batch
- **G** `duckdb-009`: a batch is looked up at once: candidates for all rows, comparison column by column, and the rows without a match go round again
- **H** `polars-022`: a key of fixed size: the numbers and a 128-bit hash of the text; the keys of a batch are made before the first lookup, and the table keeps the keys of the groups. Not if someone may choose the texts in order to make two hashes equal.
- **I** `polars-022`: the same, but the keys of all rows are kept and a group points to the key of its first row. Takes more memory. Not if someone may choose the texts in order to make two hashes equal.
- **J**: no key: one hash over all columns, on a match the columns of the first row of the group are compared. Not if the rows come in batches that are not kept.

## Go straight to

- hits: at most one row in ten starts a new group; shape: texts up to about 60 bytes: **H** (`polars-022`). Gain over A 1.45-1.78x, B 1.76-3.1x, C 2.0-3.8x, D 1.50-1.96x, E 1.58-2.1x, F 1.48-1.89x, G 1.72-2.1x, I 1.10-1.65x, J 1.52-1.86x.
  - If someone may choose the texts in order to make two hashes equal: **A** (`seastar-008`). Gain over B 1.14-1.85x, C 1.26-2.3x, D 0.98-1.17x, E 0.99-1.26x, F 0.90-1.18x, G 1.08-1.26x, J 0.94-1.14x.
- hits: at most one row in ten starts a new group; shape: texts of 150 bytes or more: **H** (`polars-022`). Gain over A 1.49-1.52x, B 1.69-3.6x, C 2.2-4.6x, D 1.60-1.66x, E 1.28-1.37x, F 1.22-1.28x, G 1.25-1.31x, I 1.06-1.26x, J 1.19-1.27x.
  - If someone may choose the texts in order to make two hashes equal: **G** (`duckdb-009`). Gain over A 1.17-1.19x, B 1.30-2.9x, C 1.72-3.7x, D 1.27-1.30x, E 1.02-1.05x, F 0.96-1.00x, J 0.92-1.01x.
- hits: a third of the rows or more start a new group; shape: texts up to about 60 bytes: **H** (`polars-022`). Gain over A 1.20-3.0x, B 1.45-2.7x, C 1.56-2.9x, D 1.28-2.0x, E 1.21-1.87x, F 1.13-1.75x, G 1.31-1.92x, I 1.06-1.40x, J 1.01-1.73x.
  - If someone may choose the texts in order to make two hashes equal: **J**. Gain over A 1.13-1.94x, B 1.30-1.94x, C 1.41-2.4x, D 1.08-1.51x, E 1.08-1.44x, F 0.99-1.38x, G 1.09-1.54x.
    - If the rows come in batches that are not kept: **E** (`arrow-044`). Gain over A 0.91-1.65x, B 0.96-1.50x, C 1.03-1.70x, D 0.93-1.13x, F 0.89-1.00x, G 0.96-1.09x. Slower than F in "1000 rows, 500 groups, texts of 3 to 12 bytes" (compiled with AVX-512).
- hits: a third of the rows or more start a new group; shape: texts of 150 bytes or more: **H** (`polars-022`). Gain over A 1.53-2.7x, B 1.62-3.9x, C 2.2-4.2x, D 1.66-2.3x, E 1.33-2.3x, F 1.30-1.90x, G 1.34-2.3x, I 1.04-1.19x, J 1.03-1.18x.
  - If someone may choose the texts in order to make two hashes equal: **J**. Gain over A 1.47-2.4x, B 1.57-3.4x, C 2.1-3.6x, D 1.56-2.0x, E 1.29-2.0x, F 1.22-1.65x, G 1.26-1.98x.
    - If the rows come in batches that are not kept: **F** (`arrow-044` + `duckdb-108`). Gain over A 1.17-1.45x, B 1.24-2.1x, C 1.70-2.2x, D 1.20-1.28x, E 1.02-1.21x, G 1.02-1.21x.
- Anything else: **A** (`seastar-008`), the best over all measured cases without special needs.

## Notes

- See the path `groups-by-two-small-keys` if all key columns are numbers.
- Take C only if the keys are also sorted.
- A secret start value in a fast hash does not make H and I safe against chosen texts: some inputs cancel it. That takes a keyed hash made for this purpose, with 128 bits of result and a secret key, which costs more time.
- Without such a hash, chosen texts can also make the table of every version slow, though not wrong.
- Two rows are equal if their bytes are equal. For columns of real numbers turn -0 into 0 and every NaN into the same one first, and compare the bits. A missing value needs a mark of its own in hash and key.
- The places in the array of keys were numbers of 32 bits: above 4 GB of keys take 64 bits.
- No version reserved memory for a known number of rows: the array of keys grows as it fills, for all rows (B, C, I) or for the groups (all others but J). If the number is known, reserve it.
- J needs only the number of the first row for each group. The table is of no use any more once these rows are gone.
- All versions were measured with the same table: a slot holds 32 bits of the hash and the number of the group (`duckdb-007`), so keys are compared only if these bits agree.
- Not exactly the same result: within an accident that does not happen by chance: H and I take two texts with the same 128-bit hash as equal, all others compare the texts.
