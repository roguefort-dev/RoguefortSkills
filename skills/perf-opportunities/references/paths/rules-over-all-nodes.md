# Rules over all nodes

Problem: Run dozens or hundreds of checks over all nodes of a file; each check wants a few kinds of nodes only.

Search words: linter, visitor, bitmask, single pass

## Versions

- **A**: each check goes through all nodes and looks for the kind in its list of kinds
- **B**: the same, but the wanted kinds of a check are bits of one number
- **C** `ppsspp-253`: the same, but a check is left out if the file has none of its kinds. Not if the parser does not tell which kinds the file contains.
- **D**: each node goes through all checks and tests the bit of its kind
- **E** `mesen2-118`: for each file a list of checks is made for each kind; a node goes only through the list of its kind
- **F** `mesen2-118` + `ppsspp-253`: the same, and checks without a kind in this file are left out of the lists. Not if the parser does not tell which kinds the file contains.
- **G** `mesen2-118` + `sqlite-083`: the same lists, and a bit for each kind that any check wants is tested before the call
- **H** `mesen2-118` + `mesen2-123`: the same lists, and a flag in an array says for each kind whether any check wants it
- **I** `nats-002`: one array with the checks of all kinds behind each other and a start for each kind, made once and kept for all files. Not if the set of active checks changes from file to file.

## Go straight to

- size: files of about a hundred nodes: **I** (`nats-002`). Gain over A 4.7-30x, B 3.9-19x, C 3.4-9.1x, D 2.1-13x, E 1.13-2.2x, F 1.11-2.3x, G 1.09-2.1x, H 1.01-1.97x.
  - If the set of active checks changes from file to file: **E** (`mesen2-118`). Gain over A 4.0-14x, B 3.2-8.6x, C 2.4-4.3x, D 1.73-6.1x, F 0.97-1.09x, G 0.91-1.05x, H 0.84-1.07x. Slower than H in "300 rules for common kinds, 100 nodes" (compiled for plain x86-64).
- size: files of thousands of nodes or more; rate: few checks want the kind of a node:
  - Compiled for plain x86-64: **E** (`mesen2-118`). Gain over A 4.1-24x, B 3.3-16x, C 3.2-14x, D 2.0-11x, F 0.94-1.04x, G 1.06-1.17x, H 1.04-1.13x, I 0.91-1.02x.
  - Compiled with AVX-512 allowed: **I** (`nats-002`). Gain over A 4.6-27x, B 3.2-17x, C 3.3-15x, D 2.2-13x, E 1.09-1.16x, F 1.01-1.15x, G 1.17-1.22x, H 1.18-1.27x.
    - If the set of active checks changes from file to file: **E** (`mesen2-118`). Gain over A 3.9-24x, B 2.8-15x, C 2.9-13x, D 1.91-11x, F 0.93-0.99x, G 1.02-1.11x, H 1.04-1.16x.
- Anything else: **E** (`mesen2-118`), the best over all measured cases without special needs. Gain over A 3.9-24x.

## Notes

- See the path `rules-for-a-tree-node` if only the first rule that fits counts.
- F, G and H are close to E; which one of the four is first changed with the number of checks and nodes.
- Collecting the kinds in the parser was not timed.
- Where more than a dozen checks want each node of a large file, E to I make the same calls and need the same time; which one is first changed from run to run. Take E there. A to D were far behind.
- Not exactly the same result: within another order of the findings: check by check in A to C, node by node in the others.
