# Reader served by a helper

Problem: A helper thread reads the input of a program and hands it over; decide how much it reads for each request.

Search words: read-ahead, buffer size, pipe

## Versions

- **A**: 1 KB for each request
- **B** `tokio-096`: 64 KB for each request, whatever the program wants
- **C** `tokio-096`: as much as the program wants, at most 64 KB
- **D** `rocksdb-141`: the first piece has 4 KB, and each one after it is twice as large, up to 256 KB. Takes more memory.
- **E** `duckstation-119`: the helper goes on alone and fills up to eight pieces of 64 KB before they are asked for. Not if the helper must not read on its own between two requests. Takes more memory.

## Go straight to

- use: time; shape: a file that is always ready: **E** (`duckstation-119`). Gain over A 5.1-71x, B 1.76-2.5x, C 1.76-1215x, D 1.69-1.96x.
  - If the helper must not read on its own between two requests: **D** (`rocksdb-141`). Gain over A 2.9-42x, B 1.00-1.47x, C 1.00-619x.
    - If memory is tight: **B** (`tokio-096`). Gain over A 2.9-29x, C 1.00-517x.

## Notes

- Nothing was timed: a model counted this, with 8 us to wake the other thread and 1.5 us for a call of the system.
- C is the worst of all if the program wants a few hundred bytes at a time: each small wish wakes both threads.
- B, D and E read bytes that may never be used if the program stops early, and that nobody else can read from the source any more.
- For each source B needs up to 64 KB, D up to 256 KB and E up to 512 KB.
