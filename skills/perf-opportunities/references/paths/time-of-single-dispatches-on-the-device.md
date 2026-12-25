# Time of single dispatches on the device

Problem: Find out with time stamps where a run of hundreds of small dispatches spends its time, and disturb the run as little as possible.

Search words: profiler, timestamp query, gpu timing, instrumentation

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a barrier and a time stamp behind each dispatch
- **B** `ggmlvk-065`: time stamps only at the barriers that the program needs anyway, one time for the whole group between two of them. Not if the time of each single dispatch is needed.

## Go straight to

- size: any: **B** (`ggmlvk-065`). Gain over A 7.6x.
  - If the time of each single dispatch is needed: **A**.

## Notes

- See the path `barriers-between-jobs-on-different-buffers` if the question is where barriers are needed.
- See the path `time-shares-of-short-sections` if the program runs on the processor.
- The time is what the stamps of a run add up to. The nearer it is to the time of a run without stamps inside, the more the figures are worth. B too was clearly above that.
- The run had 8 independent chains of dispatches of 4 KB, sorted so that one of each chain runs at the same time. A forces them to run one after the other.
- Not exactly the same result: within what is learned: A gives a time for each dispatch, B only one for each group.
