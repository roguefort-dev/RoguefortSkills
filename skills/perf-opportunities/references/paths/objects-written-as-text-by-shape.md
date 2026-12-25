# Objects written as text by shape

Problem: Write records as JSON text; many records share a shape, which is a list of names. Some names are hidden or need an escape.

Search words: serialize, quote, stringify, hidden class

## Versions

- **A**: each name is tested byte by byte for each record
- **B** `haproxy-086`: the test looks at eight letters at once, for each record
- **C** `postgresql-102`: one mark for each shape says that all its names are plain; then no name is tested. Not if the names of a shape can change after its first use.
- **D** `rocksdb-089`: for each shape the list of visible names is kept, each with a mark that it is plain. Not if the names of a shape can change after its first use.
- **E** `duckdb-096`: for each shape the text between the values is made once, with quotes, commas and escapes. Not if the names of a shape can change after its first use.

## Go straight to

- rate: several records or more for each shape: **B** (`haproxy-086`). Gain over A 1.04-1.08x, C 0.88-0.96x, D 1.02-1.07x, E 0.95-1.24x. Slower than C in "60 shapes" (compiled for plain x86-64).
- rate: nearly every record has a shape of its own: **A**. Gain over B 0.92-0.97x, C 1.17-1.21x, D 1.75-1.86x, E 3.0-3.4x.
- Anything else: **A**, the best over all measured cases without special needs.
