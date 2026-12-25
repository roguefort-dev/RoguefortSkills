# Choice of files to merge

Problem: Choose which sorted files to merge next while small ones keep arriving.

Search words: lsm, compaction, merge policy, tiered, write amplification

## Versions

- **A**: whenever there are two files or more, the largest group that fits the limit is merged
- **B**: the largest files that fit, but only when a full group is there
- **C**: the smallest files, when a full group is there
- **D** `victoriametrics-020`: files sorted by size; the run of neighbours with the greatest total for its largest member is merged, if the ratio is good enough
- **E** `victoriametrics-020` + `clickhouse-099`: the same, but fewer files at once and a lower ratio the nearer the number of files is to a limit

## Go straight to

- use: as few rows as possible written again (fewest rows written): **D** (`victoriametrics-020`). Gain over A 269-548x, B 6.2-49x, C 39-110x, E 1.10-1.35x.
- use: few files for readers, while merges end at once (fewest files on average): **C**. Gain over A 0.11-25x, B 674-1067x, D 1.61-2.8x, E 1.70-2.4x. Slower than A in "equal files, up to 15 per merge, files" (compiled for plain x86-64).
- use: few files at worst, while merges have a limited speed (fewest files at most): **C**. Gain over A 3.3-17x, B 18-89x, D 0.55-2.8x, E 10-57x. Slower than D in "one large in 500, up to 15 per merge, files with a slow worker" (compiled for plain x86-64).

## Notes

- See the path `buffer-cut-into-files` for the size of the first files.
- See the path `sorted-files-under-many-writes` for the choice between levels, files of like size and a log of values.
- This is a count in a model with 20,000 arrivals (4,000 for A), no time is measured.
- A has the fewest files only because it writes everything again for each new file, and because all rows of its shorter run still fit into one file.
- Few files on average (C) cost many rows written again: weigh how often the data is read against how often it is written.
- Not exactly the same result: within the set of files at any moment: no row is lost.
