# Last use time of shared entries

Problem: Note at each use of a shared entry when it was used last.

Search words: lru, clock, timestamp, coarse clock, contention

## Versions

- **A**: the clock is asked and the time stored at each use
- **B** `aeron-084`: the time is asked with a cheaper, coarser clock
- **C** `redis-106`: the time is read from a variable that one thread renews. Not if no thread can keep a shared clock up to date.
- **D** `aeron-038` + `redis-106`: the shared variable, and a store only if the entry holds another time. Not if no thread can keep a shared clock up to date.
- **E** `aeron-038` + `redis-106`: the shared variable, and a store only if the time of the entry is old enough. Not if no thread can keep a shared clock up to date.
- **F** `aeron-038`: the clock is asked at each use, but the store happens only if the time of the entry is old enough
- **G** `haproxy-133` + `aeron-038` + `redis-106`: as E, but each thread keeps a copy of the time and reads the shared variable only at every 64th use. Not if no thread can keep a shared clock up to date.

## Go straight to

- threads: 1: **C** (`redis-106`). Gain over A 13-16x, B 1.45-1.59x, D 1.04-1.47x, E 1.04-1.48x, F 14-15x, G 1.25-1.70x.
  - If no thread can keep a shared clock up to date: **B** (`aeron-084`). Gain over A 8.4-10x, F 8.5-10x.
- threads: 4 or more; size: a few entries that all threads use: **D** (`aeron-038` + `redis-106`). Gain over A 14-32x, B 6.0-27x, C 7.0-30x, E 0.97-1.05x, F 9.6-12x, G 1.02-1.15x.
  - If no thread can keep a shared clock up to date: **F** (`aeron-038`). Gain over A 1.34-2.7x, B 0.56-2.3x. Slower than B in "16 entries, 4 threads" (compiled with AVX-512).
- threads: 4 cores that share a cache; size: many entries: **C** (`redis-106`). Gain over A 10-11x, B 1.48-1.62x, D 1.16-1.38x, E 1.20-1.38x, F 9.9-11x, G 1.31-1.52x.
  - If no thread can keep a shared clock up to date: **B** (`aeron-084`). Gain over A 6.9-7.1x, F 6.7-6.9x.
- threads: 8 on two groups of cores, each with a cache of its own; size: many entries: **D** (`aeron-038` + `redis-106`). Gain over A 7.3-7.9x, B 2.1-2.2x, C 1.71-1.82x, E 0.98-1.03x, F 5.7-5.9x, G 1.08-1.15x.
  - If no thread can keep a shared clock up to date: **B** (`aeron-084`). Gain over A 3.5x, F 2.6-2.7x.
- Anything else: **B** (`aeron-084`), the best over all measured cases without special needs. Gain over A 1.18-10x.

## Notes

- In G a thread that was idle still has its old time, so dozens of its next uses can be noted with that old time.
- Not exactly the same result: within how old the noted time may be.
