# Files below a remote folder

Problem: List the files below a folder of a remote store that answers in pages.

Search words: object store, s3, pagination, concurrency

## Versions

- **A**: folder by folder, one request after the other
- **B** `arrow-161`: one listing of all names with the prefix of the folder, page after page
- **C** `ripgrep-047`: folder by folder, 8 requests at the same time. Needs several free threads.
- **D** `ripgrep-047`: folder by folder, 64 requests at the same time. Needs several free threads.

## Go straight to

- use: all files wanted, time counts; shape: many folders with only a few files each (fewest ms): **B** (`arrow-161`). Gain over A 459x, C 58x, D 7.4x.
- use: all files wanted, time counts; shape: folders with 100 files or more (fewest ms): **D** (`ripgrep-047`). Gain over A 4.8-59x, B 4.8-5.9x, C 3.3-7.5x.
  - On one thread: **B** (`arrow-161`). Gain over A 1.00-10x.
- use: all files wanted, the number of requests counts (fewest requests): **B** (`arrow-161`). Gain over A 1.00-459x.
- use: only the entries of the top level wanted (fewest ms): **A**. Gain over B 201x, C 1.00x, D 1.00x.

## Notes

- The times come from a model with a fixed waiting time for each request. The threads only wait, they do not need processors of their own.
- For the top level alone ask with a delimiter, so that the store does not list what lies below.
