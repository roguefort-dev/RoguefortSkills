# Disk cache trimmed from time to time

Problem: Remove old entries from a cache of build results on disk.

Search words: eviction, clock, mtime

## Versions

- **A**: once a day, all entries are looked at; those not used for 5 days go
- **B**: the same when the cache has grown by half since the last time
- **C** `golang-062`: when it has grown by half: entries that were never used again go after 90 minutes, the others after 5 days without use. Not if making an old result again is dear.

## Go straight to

- use: average room on the disk counts (fewest MB): **C** (`golang-062`). Gain over A 1.24-4.7x, B 1.40-5.3x.
  - If making an old result again is dear: **A**. Gain over B 1.13x.
- use: largest room on the disk counts (fewest MB): **C** (`golang-062`). Gain over A 1.13-4.1x, B 1.42-5.2x.
  - If making an old result again is dear: **A**. Gain over B 1.25-1.26x.
- use: the work of the cleaning counts (fewest entries): **B**. Gain over A 1.96-2.0x, C 1.03-1.04x.

## Notes

- See the path `results-stored-in-a-full-cache` if room must be made at the moment when a new result is stored.
- The numbers come from a model of 60 days of builds, not from a real cache.
- With C some results had to be made again in the model; with A and B none.
- If a limit in MB can be set: at the same average room, dropping the oldest use first had fewer results made again than C, unless much was used only once.
- Not exactly the same result: within which old entries are gone: a missing one is made again.
