# Shared resource made once

Problem: Every request of several threads needs a table that is dear to make and never changes.

Search words: lazy initialization, call_once, double-checked

## Versions

- **A**: each request takes a lock and makes the table if it is missing
- **B** `h2o-097`: a cell that is filled once: each request looks with one load whether the table is there, and only the first ones take the way with the lock
- **C** `haproxy-076`: the table is made at the start of the program, before any thread exists; requests only read a pointer. Not if the table is rarely needed or the start of the program may not take longer.

## Go straight to

- use: any request after the first; threads: any: **C** (`haproxy-076`). Gain over A 7.9-2162x, B 1.00-1.30x.
  - If the table is rarely needed or the start of the program may not take longer: **B** (`h2o-097`). Gain over A 7.7-1707x.

## Notes

- Between B and C there is hardly a difference in later requests. The reason for C is that no request waits for the table.
- In B other threads that come while the table is made wait for it.
- Measured with threads that did nothing but ask for the table. With more work between two requests the lock of A costs less.
