# One choice from a long index reply

Problem: Read a long JSON index with thousands of records, find the newest one whose rule fits, and use a few of its fields.

Search words: parsing, lazy parsing, partial parse, reverse scan

## Versions

- **A**: the reply becomes a general tree first; then every field of every record is parsed
- **B** `uv-021` + `simdjson-006`: a reader for this very form fills the records directly; every field is parsed and copied
- **C** `uv-021` + `simdjson-006` + `polars-038`: the same, and parsed rules are kept in a map by their text
- **D** `uv-021` + `simdjson-006` + `polars-038` + `mesen2-094`: the same; address, hash and time stay text and are parsed only for the chosen record
- **E** `uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080`: the same; fields that nobody needs are read and dropped
- **F** `uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013`: the same; fields that nobody needs are skipped by looking only at quotes and brackets
- **G** `uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013` + `ppsspp-236`: the same; the records point into the reply and copy no text. Not if the text of the reply cannot stay in memory while the records are used.
- **H** `uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013` + `sqlite-071`: as F, but the kept texts are counted, so that copies share them
- **I** `uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013` + `ppsspp-236`: as G, but the parsed rules stand in a table with 64 places. Not if the text of the reply cannot stay in memory while the records are used.
- **J** `uv-021` + `simdjson-006` + `duckdb-094` + `mesen2-094` + `sqlite-080` + `simdjson-013` + `ppsspp-236`: as G, but only the last parsed rule is kept. Not if the text of the reply cannot stay in memory while the records are used.
- **K** `uv-021` + `simdjson-006` + `mesen2-094` + `sqlite-080` + `simdjson-013` + `ppsspp-236`: as G, but each rule is parsed anew. Not if the text of the reply cannot stay in memory while the records are used.
- **L** `uv-021` + `simdjson-006` + `polars-038` + `sqlite-080` + `simdjson-013` + `ppsspp-236`: as G, but address, hash and time are parsed for every record. Not if the text of the reply cannot stay in memory while the records are used.

## Go straight to

- hits: a few different rules come again and again: **G** (`uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013` + `ppsspp-236`). Gain over A 7.1-7.3x, B 2.7x, C 2.6x, D 2.2-2.3x, E 2.1x, F 1.44-1.47x, H 1.69-1.71x, I 1.01-1.02x, J 1.03-1.05x, K 1.28-1.31x, L 1.42-1.47x.
  - If the text of the reply cannot stay in memory while the records are used: **F** (`uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013`). Gain over A 4.8-5.1x, B 1.84-1.87x, C 1.79x, D 1.55-1.56x, E 1.41-1.43x, H 1.16-1.18x.
- hits: every record has a rule of its own: **K** (`uv-021` + `simdjson-006` + `mesen2-094` + `sqlite-080` + `simdjson-013` + `ppsspp-236`). Gain over A 5.2-5.3x, B 1.95-2.1x, C 2.1-2.2x, D 1.74-2.2x, E 1.66-2.1x, F 1.24-1.53x, G 0.96-1.20x, H 1.42-1.61x, I 1.07-1.10x, J 0.98-1.08x, L 1.33-1.52x.
  - If the text of the reply cannot stay in memory while the records are used: **F** (`uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013`). Gain over A 3.4-4.3x, B 1.38-1.58x, C 1.47-1.67x, D 1.41x, E 1.34-1.35x, H 1.06-1.15x.
- Anything else: **F** (`uv-021` + `simdjson-006` + `polars-038` + `mesen2-094` + `sqlite-080` + `simdjson-013`), the best over all measured cases without special needs. Gain over A 3.4-5.1x.

## Notes

- See the path `own-file-read-back` if the program itself wrote the text and needs all records.
- See the path `repeated-text-parsing` if a whole column of texts is parsed and texts repeat.
- Texts with escapes cannot be borrowed as they stand; decode them into memory of their own.
- Fields that are skipped are not checked: an error in them stays unseen.
- The map of C to H and of L grows with the number of different rules. I has a fixed size.
- If a record names a field twice, A takes the first one and the others the last.
