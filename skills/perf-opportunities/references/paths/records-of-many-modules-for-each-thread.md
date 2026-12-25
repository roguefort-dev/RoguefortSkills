# Records of many modules for each thread

Problem: Each of 10 to 40 modules keeps a small record for each thread, room for 128 threads; a thread uses the records of all modules in every round.

Search words: per-cpu, thread-local, false sharing, padding, statistics

## Versions

- **A**: an array for each module, records padded to cache lines with a free line behind each; the arrays follow each other directly, so the records of a thread lie 16 KB apart. Takes more memory.
- **B**: the same, but each array begins 320 bytes further, so that the records of a thread do not fall into the same set of the cache. Takes more memory.
- **C**: an array for each module, records not padded. Not if several threads write their records at the same time.
- **D**: one area for each thread with the records of all modules, each in a cache line of its own. Not if the size of all records together is not known when the memory for a thread is laid out. Takes more memory.
- **E** `dpdk-093`: one area for each thread with the records of all modules close together, each module knows its distance from the start. Not if the size of all records together is not known when the memory for a thread is laid out.

## Go straight to

- threads: 1: **E** (`dpdk-093`). Gain over A 1.10-6.7x, B 0.97-1.24x, C 0.95-1.25x, D 0.95-1.14x.
  - If the size of all records together is not known when the memory for a thread is laid out: **C**. Gain over A 0.98-6.7x, B 0.90-1.11x.
    - If several threads write their records at the same time: **B**. Gain over A 1.06-6.8x.
- threads: 6: **E** (`dpdk-093`). Gain over A 1.16-6.7x, B 0.98-1.10x, C 1.17-8.8x, D 0.96-1.07x.
  - If the size of all records together is not known when the memory for a thread is laid out: **B**. Gain over A 1.13-6.7x, C 1.16-8.9x.
    - If memory is tight: **C**.
- use: memory counts (fewest bytes): **C**. Gain over A 5.4-6.6x, B 5.6-6.8x, D 2.8-3.6x, E 1.02-1.33x.
  - If several threads write their records at the same time: **E** (`dpdk-093`). Gain over A 5.0-5.3x, B 5.1-5.4x, D 2.7x.
    - If the size of all records together is not known when the memory for a thread is laid out: **A**. Gain over B 1.02x.

## Notes

- See the path `data-of-each-thread-in-a-pool` if the question is how a task finds the data of its thread.
- Bytes for 40 modules and 128 threads: A and B about 660,000, C 120,000, D 336,000, E 123,000. One thread touches 14 cache lines in E and 40 in the others.
- C is slow with several threads because neighbours in an array write to the same cache line.
- The area of a thread must end with a free cache line, or two threads share one at the border.
- If modules can be added later, keep some room in each area.
- The free line behind each record in A and B doubles the memory of small records. D has only one free line at the end of each area.
