# Rule changed in a table of prefixes

Problem: A flat table holds the answer for every key, written out from prefixes that nest (the longest one counts); set, change or remove one of these prefixes.

Search words: routing table, longest prefix, lpm, route update

## Versions

- **A**: each entry also stores how long the prefix is that wrote it; a change tests every entry of its range
- **B**: the same entries, and a tree of the prefixes finds the surrounding one when a prefix is removed
- **C** `dpdk-005`: a tree beside the table lists the longer prefixes inside the range in order; only the gaps between them are filled, without a look at the entries
- **D**: a tree beside the table; the whole range is filled, then the prefixes inside it are written again

## Go straight to

- shape: the changed prefix covers one to a few hundred entries, mostly 16 or fewer: **A**. Gain over B 2.3-3.3x, C 1.96-3.7x, D 2.0-3.7x.
- shape: the changed prefix covers hundreds to thousands of entries, with many longer prefixes in the table:
  - Compiled for plain x86-64: **C** (`dpdk-005`). Gain over A 2.7x, B 3.1x, D 1.57x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.88x, C 2.4x, D 3.3x.
- shape: the changed prefix covers tens of thousands of entries, with thousands of longer prefixes in the table:
  - Compiled for plain x86-64: **C** (`dpdk-005`). Gain over A 6.0x, B 6.0x, D 2.2x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.04x, C 1.18x, D 2.4x.
- shape: the changed prefix covers tens of thousands of entries, with about a hundred longer prefixes in the table: **C** (`dpdk-005`). Gain over A 1.63-9.1x, B 1.69-9.2x, D 2.0-2.2x.
- Anything else: **C** (`dpdk-005`), the best over all measured cases without special needs. Gain over A 0.27-9.1x. Slower than A in "routes" (compiled with AVX-512).

## Notes

- See the path `value-of-the-longest-matching-prefix` if the question is how the table itself should look.
- C and D need no length in the entries. That gives 8 bits of each entry back, which can count more than the time of a change.
- D shows for a moment a wrong answer in the places of the inner prefixes: not for a table that is read while it changes. A to C write each entry at most once, but a reader can still see the range half changed.
- A and B test entry by entry and write only those that fit. In the plain build they lost where a range is large, with AVX-512 they mostly won: measure your own build.
- C also skips the table if the surrounding prefix has the same value. Remove the prefix from the tree as well, or the tree grows.
