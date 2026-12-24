# Check of types with shared parts

Problem: Test a node and all nodes it refers to, directly or through others, where some are shared.

## Versions

- **A**: every reference is followed, so a shared node is tested once for each path to it
- **B** `esbuild-003`: a hash set of visited nodes, made new for each call
- **C** `esbuild-003`: one hash set, cleared before each call
- **D** `esbuild-003`: one bit for each node, all cleared before each call
- **E** `esbuild-003` + `meshopt-013`: a number for each node; a visited one holds the number of this call, which goes up by one each time
- **F** `postgresql-111`: the result of each node is stored and asked for again; cleared before each call
- **G** `esbuild-003` + `luajit-020`: one mark for each node, whose two values change their meaning with each call. Not if a call can leave nodes out.

## Go straight to

- shape: the same nodes are reached on thousands of paths: **D** (`esbuild-003`). Gain over A 389-428x, B 5.3-5.4x, C 2.9-3.0x, E 0.95-0.99x, F 1.08-1.11x, G 0.96-1.00x.
- shape: hardly any node is shared; use: a call goes through the whole graph: **A**. Gain over B 4.7-6.2x, C 2.5-3.2x, D 0.96-1.12x, E 0.94-1.16x, F 1.09-1.29x, G 0.90-1.07x. Slower than G in "20,000 types, some shared: ns per check" (compiled for plain x86-64).
- shape: hardly any node is shared; use: a call goes through a small part of a large graph:
  - Compiled for plain x86-64: **E** (`esbuild-003` + `meshopt-013`). Gain over A 1.10x, B 5.4x, C 2.3x, D 1.21x, F 3.1x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 4.9x, C 2.8x, D 1.10x, E 0.92x, F 2.9x.
- Anything else: **D** (`esbuild-003`), the best over all measured cases without special needs.

## Notes

- A and F never end if a node refers to itself through others; the marks of B to E and G are set before the walk goes on, so they do.
- The marks answer whether all nodes pass. If the result of each single node is wanted, a node met again must give its own result: store it (F).
- When the number of E comes back to 0, clear the array once.
- In G a call that leaves nodes out, or stops at the first failure, spoils the next one.
- In G a node that is made between two calls must get the mark that means "not visited" in the next one.
