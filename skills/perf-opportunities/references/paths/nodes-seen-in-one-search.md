# Nodes seen in one search

Problem: Remember during one search in a graph which nodes have been visited, and start the next search with none.

Search words: visited set, epoch

## Versions

- **A**: a new set of bits over all nodes for each search
- **B**: one set of bits that stays, cleared as a whole before each search. Not if several searches run at the same time and cannot have a set each.
- **C**: one set of bits that stays; the words that were changed are noted, and only these are cleared. Not if several searches run at the same time and cannot have a set each.
- **D** `ares-077`: one 16-bit round number for each node; a new search raises the current round. Takes more memory. Not if several searches run at the same time and cannot have a set each.
- **E**: a hash set with room for the expected number of visits
- **F** `faiss-021`: a hash set if few visits are expected for the number of nodes, else a new set of bits
- **G** `tantivy-073`: a hash set that changes to a set of bits when it has grown too large
- **H** `ares-071`: a hash table of 64-bit words, so only the used parts of the bits exist

## Go straight to

- size: about 10,000 nodes: **D** (`ares-077`). Gain over A 1.23-1.72x, B 1.13-1.40x, C 1.78-5.9x, E 7.6-11x, F 1.23-8.5x, G 10-25x, H 4.7-11x.
  - If memory is tight: **B**. Gain over A 1.02-1.37x, C 1.37-5.2x, E 5.8-8.8x, F 1.02-7.5x, G 7.5-22x, H 3.8-8.8x.
    - If several searches run at the same time and cannot have a set each: **A**. Gain over E 4.4-8.6x, F 1.00-5.5x, G 7.4-16x, H 2.9-6.4x.
- size: a million nodes or more; hits: few visits, or thousands that lie near each other: **D** (`ares-077`). Gain over A 1.32-179x, B 1.28-55x, C 1.57-3.2x, E 2.3-9.7x, F 2.3-9.7x, G 5.8-24x, H 2.8-6.5x.
  - If memory is tight: **C**. Gain over A 0.75-99x, B 0.73-28x, E 1.43-5.5x, F 1.42-5.5x, G 3.6-12x, H 1.76-2.6x. Slower than A in "1000000 nodes, 5000 visits, near each other" (compiled with AVX-512), B in "1000000 nodes, 5000 visits, near each other" (compiled with AVX-512).
    - If several searches run at the same time and cannot have a set each: **H** (`ares-071`). Gain over A 0.30-56x, E 0.77-2.2x, F 0.77-2.2x, G 1.97-4.9x. Slower than A in "1000000 nodes, 5000 visits, near each other" (compiled with AVX-512), E in "1000000 nodes, 100 visits" (compiled for plain x86-64), F in "1000000 nodes, 100 visits" (compiled for plain x86-64).
- size: a million nodes; hits: 5,000 visits or more, anywhere: **A**. Gain over B 0.96-1.00x, C 3.6-4.2x, D 1.00-1.36x, E 6.5-11x, F 1.00-7.1x, G 14-22x, H 7.7-15x.
- size: 30 million nodes; hits: about 50,000 visits, anywhere: **B**. Gain over A 9.2-9.9x, C 2.2-2.3x, D 1.25-1.36x, E 2.6-2.9x, F 2.6-2.9x, G 8.0-8.6x, H 7.7-7.9x.
  - If several searches run at the same time and cannot have a set each: **F** (`faiss-021`). Gain over A 3.4-3.5x, E 1.01x, G 2.9-3.1x, H 2.7-2.9x.
- Anything else: **F** (`faiss-021`), the best over all measured cases without special needs. Gain over A 0.14-69x. Slower than A in "1000000 nodes, 5000 visits, near each other" (compiled with AVX-512).

## Notes

- See the path `set-cleared-for-each-scan` if all members are visited at the end of each round.
- In D all round numbers must be cleared when the round number wraps around.
- E to H mark a free slot with a number that no node may have.
