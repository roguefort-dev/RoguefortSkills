# Add many ids to a set

Problem: Add batches of 32-bit ids to a set.

## Versions

- **A**: a general hash set, one insert for each id
- **B** `croaring-001`: chunks of 65,536 ids, each a short sorted list or a bitmap; ids added one by one
- **C** `croaring-001` + `clickhouse-057`: the same, but neighbouring ids of a batch that fall in one chunk look the chunk up once
- **D** `croaring-001`: one chunk's sorted list or bitmap, id by id
- **E** `croaring-009`: the batch goes into the sorted array with one move from the back
- **F** `croaring-029`: the batch is merged with the sorted array in one pass
- **G**: one sorted array for all ids

## Go straight to

- ids close together, batches sorted: **C** (`croaring-001` + `clickhouse-057`). Faster than A 12x, B 2.1-2.3x, D 7.7-8.1x, E 4.9-5.1x, F 2.7-3.0x, G 59-74x.
- ids close together, batches in any order: **B** (`croaring-001`). Faster than A 4.6-5.7x, C 1.03-1.22x, D 3.5-4.4x, E 3.4-4.1x, F 2.6-2.9x, G 30-31x.
- one long run of ids: **F** (`croaring-029`). Faster than A 12-13x, B 1.78-1.94x, C 1.05-1.25x, D 1.52-1.59x, E 1.04x, G 1.36x.
- ids far apart (one in 1,000 or fewer), and only speed counts: **A** (as described above). Faster than B 25-110x, C 25-109x, D 17-72x, E 18-74x, F 18-74x, G 1.24-3.9x. A sorted array then takes the least memory.

## Notes

- Sharded sets: choose the shard by the block number of the id (`victoriametrics-063`), not by a hash, or dense blocks are torn apart and take about 15x the memory.
