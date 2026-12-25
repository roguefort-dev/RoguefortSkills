# Merge width under a memory budget

Problem: Merge many sorted files whose batches have different sizes, with a budget of memory for the batches that are held.

Search words: external sort, spill, k-way merge, fan-in, memory limit

## Versions

- **A**: always ten files at a time, whatever their batches need. Not if the budget must be kept.
- **B**: two files at a time
- **C**: the number of files is worked out from the largest batch of all files
- **D** `datafusion-121`: the largest batch of each file was stored with it; files are added while their batches fit
- **E** `datafusion-121`: the same, files with small batches first
- **F** `datafusion-121` + `datafusion-120`: the same as D, but no more files than the last merge needs

## Go straight to

- shape: all batches of about the same size; use: bytes read count (fewest bytes): **F** (`datafusion-121` + `datafusion-120`). Gain over A 1.00-1.63x, B 3.0-4.4x, C 1.00-1.47x, D 1.00-1.47x, E 1.00-1.47x.
- shape: batches of different sizes; use: bytes read count (fewest bytes): **A**. Gain over B 2.6-3.0x, C 2.6-3.0x, D 1.00-2.1x, E 1.00-16x, F 1.00-2.1x.
  - If the budget must be kept: **F** (`datafusion-121` + `datafusion-120`). Gain over B 1.27-3.0x, C 1.27-3.0x, D 1.00-1.14x, E 0.99-8.1x.

## Notes

- See the path `files-merged-in-several-rounds` if a fixed number of inputs is the limit.
- Two files always have to fit; if two of the largest batches need more than the budget, no choice keeps it.
