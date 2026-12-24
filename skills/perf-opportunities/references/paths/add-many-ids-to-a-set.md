# Add many ids to a set

Problem: Add batches of 32-bit ids to a set.

## Versions

- **A**: a general hash set, one insert for each id
- **B** `croaring-001`: chunks of 65,536 ids, each a short list in no order or a bitmap; ids added one by one
- **C** `croaring-001` + `clickhouse-057`: the same, but neighbouring ids of a batch that fall in one chunk look the chunk up once
- **D** `croaring-001`: chunks, each a sorted list of up to 4,096 ids or a bitmap, id by id
- **E** `croaring-009`: the batch sorted and cut by chunk; each part goes into the sorted list of its chunk with one move from the back
- **F** `croaring-029`: the same, but each part is merged with the list of its chunk into a new list
- **G**: one sorted array for all ids

## Go straight to

- shape: one long run of ids: **F** (`croaring-029`). Gain over A 12-13x, B 1.78-1.94x, C 1.05-1.25x, D 1.52-1.59x, E 1.04x, G 1.36x.
- shape: ids close together; order: batches sorted: **C** (`croaring-001` + `clickhouse-057`). Gain over A 12x, B 2.1-2.3x, D 7.7-8.1x, E 4.9-5.1x, F 2.7-3.0x, G 59-74x.
- shape: ids close together; order: batches in any order: **B** (`croaring-001`). Gain over A 4.6-5.7x, C 1.03-1.22x, D 3.5-4.4x, E 3.4-4.1x, F 2.6-2.9x, G 30-31x.
- shape: ids far apart (one in 1,000 or fewer); use: speed counts: **A**. Gain over B 25-110x, C 25-109x, D 17-72x, E 18-74x, F 18-74x, G 1.24-3.9x.
- shape: ids far apart (one in 1,000 or fewer); use: memory counts (fewest bytes per id): **G**. Gain over A 1.71-2.7x, B 2.6-9.6x, C 2.6-9.6x, D 2.1-6.5x, E 2.1-6.5x, F 2.1-6.5x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `insert-a-sorted-batch-into-a-sorted-list` if the ids must stay in one sorted array.
- Sharded sets: choose the shard by the block number of the id (`victoriametrics-063`), not by a hash, or dense blocks are torn apart and take far more memory.
- Not exactly the same result: within the order in which a loop meets the ids: the hash set has none.
