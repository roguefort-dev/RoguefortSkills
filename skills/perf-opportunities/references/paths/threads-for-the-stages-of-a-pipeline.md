# Threads for the stages of a pipeline

Problem: Work goes through several stages; choose how many threads each stage gets.

Search words: bottleneck, throughput, balance, backpressure

## Versions

- **A**: every stage has the same fixed number of threads, 25. Takes more memory.
- **B**: the cores are shared out equally among the stages
- **C** `svtav1-123`: threads go one by one to the stage that holds the rest up, as many as there are cores
- **D** `ffmpeg-223`: a thread for each core in each stage, but at most two more than the stage has pieces, and only one for a stage that is off
- **E** `svtav1-123` + `ffmpeg-223`: twice as many threads as cores, given one by one to the stage that holds the rest up, but at most two more than it has pieces
- **F** `ffmpeg-223`: a thread for each core in each stage, but no more than it has pieces

## Go straight to

- shape: the stages cost different amounts; use: the time counts (fewest x): **F** (`ffmpeg-223`). Gain over A 1.13-1.29x, B 2.4-2.5x, C 1.10-2.5x, D 1.00-1.02x, E 1.00-1.02x.
- shape: all stages cost the same; use: the time counts (fewest x): **F** (`ffmpeg-223`). Gain over A 1.42-1.50x, B 0.99-1.02x, C 0.99-1.02x, D 1.00-1.06x, E 0.95-1.04x.
- shape: one stage is off; threads: up to 8 cores; use: the time counts (fewest x): **D** (`ffmpeg-223`). Gain over A 1.17-1.23x, B 2.9-3.0x, C 1.50-3.0x, E 1.00-1.14x, F 1.00-1.03x.
- shape: one stage is off; threads: 16 cores; use: the time counts (fewest x): **A**. Gain over B 2.6x, C 1.05x, D 1.35x, E 1.35x, F 1.77x.
  - If memory is tight: **C** (`svtav1-123`). Gain over B 2.5x, D 1.29x, E 1.29x, F 1.69x.

## Notes

- See the path `pieces-for-a-pool-of-workers` if there is one stage and the number of pieces is the question.
- Nothing was timed: the times come from a model. Assumed: the work of each stage is known, and each running thread beyond the number of cores costs 1 percent. Each thread also takes memory for its stack and its scratch data.
- A limit at the number of pieces keeps a stage from working on two items at once; with few pieces and many cores that holds the pipeline up.
