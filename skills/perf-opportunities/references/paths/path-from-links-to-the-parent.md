# Path from links to the parent

Problem: Build the path of a node ("$.orders.items.price") when each node knows only its name and its parent.

Search words: linked list, join, string builder

## Versions

- **A**: a text for each level goes into a list, the list is reversed and joined
- **B**: a list of the names, joined from its end
- **C**: each name is put in front of the text so far
- **D**: a recursion to the root, then each name is appended on the way back
- **E**: the same with a buffer on the stack, and one text of the right size at the end
- **F** `luajit-112` + `duckdb-084`: a first way up adds the lengths, a second one fills the text from its end
- **G** `dotnet-033`: the names are appended backwards on the way up, then all bytes are reversed
- **H** `postgresql-111`: each node keeps its path once it was asked for; the path of the parent is used for it. Not if nodes are renamed or moved. Takes more memory.

## Go straight to

- size: up to about 25 levels; order: nodes at random: **E**. Gain over A 4.1-8.4x, B 2.2-2.9x, C 1.71-2.6x, D 1.61-2.1x, F 0.89-0.95x, G 0.91-1.15x, H 1.06-1.77x. Slower than F in "depth of about 23, nodes at random" (compiled for plain x86-64).
- size: up to about 25 levels; order: nodes one after another, as a walk visits them: **F** (`luajit-112` + `duckdb-084`). Gain over A 6.0-12x, B 3.1-4.1x, C 2.3-3.6x, D 2.0-2.7x, E 1.11-1.20x, G 1.11-1.45x, H 0.55-1.76x. Slower than H in "depth of about 23, one after another" (compiled with AVX-512).
- size: hundreds of levels; order: nodes at random:
  - Compiled for plain x86-64: **H** (`postgresql-111`). Gain over A 22x, B 2.9x, C 11x, D 3.5x, E 3.2x, F 2.2x, G 1.72x.
    - If nodes are renamed or moved: **G** (`dotnet-033`). Gain over A 13x, B 1.66x, C 6.5x, D 2.1x, E 1.89x, F 1.30x.
  - Compiled with AVX-512 allowed: **G** (`dotnet-033`). Gain over A 14x, B 1.68x, C 7.3x, D 2.2x, E 2.0x, F 1.33x, H 2.2x.
- size: hundreds of levels; order: nodes one after another, as a walk visits them: **H** (`postgresql-111`). Gain over A 25-26x, B 4.2-4.5x, C 17-18x, D 5.3-5.7x, E 5.1x, F 3.1-3.2x, G 2.2-2.3x.
  - If nodes are renamed or moved: **G** (`dotnet-033`). Gain over A 11-12x, B 1.94-1.98x, C 7.5-8.3x, D 2.5x, E 2.3-2.4x, F 1.38-1.46x.
- Anything else: **G** (`dotnet-033`), the best over all measured cases without special needs. Gain over A 4.4-14x.
