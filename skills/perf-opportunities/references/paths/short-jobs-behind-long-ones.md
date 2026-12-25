# Short jobs behind long ones

Problem: A few workers serve jobs of very different length, and short jobs should not wait behind long ones.

Search words: shortest job first, size-aware, scheduling, tail latency

## Versions

- **A**: one queue for all jobs, in the order of arrival
- **B** `rocksdb-178`: half of the workers for each kind of job, with a queue for each kind. Not if the share of the work that each kind has is not known or can change.
- **C** `rocksdb-178`: one worker for short jobs, all others for long ones. Not if the share of the work that each kind has is not known or can change.
- **D** `rocksdb-178`: limits that overlap: short jobs may use all workers, long ones all but one
- **E**: a free worker takes the shortest waiting job. Not if the length of a job is not known before it runs.
- **F** `haproxy-021`: a free worker takes the kind of job that has had less of the time so far
- **G** `haproxy-021`: the same, but long jobs never take the last worker
- **H** `haproxy-021`: the same, but only one long job runs at a time. Not if long jobs must end some time too.

## Go straight to

- use: short jobs must end soon; rate: about half of the work is in long jobs (fewest units): **H** (`haproxy-021`). Gain over A 2.0-241x, B 1.26-3.5x, C 58255-185263x, D 1.38-47x, E 1.59-100x, F 1.60-286x, G 1.39-234x.
  - If long jobs must end some time too: **B** (`rocksdb-178`). Gain over A 1.62-69x, C 35003-86628x, D 1.10-13x, E 1.27-28x, F 1.27-81x, G 1.10-67x.
    - If the share of the work that each kind has is not known or can change: **D** (`rocksdb-178`). Gain over A 1.47-5.2x, E 1.15-2.1x, F 1.16-6.1x, G 1.00-5.0x.
- use: long jobs must end soon (fewest units): **A**. Gain over B 1.00-213x, C 0.90-1.49x, D 1.01-1.49x, E 1.00-1.13x, F 1.00-1.02x, G 1.00-1.49x, H 1.08-2042x. Slower than C in "85% load, half from long jobs, long jobs, average".
- use: short jobs must end soon; rate: nearly all or hardly any of the work is in long jobs (fewest units): **H** (`haproxy-021`). Gain over A 1.44-287x, B 1.01-75496x, C 1.21-377971x, D 1.15-4.1x, E 1.33-126x, F 1.45-126x, G 1.15-5.5x.
  - If long jobs must end some time too: **D** (`rocksdb-178`). Gain over A 1.08-148x, B 0.55-56762x, C 1.05-284178x, E 1.00-65x, F 1.09-65x, G 1.00-1.35x. Slower than B in "70% load, 90% from long jobs, short jobs, 99th percentile".

## Notes

- Nothing was timed: the times come from a model with 4 workers that counts, in units of a short job. A running job is never stopped.
- With B and C the queue of a kind grows without end as soon as its share of the work is more than its workers can do. With H this happens to the long jobs.
- If only a small share of the work is in long jobs, all versions without fixed limits are about alike.
- In E a long job can wait very long while short ones keep coming.
