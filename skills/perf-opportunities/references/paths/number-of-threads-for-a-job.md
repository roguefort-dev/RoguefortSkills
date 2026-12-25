# Number of threads for a job

Problem: Decide in each call of a routine whether one thread or all processors do the job.

Search words: startup, cpu count

## Versions

- **A**: the number of processors is asked first, then the size of the job is tested
- **B**: the size is tested first; the system is asked only for a large job
- **C** `duckstation-260`: asked at the first call and kept in a once cell. Not if the number of processors for this program can change while it runs.

## Go straight to

- size: jobs too small for a second thread: **B**. Gain over A 408-410x, C 1.14-1.15x.
- size: jobs large enough for all processors: **C** (`duckstation-260`). Gain over A 357-410x, B 357-408x.
  - If the number of processors for this program can change while it runs: **A**. Gain over B 1.00x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-410x.

## Notes

- See the path `kernel-for-this-processor` if the question is which instructions the processor has.
- See the path `pool-for-a-short-command` if a command has several jobs of its own.
