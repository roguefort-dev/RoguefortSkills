# Change one entry of a published table

Problem: Change entries of a table while readers keep using the versions published before.

Search words: copy-on-write, rcu, snapshot, versioning, persistent

## Versions

- **A** `aeron-051`: one array; each change copies all of it
- **B** `pebble-003`: a list of blocks of 64 entries; a change copies the list and the blocks it touches
- **C** `pebble-003`: a list of blocks of 512 entries
- **D** `duckdb-146`: a tree of nodes with 32 places; a change copies only the nodes on the way to the entry

## Go straight to

- size: a few hundred entries: **A** (`aeron-051`). Gain over B 0.69-7.4x, C 0.61-7.0x, D 1.42-12x. Slower than B in "256 entries, walk over all" (compiled for plain x86-64), C in "256 entries, walk over all" (compiled for plain x86-64).
- size: about 16,000 entries; use: single changes: **C** (`pebble-003`). Gain over A 35-38x, B 4.6-4.7x, D 1.09-1.19x.
- size: about 16,000 entries; use: reads, walks, or about 1,000 changes at once: **A** (`aeron-051`). Gain over B 0.83-5.8x, C 0.61-2.7x, D 1.23-14x. Slower than B in "16384 entries, walk over all" (compiled for plain x86-64), C in "16384 entries, walk over all" (compiled for plain x86-64).
- size: about a million entries; use: single changes: **D** (`duckdb-146`). Gain over A 1586-1654x, B 81-82x, C 11x.
- size: about a million entries; use: about 1,000 changes at once: **B** (`pebble-003`). Gain over A 4.5-5.8x, C 1.22-1.43x, D 1.42-1.66x.
- size: about a million entries; use: reads and walks: **A** (`aeron-051`). Gain over B 1.39-2.1x, C 1.14-1.89x, D 3.5-5.3x.
- Anything else: **C** (`pebble-003`), the best over all measured cases without special needs. Gain over A 0.14-149x. Slower than A in "256 entries, change 1000 at once" (compiled with AVX-512).

## Notes

- See the path `list-that-only-grows-read-by-all` if entries are only added at the end and never changed.
- See the path `elements-read-from-a-shared-list` if the question is how readers get at the list safely.
- See the path `readers-while-an-entry-is-rewritten` if a change writes the whole value.
- Free an old version only when its last reader is gone: a reference count for each version and block, or epochs.
- Two writers at the same time lose changes: let one thread write, or publish with a compare and swap and begin again if it fails.
- The timing is of one thread. Many readers that take and give back a version through one count also wait for each other.
