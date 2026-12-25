# Batches read ahead of use

Problem: Read blocks of rows from a slow store in order and work on them: how much is asked for in advance?

Search words: backpressure, async

## Versions

- **A**: a block is asked for when it is needed
- **B** `rocksdb-142`: one block ahead. Takes more memory.
- **C**: two blocks ahead, whatever their size. Takes more memory.
- **D** `postgresql-177`: four blocks ahead. Takes more memory.
- **E** `ppsspp-090`: the next 8 blocks after each read. Takes more memory.
- **F** `duckdb-126`: as many blocks as hold 300,000 rows. Takes more memory.
- **G** `duckdb-126`: as many blocks as fit into 40 MB, but at least one. Takes more memory.
- **H** `nats-082`: the next block when 60,000 rows are left. Takes more memory.
- **I** `rocksdb-143`: nothing ahead if a single answer is wanted, else as B

## Go straight to

- size: blocks of 100,000 rows or more (fewest ms in all): **C**. Gain over A 1.21-2.5x, B 1.00-1.28x, D 1.00x, E 1.00x, F 1.00-1.02x, G 1.00-1.02x, H 1.00-1.96x.
  - If memory is tight: **A**.
- size: blocks of about 1,000 rows (fewest ms in all): **F** (`duckdb-126`). Gain over A 16-61x, B 8.1-31x, C 5.4-20x, D 3.2-12x, E 1.80-6.8x, G 1.00x, H 15-60x.
  - If memory is tight: **A**.
- size: blocks of very different sizes (fewest ms in all): **F** (`duckdb-126`). Gain over A 1.40-2.2x, B 1.25-1.77x, C 1.15-1.48x, D 1.09-1.31x, E 1.02-1.06x, G 1.13-1.39x, H 1.32-2.0x.
  - If memory is tight: **A**.
- use: often only the first answer is wanted: **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x, G 1.00x, H 1.00x, I 1.00x. The first answer comes equally soon in all versions, but all that read ahead have asked for data in vain.

## Notes

- This is a counted model with a store that answers after 30 ms and sends 200 MB in a second. Count your own limit from these two and the speed of the work.
- Blocks that are under way when the reader stops must be cancelled or thrown away.
