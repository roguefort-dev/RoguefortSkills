# Dead entries in many lists

Problem: Take a set of dead entries out of the lists that hold them; the others keep their order.

Search words: compact, erase, bulk remove

## Versions

- **A**: each dead entry is searched in the list of its owner and cut out, and the rest moves up
- **B** `envoy-011`: one pass over all lists; each entry is looked up in a hash set of the dead ones
- **C** `envoy-011`: one pass over all lists; the dead entries are marked as one bit for each entry number
- **D** `envoy-011`: the same bits, but the pass goes only over the lists that lose something
- **E** `envoy-011`: the same bits and all lists; every entry is written, and only the end of the kept ones moves, without a branch

## Go straight to

- rate: a few dead entries in all, or about 1% in lists of up to 60: **A**. Gain over B 5.5-255x, C 2.1-146x, D 0.94-2.9x, E 2.7-157x.
- rate: about 1% dead; size: lists of thousands of entries: **C** (`envoy-011`). Gain over A 8.9-9.0x, B 1.65-1.76x, D 1.25-1.26x, E 1.13x.
- rate: 20% dead or more: **E** (`envoy-011`). Gain over A 2.2-294x, B 4.4-9.1x, C 1.76-3.0x, D 1.55-3.5x.
- Anything else: **D** (`envoy-011`), the best over all measured cases without special needs. Gain over A 0.35-83x. Slower than A in "lists of 5000, 3 dead" (compiled with AVX-512).

## Notes

- See the path `dead-entries-in-lists-without-order` if the order of the lists does not matter and few entries are dead.
- The bits (C, D and E) need entries that are numbered from 0 without large gaps.
- B to E take a dead entry out of every list that they visit, A only out of the list of its owner: the results are equal only if an entry stands in one list, once.
