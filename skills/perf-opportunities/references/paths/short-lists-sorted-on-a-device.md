# Short lists sorted on a device

Problem: A compute kernel sorts many short lists with a bitonic network and gives the positions of the items in rising order of their keys.

Search words: argsort, sorting network, top-k

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: always the network for 1,024 items; only positions move in shared memory, and each comparison fetches both keys from the buffer
- **B**: the same network, but the keys lie in shared memory and move together with the positions
- **C**: the network for the next power of two above the length of the list; keys are fetched as in A
- **D** `ggmlvk-008`: the network for the next power of two, and the keys move together with the positions
- **E** `ggmlvk-008` + `mesa-169`: the same, and a workgroup of 64 lanes sorts as many lists side by side as it has lanes for
- **F** `ggmlvk-055`: one item in each lane; the lanes of a subgroup exchange key and position directly, without shared memory. Not if the lanes of a subgroup cannot exchange values directly.

## Go straight to

- size: lists of about 32 items: **E** (`ggmlvk-008` + `mesa-169`). Gain over A 82x, C 2.4-3.1x, D 1.50-1.91x, F 6.9-8.9x.
- size: lists of about 100 to 700 items: **D** (`ggmlvk-008`). Gain over A 1.45-17x, B 1.00-14x, C 1.45-1.59x.
- Anything else: **D** (`ggmlvk-008`), the best over all measured cases without special needs. Gain over A 1.45-54x.

## Notes

- See the path `short-lists-by-falling-score` if a processor sorts them.
- See the path `sort-few-small-items` if a processor sorts a handful of numbers.
- The keys of a list were all different. A network does not keep the order of equal keys: compare the position as well if that matters.
- The places behind the end of a list are filled with a key that sorts behind every real one, also behind infinity.
