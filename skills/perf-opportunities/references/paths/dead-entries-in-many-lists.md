# Dead entries in many lists

Problem: Take a set of dead entries out of the lists that hold them; the others keep their order.

## Versions

- **A**: each dead entry is searched in the list of its owner and cut out, and the rest moves up
- **B** `envoy-011`: one pass over all lists; each entry is looked up in a hash set of the dead ones
- **C** `envoy-011`: one pass over all lists; the dead entries are marked as one bit for each entry number
- **D** `envoy-011`: the same bits, but the pass goes only over the lists that lose something
- **E** `envoy-011`: the same bits and all lists; every entry is written, and only the end of the kept ones moves, without a branch

## Go straight to

- rate: a few dead entries in all, or about 1% in lists of up to 60: **A**. Gain over B 23-918x, C 2.4-180x, D 1.05-1.87x, E 3.0-141x.
- rate: about 1% dead; size: lists of thousands of entries: **C** (`envoy-011`). Gain over A 16-17x, B 9.2-10x, D 1.30-1.38x, E 1.10-1.17x.
- rate: 20% dead or more: **E** (`envoy-011`). Gain over A 2.2-509x, B 6.9-15x, C 1.82-2.9x, D 1.60-3.5x.
- Anything else: **D** (`envoy-011`), the best over all measured cases without special needs.

## Notes

- See the path `dead-entries-in-lists-without-order` if the order of the lists does not matter and few entries are dead.
- The bits (C, D and E) need entries that are numbered from 0 without large gaps.
- B to E take a dead entry out of every list that they visit, A only out of the list of its owner: the results are equal only if an entry stands in one list, once.
