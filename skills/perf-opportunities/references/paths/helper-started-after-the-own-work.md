# Helper started after the own work

Problem: A program has its own files to work on and also a helper program to run; the two do not need each other's results.

Search words: async, subprocess

## Versions

- **A**: the helper starts when the own work is done
- **B** `lz4-064`: the helper starts first and has a core of its own; then the own work starts. Not if all cores are busy with the own work.
- **C** `lz4-064`: the helper starts first and takes one of the workers until it is done

## Go straight to

- size: any (fewest ms (model)): **B** (`lz4-064`). Gain over A 1.20-2.0x, C 1.00-1.14x.
  - If all cores are busy with the own work: **C** (`lz4-064`). Gain over A 1.16-1.78x.

## Notes

- See the path `files-of-uneven-cost-in-batches` for the order of the own files.
- These are results of a computed model with assumed costs, not measured times.
