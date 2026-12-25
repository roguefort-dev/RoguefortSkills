# Next entry that is still open

Problem: Give the first entry of a long list that is not done yet, again and again, while the entries are marked as done mostly in their order.

Search words: cursor, find next, bit scan, watermark

## Versions

- **A**: each search starts at the first entry and reads the flag in each record
- **B** `haproxy-003` + `nginx-020`: the place behind the finished part is kept, and the search starts there; it is set back when an entry before it is opened again
- **C** `jemalloc-002`: one bit for each entry; each search starts at the first word
- **D** `jemalloc-002` + `haproxy-003`: one bit for each entry, and the first word that is not finished is kept
- **E** `nats-026`: the place behind the finished part is kept, and each finished run behind it knows where it ends, so the search jumps over it

## Go straight to

- order: the entries are finished strictly one after the other: **B** (`haproxy-003` + `nginx-020`). Gain over A 76-2170x, C 2.7-33x, D 0.95-1.10x, E 1.05-1.44x.
- order: some entries behind the first open one are finished early, or an entry is opened again: **D** (`jemalloc-002` + `haproxy-003`). Gain over A 52-1645x, B 1.11-1.44x, C 2.2-25x, E 1.05-1.67x.
- Anything else: **D** (`jemalloc-002` + `haproxy-003`), the best over all measured cases without special needs. Gain over A 52-2276x.

## Notes

- In B, D and E every place that opens an entry again must also set the kept place back, and in E cut the finished run around it. A forgotten one gives a wrong answer.
- Opening all entries at the start is not part of the times.
