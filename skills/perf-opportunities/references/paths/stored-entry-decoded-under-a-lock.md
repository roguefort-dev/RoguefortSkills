# Stored entry decoded under a lock

Problem: Several threads find an entry of some hundred bytes behind one lock and decode it.

## Versions

- **A**: the entry is decoded while the lock is held
- **B** `nginx-071`: the bytes are copied under the lock and decoded after it is given back

## Go straight to

- threads: 1: **A**. Gain over B 0.92-1.02x.
- threads: 4 to 12: **B** (`nginx-071`). Gain over A 2.2-4.3x.
- Anything else: **B** (`nginx-071`), the best over all measured cases without special needs.

## Notes

- See the path `cached-entry-hit-path` if the entry can be used without decoding.
