# Files shared out among workers

Problem: Divide a list of files among eight workers; some files turn out not to be needed.

Search words: work stealing, load balance, shared counter

## Versions

- **A**: the list is cut into equal shares; each worker drops the files that it does not need
- **B** `datafusion-116`: files that are not needed are dropped first, then the list is cut into equal shares
- **C** `datafusion-116`: the same, but the files are dealt out in turn
- **D** `datafusion-116` + `kafka-008`: files are dropped, sorted by size, and each goes to the worker with the least work so far. Not if the sizes are not known before.
- **E** `datafusion-116` + `ffmpeg-210`: files are dropped; the rest stands in one queue, and each worker takes the next one when it is done
- **F** `datafusion-116` + `ffmpeg-210`: the same queue, sorted, largest files first. Not if the sizes are not known before.
- **G** `datafusion-116` + `ffmpeg-210` + `duckdb-133`: the queue holds pieces of 16 MB, not files; each piece opens its file again. Not if a worker cannot begin in the middle of a file.

## Go straight to

- shape: no file is larger than the fair share of a worker, and all workers are equally fast (fewest times the mean): **E** (`datafusion-116` + `ffmpeg-210`). Gain over A 1.00-7.5x, B 1.00-1.14x, C 1.00-1.05x, D 0.98-1.00x, F 0.98-1.00x, G 1.04-1.11x.
- shape: one file is larger than the fair share of a worker (fewest times the mean): **G** (`datafusion-116` + `ffmpeg-210` + `duckdb-133`). Gain over A 2.8x, B 2.8x, C 2.8x, D 2.3x, E 2.7x, F 2.3x.
  - If a worker cannot begin in the middle of a file: **D** (`datafusion-116` + `kafka-008`). Gain over A 1.26x, B 1.26x, C 1.26x, E 1.20x, F 1.00x.
    - If the sizes are not known before: **E** (`datafusion-116` + `ffmpeg-210`). Gain over A 1.05x, B 1.05x, C 1.05x.
- shape: one worker is slower than the others (fewest times the mean): **E** (`datafusion-116` + `ffmpeg-210`). Gain over A 1.79x, B 1.79x, C 1.79x, D 1.79x, F 1.00x, G 1.05x.

## Notes

- See the path `senders-that-begin-at-the-same-target` if each of several senders deals out batches in turn.
- This is counted work with assumed costs for opening and reading, not measured time.
- With a queue the worker of a file is only known when it runs. If results must come in order, sort them again at the end.
