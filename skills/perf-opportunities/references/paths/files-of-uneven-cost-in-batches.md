# Files of uneven cost in batches

Problem: Work on many files with eight workers, but keep the number of files that are in memory at one time limited.

Search words: semaphore, backpressure, memory limit

## Versions

- **A**: files are taken in batches; all workers wait until the slowest file of the batch is done
- **B** `tigerbeetle-093`: a fixed number of slots; a finished file gives its slot to the next one at once
- **C** `pebble-121`: no limit on the number, but on the sum of the sizes in work. Not if the sizes are not known before.
- **D** `tigerbeetle-093`: the same slots, but the list is sorted, largest files first. Not if the sizes are not known before.
- **E**: no limit: all files are handed to the workers at once. Takes more memory.

## Go straight to

- use: time counts; shape: files of about the same size (fewest ms (model)): **B** (`tigerbeetle-093`). Gain over A 1.01-1.15x, C 1.00-1.09x, D 1.00x, E 1.00x.
- use: time counts; shape: sizes differ a lot (fewest ms (model)): **D** (`tigerbeetle-093`). Gain over A 1.06-6.2x, B 1.01-1.16x, C 1.01-6.1x, E 1.01-1.16x.
  - If the sizes are not known before: **B** (`tigerbeetle-093`). Gain over A 1.05-5.4x, E 1.00x.
- use: memory counts (fewest MB held at most (model)): **C** (`pebble-121`). Gain over A 1.01-2.3x, B 1.01-8.1x, D 1.17-14x, E 7.8-250x.
  - If the sizes are not known before: **A**. Gain over B 1.00-6.9x, E 5.2-222x.

## Notes

- See the path `helper-started-after-the-own-work` for a second program that waits until all files are done.
- These are results of a computed model with assumed costs, not measured times. Look at the kind of result, not at the last digit.
- A file above the whole limit of C runs alone.
- Without batches the files are finished in another order. If the output must have the order of the list, sort it at the end.
