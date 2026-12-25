# Tests over machines

Problem: Give the tests of many files to several machines so that all are done soon.

Search words: bin packing, longest processing time, shard, dynamic, ci

## Versions

- **A**: whole files given to the machines in turn
- **B**: whole files, the machine chosen by a hash of the file
- **C** `caffeine-084`: single tests, the machine chosen by a hash of the test name
- **D**: single tests given to the machines in turn
- **E**: single tests, the longest first, each to the machine with the least work so far. Not if the times of an earlier run are not known.
- **F** `ffmpeg-210`: one queue for all: each free machine asks for the next test. Not if the machines cannot ask one place for work.

## Go straight to

- size: any; use: the slowest machine must be done soon (fewest times the mean): **E**. Gain over A 1.47-8.9x, B 1.45-8.9x, C 1.10-2.1x, D 1.08-2.0x, F 1.00-1.50x.
  - If the times of an earlier run are not known: **F** (`ffmpeg-210`). Gain over A 1.46-6.0x, B 1.44-6.0x, C 1.09-1.39x, D 1.08-1.34x.
    - If the machines cannot ask one place for work: **D**. Gain over A 1.35-4.4x, B 1.34-4.4x, C 1.01-1.06x.
- size: any; use: a new test must not move others to another machine (kept results, known failures) (lowest share): **A**.

## Notes

- Counted with assumed test times, nothing was run.
- The hash of the test name (C) is the one that spreads single tests and moves none; with files in turn (A) a new file moves the files behind it.
- Not exactly the same result: within which machine runs a test; each test runs once.
