# Drained pages given back

Problem: Read a table of many megabytes once from front to back, and give its memory back to the system.

Search words: madvise, page table, mmap

## Versions

- **A**: one call at the end frees all of it
- **B** `valkey-084`: after every 16 KB that were read, these pages are given back
- **C** `valkey-084`: the same after every 256 KB
- **D** `valkey-084`: the same after every 4 MB
- **E** `redis-141`: another thread makes the one call at the end. Needs several free threads.
- **F** `mold-102`: four threads give back a quarter each at the end, and the owner waits for them. Needs several free threads.

## Go straight to

- use: the longest pause counts: **E** (`redis-141`). Gain over A 24-311x, B 3.6-42x, C 3.8-42x, D 6.1-47x, F 50-655x.
  - On one thread: **B** (`valkey-084`). Gain over A 6.5-8.3x, C 1.00-1.18x, D 1.10-2.0x.
- use: the time of the whole pass counts: **E** (`redis-141`). Gain over A 1.30-1.44x, B 2.4-2.8x, C 1.67-1.94x, D 1.60-1.85x, F 1.67-1.91x.
  - On one thread: **A**. Gain over B 1.81-1.96x, C 1.26-1.35x, D 1.21-1.28x.
- use: the most memory counts, while a new table is filled (fewest MB): **B** (`valkey-084`). Gain over A 1.50x, C 1.00x, D 1.00-1.02x, E 1.50x.
- Anything else: **C** (`valkey-084`), the best over all measured cases without special needs. Gain over A 0.74-8.2x. Slower than A in "512 MB, all time" (compiled with AVX-512).

## Notes

- With B, C and D nobody may read an earlier part again: its pages are gone.
- Measured on Windows, where pages are given back with VirtualFree; other systems have madvise.
- The time of E is that of the reader; the other thread still gives the memory back after it.
