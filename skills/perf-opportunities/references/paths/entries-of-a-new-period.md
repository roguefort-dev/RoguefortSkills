# Entries of a new period

Problem: Entries of an index are made anew for each day; do not make all of them in the same moment at midnight.

Search words: jitter, rollover, spread, daily, lock convoy

## Versions

- **A**: an entry is made at the first sample of the new day
- **B**: in the last hour each sample also makes the entry for the next day
- **C**: in the last hour each sample makes the entry with a chance that grows with the time
- **D** `victoriametrics-088`: in the last hour the entry is made once the elapsed share of the hour exceeds a share taken from the hash of the key
- **E** `redis-035`: a job walks through the list of keys in the last hour and makes a few at a time
- **F** `jemalloc-137`: each key gets a random moment in the last hour, which is stored with it

## Go straight to

- use: entries made in the busiest second; hits: few keys end or begin in the last hour (fewest entries): **E** (`redis-035`). Gain over A 58-241x, B 58-241x, C 5.7-11x, D 1.63-1.82x, F 1.67-1.79x.
- use: entries made in the busiest second; hits: many keys end and as many new ones begin in the last hour (fewest entries): **D** (`victoriametrics-088`). Gain over A 31-126x, B 31-127x, C 3.1-5.9x, E 1.41-4.6x, F 0.98-1.09x.

## Notes

- Counted, not timed.
- Keys that end with the day get an entry that nobody uses.
- The walk misses keys that come up after it has passed.
- Not exactly the same result: within which entries are made before the day changes.
