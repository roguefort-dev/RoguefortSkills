# First use of large buffer

Problem: Give each job a large zeroed buffer.

Search words: calloc, mmap, memset, page fault

## Versions

- **A**: zeroed by the allocator, freed after the job
- **B**: one buffer is kept; the part that was touched is cleared after each job. Takes more memory.
- **C** `mgba-209`: pages straight from the system for each job, given back after it
- **D** `pcsx2-130`: the address range is kept, its pages are taken and given back for each job
- **E** `jemalloc-124`: the pages stay mapped but their contents are given up after the job, so that the system may take them; the used part is cleared before use
- **F** `tigerbeetle-063`: new pages, all brought in with one call before the work
- **G** `tigerbeetle-063`: another thread makes and touches the next buffer during the job. Needs several free threads. Takes more memory.

## Go straight to

- size: about 256 KB: **B**. Gain over A 1.02-7.3x, C 9.0-27x, D 9.9-26x, E 8.4-15x, F 10-45x, G 8.6-125x.
  - If memory is tight: **A**. Gain over C 3.8-12x, D 3.6-11x, E 2.1-9.8x, F 6.2-13x.
- size: 4 MB or more; use: the whole buffer is touched: **B**. Gain over A 1.47-7.7x, C 1.55-7.0x, D 1.75-8.7x, E 2.7-8.6x, F 1.84-8.4x, G 1.10-4.6x.
  - If memory is tight: **A**. Gain over C 0.91-1.05x, D 1.11-1.19x, E 1.09-1.84x, F 1.09-1.25x.
- size: 4 MB or more; use: about an eighth is touched: **B**. Gain over A 12-34x, C 5.9-18x, D 6.0-18x, E 4.7-11x, F 10-31x, G 6.4-32x.
  - If memory is tight: **E** (`jemalloc-124`). Gain over A 2.5-3.2x, C 1.19-1.66x, D 1.28-1.69x, F 2.2-2.9x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `large-table-emptied-between-tasks` if one table is kept already and has to be emptied before the next task.
- B needs to know which part was touched, or old values stay in the buffer. One buffer serves one job at a time.
- E must know before the job which part it will use: only that part is cleared.
- Measured on Windows.
