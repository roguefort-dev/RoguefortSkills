# Results that finish out of order

Problem: Results of parallel work arrive in any order, each with its number, and must leave in the order of the numbers.

Search words: reorder buffer, ring buffer, sequence number, tcp

## Versions

- **A**: early results wait in a list that is sorted again at each arrival
- **B**: each early result is inserted into a sorted list
- **C**: all results go through a heap
- **D**: a heap for the early ones only; the result that is due goes past it
- **E**: early results wait in a hash map with the number as key
- **F** `onetbb-064`: a ring with a flag in each place; a result waits at its number modulo the length of the ring. Not if nobody knows how far ahead of its turn a result can come.
- **G** `onetbb-064`: the same ring, which doubles its length when a number does not fit
- **H** `dav1d-076`: all results go to a ring, and one bit for each number says that it has arrived; the finished ones are found with a scan for the first zero bit. Not if nobody knows how far ahead of its turn a result can come.

## Go straight to

- size: any: **F** (`onetbb-064`). Gain over A 2.2-95x, B 1.54-208x, C 2.7-29x, D 1.15-28x, E 2.9-8.8x, G 0.97-1.25x, H 0.97-4.7x.
  - If nobody knows how far ahead of its turn a result can come: **G** (`onetbb-064`). Gain over A 1.92-81x, B 1.36-171x, C 2.4-25x, D 1.17-24x, E 2.6-7.7x.

## Notes

- One thread was measured, without locks: only the bookkeeping. Several threads need a lock or atomic operations around it.
- The ring must be at least as long as the largest distance between a result and the one that is due. Test it: a number that lies further ahead overwrites another result.
- The ring of G grows as far as the numbers jump ahead, so limit it if the numbers come from outside.
- Each number must come exactly once. If a result can fail, send an empty one, or everything behind it waits for ever.
