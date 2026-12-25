# Largest counts while they grow

Problem: Keep the k keys with the largest counts while the counts grow by one at a time.

Search words: top-k, heavy hitters, leaderboard, priority queue

## Versions

- **A**: a sorted list; at each update the key is searched in it, then moved to its place
- **B** `speexdsp-020`: a sorted list; the new count is compared with the smallest one first, and only then the key is searched
- **C** `duckdb-006`: a heap with the smallest count on top; the key is searched only if the new count beats the top
- **D**: a list in no order, the smallest count and its place are remembered
- **E** `varnish-005`: a heap, and beside its count each key keeps its place in the heap, so nothing is searched
- **F** `redis-012`: no list; when somebody asks, the k largest are selected from a copy of all counts. Not if the list must be right after every update, not only when somebody asks for it.

## Go straight to

- size: about a million keys: **E** (`varnish-005`). Gain over A 2.3-92x, B 1.00-3.6x, C 1.00-6.9x, D 1.08-4.3x, F 6.8-41x.
- size: about 2,000 keys: **F** (`redis-012`). Gain over A 15-50x, B 13-38x, C 13-77x, D 13-43x, E 4.2-11x.
  - If the list must be right after every update, not only when somebody asks for it: **E** (`varnish-005`). Gain over A 1.78-12x, B 1.50-8.9x, C 1.48-18x, D 1.50-10x.
- Anything else: **E** (`varnish-005`), the best over all measured cases without special needs. Gain over A 1.78-92x.

## Notes

- See the path `best-n-of-many-values` if the values do not change while the best ones are looked for.
- See the path `page-out-of-a-sorted-list` if a page is taken once out of a list that is not kept in order.
- See the path `width-that-fits-most-values` if the question is how many bits a block of numbers needs.
- See the path `least-used-entry-of-a-table` if the entry with the smallest count is wanted.
- Right only if counts never fall: then a key of the list always beats the smallest one after its update.
- The list was read after every 20,000 updates. F costs a pass over all counts at each question, so it gets better the seldomer somebody asks.
- Only the counts were read out. F picked them from a copy without the keys; with the keys it copies twice as much. F also needs at least k keys, the others fill the list up with zeros.
- Not exactly the same result: within the choice among keys with equal counts; the k counts are the same.
