# Variants built when first asked for

Problem: Several threads ask for variants of a function that take long to build, and only some of all variants are ever used.

Search words: shader compile, lazy, single flight, call once

## Versions

- **A**: one thread builds all variants at the start. Not if start-up time counts, or most variants are never used.
- **B**: all threads build all variants at the start. Not if start-up time counts, or most variants are never used.
- **C** `duckstation-170`: built at the first use, under the lock that every look-up takes
- **D** `duckstation-170`: the same, but a finished variant is found without the lock
- **E** `rocksdb-158`: built without the lock; if two threads built the same one, one result is thrown away. Not if no variant may be built twice.
- **F** `rocksdb-158`: the same, but a finished variant is found without the lock. Not if no variant may be built twice.
- **G** `varnish-144`: the slot is marked as busy under the lock, the build runs without it, others wait for that slot
- **H** `varnish-144`: the same, but a finished variant is found without the lock
- **I**: a lock in each slot
- **J** `rocksdb-106`: one of 16 locks, chosen by the key
- **K** `ppsspp-179`: two helper threads build; the asking thread does other work and waits only when it needs the result

## Go straight to

- use: all threads want the same variants in the same order: **J** (`rocksdb-106`). Gain over A 1.72-3.6x, B 0.54-1.96x, C 1.00-1.26x, D 0.99-1.26x, E 0.94-1.06x, F 0.92-1.06x, G 0.98-1.19x, H 0.99-1.07x, I 0.99-1.18x, K 0.93-1.26x. Slower than B in "50 us for a build, 128 of 256 variants used, 6 threads, all threads the same order" (compiled for plain x86-64).
- use: all threads want the same variants, each in its own order: **I**. Gain over A 2.9-8.8x, B 1.28-3.1x, C 1.54-3.7x, D 1.55-3.2x, E 0.97-1.24x, F 0.93-1.25x, G 0.92-1.25x, H 0.99-1.10x, J 0.96-1.26x, K 0.94-1.82x.
- use: each thread wants variants of its own: **H** (`varnish-144`). Gain over A 3.4-13x, B 1.62-3.8x, C 1.75-5.4x, D 1.77-5.4x, E 0.95-1.24x, F 0.99-1.21x, G 1.00-1.15x, I 0.99-1.12x, J 1.00-1.52x, K 1.03-2.9x.
- use: finished variants are looked up while another one is built: **D** (`duckstation-170`). Gain over C 3.1-94x, E 1.00-55x, F 0.99-1.01x, G 1.01-60x, H 0.99-1.13x, I 0.99-1.01x, J 1.00-1.02x.
- Anything else: **I**, the best over all measured cases without special needs. Gain over A 1.70-13x.

## Notes

- See the path `first-loads-into-a-new-map` if values are loaded into a map that grows.
- E and F can build a variant twice. If a build costs money, memory or a licence, take another one.
- The state of a slot must go back to empty when a build fails, and the waiting threads must be woken.
