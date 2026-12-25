# Settings read by all threads

Problem: Let 8 threads look up settings that do not change any more after the start of the program.

Search words: read-only, frozen, lock-free, configuration

## Versions

- **A**: the table of settings is behind a lock. Needs several free threads.
- **B**: the table is behind a lock that readers can share. Needs several free threads.
- **C** `envoy-113`: the table is read without any lock. Not if a setting can still change while the threads run. Needs several free threads.

## Go straight to

- rate: the threads do nothing else between two reads: **C** (`envoy-113`). Gain over A 222-257x, B 130-170x.
  - If a setting can still change while the threads run: **B**. Gain over A 1.51-1.71x.
- rate: about a microsecond of other work between two reads: **A**. Gain over B 1.00-1.01x, C 0.96-0.97x.

## Notes

- See the path `table-that-many-threads-read` if keys are added now and then.
- The table must be complete before the threads start, or be handed over with a release store.
- If settings change now and then, build a new table and exchange the pointer to it; this form was not timed here.
