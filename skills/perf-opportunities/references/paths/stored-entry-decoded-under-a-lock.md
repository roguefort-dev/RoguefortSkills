# Stored entry decoded under a lock

Problem: Several threads find an entry of some hundred bytes behind one lock and decode it.

Search words: mutex, critical section, reference count

## Versions

- **A**: the entry is decoded while the lock is held
- **B** `nginx-071`: the bytes are copied under the lock and decoded after it is given back

## Go straight to

- threads: 1: **A**. Gain over B 1.02x.
- threads: 4 to 12: **B** (`nginx-071`). Gain over A 1.90-4.7x.
- Anything else: **B** (`nginx-071`), the best over all measured cases without special needs. Gain over A 0.98-4.7x.

## Notes

- See the path `cached-entry-hit-path` if the entry can be used without decoding.
- See the path `short-critical-section-lock` if the work under the lock is a few nanoseconds and cannot get shorter.
