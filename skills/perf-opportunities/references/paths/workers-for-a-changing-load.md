# Workers for a changing load

Problem: Choose how many of 32 cores work on a job whose load changes.

Search words: autoscaling, hill climbing, concurrency, utilization

## Versions

- **A**: always all 32
- **B**: always 4
- **C** `libvips-073`: the time that work waits for a worker is measured; the middle of three samples doubles the number above one limit and halves it below a second, much lower one
- **D** `lz4-058`: one more worker whenever all are busy; none is ever ended
- **E** `duckdb-140`: the number is computed from the load. Not if the load of the next step cannot be known.
- **F** `netty-061`: more at once when it is needed, fewer only after ten steps that needed fewer
- **G** `duckdb-153`: one more or one fewer; the measured time of the next 50 steps decides whether to go on in that direction

## Go straight to

- use: the time lost counts; rate: a steady small load (fewest of 100): **G** (`duckdb-153`). Gain over A 1.27x, B 1.91x, C 1.98x, D 4.1x, E 4.1x, F 1.96x.
- use: the time lost counts; rate: a steady large load, or one that changes every 200 steps (fewest of 100): **A**. Gain over B 6.1-7.9x, C 1.01-1.49x, D 1.01-1.07x, E 1.07-1.47x, F 1.01-1.36x, G 1.62-1.70x.
- use: the time lost counts; rate: a small load with short peaks (fewest of 100): **D** (`lz4-058`). Gain over A 1.15x, B 2.3x, C 2.1x, E 4.1x, F 1.95x, G 4.3x.
- use: memory counts; rate: a small load, steady or with short peaks (fewest MB): **E** (`duckdb-140`). Gain over A 11-16x, B 1.39-2.0x, C 1.55-1.99x, D 1.00-8.2x, F 1.93-2.0x, G 0.96-6.2x.
  - If the load of the next step cannot be known: **B**. Gain over A 8.0x, C 0.99-1.12x, D 0.50-5.9x, F 1.02-1.39x, G 0.69-3.1x. Slower than D in "steady small load: memory", G in "small load with short peaks: memory".

## Notes

- See the path `threads-for-a-small-job` if the size of the job is known before it starts.
- See the path `threads-for-short-runs` if the question is when to start the first threads.
- Nothing was timed. Assumed: w workers with a load of L workers lose 4 L / w^1.2 of 100 by waiting and 0.03 w by coordination in each step, a change of the number costs 3, and each worker holds 20 MB. The measured time was off by up to 30%, and one sample in 25 was five times too high. A small load was 2 workers, a large one 28, a peak 24 for 6 of 150 steps.
- C was also counted with a single limit for both directions: the number then changed in about every second step. Without the middle of three samples it also changed far more often, except under a steady large load.
- With other costs of coordination another version can win. Put your own numbers in.
