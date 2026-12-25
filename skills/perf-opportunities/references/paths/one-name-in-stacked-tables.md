# One name in stacked tables

Problem: Find one name in several sorted tables, where newer tables hide or delete names of older ones.

Search words: lsm, memtable, bloom filter, tombstone, sstable

## Versions

- **A**: a merged list is opened at the name; it steps over deleted names to the next living one
- **B** `pebble-166`: the same, but the list shows deleted names, so that it can stop at the wanted one
- **C**: the tables are searched one by one, the newest first; the first hit decides
- **D**: a cursor over all tables that keeps its decoded blocks, opened anew for each name
- **E** `sqlite-037`: one such cursor stays open; a block is decoded again only if the name is not in the present one

## Go straight to

- order: names from anywhere, or from a deleted block: **C**. Gain over A 1.37-7.3x, B 1.35-2.8x, D 5.4-21x, E 1.05-2.2x.
- order: rising names, close together: **C**. Gain over A 1.63-1.72x, B 1.60-1.73x, D 6.8-19x, E 0.80-1.17x. Slower than E in "one name, tables in different ranges, rising, close together" (compiled for plain x86-64).
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 1.37-7.3x.

## Notes

- See the path `names-in-stacked-tables-with-deletions` if all names of a range are wanted.
- See the path `skip-runs-without-key` if the tables are searched one by one already, and most of them do not hold the key.
- An open cursor shows the tables as they were when it was opened, and it keeps them from being removed.
